"""
Knowledge Graph Construction Agent

This module contains the KGConstructionAgent class which builds knowledge graphs
from structured (CSV) and unstructured (markdown) data. It uses Neo4j GraphRAG
for chunking, entity extraction, and entity resolution.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from neo4j_graphrag.experimental.pipeline.kg_builder import SimpleKGPipeline
from neo4j_graphrag.experimental.components.text_splitters.base import TextSplitter
from neo4j_graphrag.experimental.components.types import TextChunk, TextChunks
from neo4j_graphrag.experimental.components.pdf_loader import DataLoader
from neo4j_graphrag.experimental.components.types import PdfDocument, DocumentInfo
from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from rapidfuzz import fuzz

from neo4j_for_adk import graphdb, tool_success, tool_error
from helper import get_neo4j_import_dir


class RegexTextSplitter(TextSplitter):
    """
    Split text using regex matched delimiters.
    
    This custom text splitter breaks documents at specified delimiters
    (like "---") to create meaningful text segments for processing.
    """
    
    def __init__(self, regex_pattern: str):
        """
        Initialize the splitter with a regex pattern.
        
        Args:
            regex_pattern (str): Regex pattern to use for splitting
        """
        self.re = regex_pattern
    
    async def run(self, text: str) -> TextChunks:
        """
        Split a piece of text into chunks.

        Args:
            text (str): The text to be split.

        Returns:
            TextChunks: A list of chunks.
        """
        texts = re.split(self.re, text)
        chunks = [TextChunk(text=str(text), index=i) for (i, text) in enumerate(texts)]
        return TextChunks(chunks=chunks)


class MarkdownDataLoader(DataLoader):
    """
    Custom data loader for markdown files.
    
    Adapts the Neo4j GraphRAG PDF loader to work with markdown files.
    Extracts the document title from the first H1 header.
    """
    
    def extract_title(self, markdown_text: str) -> str:
        """
        Extract the title from markdown text (first H1 header).
        
        Args:
            markdown_text (str): The markdown content
            
        Returns:
            str: The extracted title or "Untitled" if not found
        """
        # Define a regex pattern to match the first h1 header
        pattern = r'^# (.+)$'
        
        # Search for the first match in the markdown text
        match = re.search(pattern, markdown_text, re.MULTILINE)
        
        # Return the matched group if found
        return match.group(1) if match else "Untitled"
    
    async def run(self, filepath: Path, metadata: Dict = {}) -> PdfDocument:
        """
        Load a markdown file and wrap it in a PdfDocument.
        
        Args:
            filepath (Path): Path to the markdown file
            metadata (Dict): Optional metadata
            
        Returns:
            PdfDocument: Document with text and metadata
        """
        with open(filepath, "r") as f:
            markdown_text = f.read()
        
        doc_headline = self.extract_title(markdown_text)
        markdown_info = DocumentInfo(
            path=str(filepath),
            metadata={
                "title": doc_headline,
            }
        )
        return PdfDocument(text=markdown_text, document_info=markdown_info)


class KGConstructionAgent:
    """
    Agent that constructs knowledge graphs from structured and unstructured data.
    
    This agent:
    1. Loads CSV data into the domain graph (products, parts, suppliers, etc.)
    2. Processes markdown files to create lexical and subject graphs
    3. Performs entity resolution to connect subject and domain graphs
    4. Creates a unified knowledge graph in Neo4j
    
    Attributes:
        model (str): The LLM model to use (default: "gpt-4o")
        embedder_model (str): The embedding model to use
        llm: OpenAI LLM instance for entity extraction
        embedder: OpenAI embeddings instance
        driver: Neo4j database driver
    """
    
    def __init__(self, model: str = "gpt-4o", embedder_model: str = "text-embedding-3-large"):
        """
        Initialize the KG Construction Agent.
        
        Args:
            model (str): The LLM model to use for entity extraction
            embedder_model (str): The model to use for embeddings
        """
        self.model = model
        self.embedder_model = embedder_model
        
        # Initialize OpenAI LLM for Neo4j GraphRAG
        self.llm = OpenAILLM(model_name=model, model_params={"temperature": 0})
        
        # Initialize embedder
        self.embedder = OpenAIEmbeddings(model=embedder_model)
        
        # Get Neo4j driver
        self.driver = graphdb.get_driver()
    
    @staticmethod
    def file_context(file_path: str, num_lines: int = 5) -> str:
        """
        Extract the first few lines of a file to provide context.
        
        Args:
            file_path (str): Path to the file
            num_lines (int): Number of lines to extract (default: 5)
            
        Returns:
            str: First few lines of the file
        """
        with open(file_path, 'r') as f:
            lines = []
            for _ in range(num_lines):
                line = f.readline()
                if not line:
                    break
                lines.append(line)
        return "\n".join(lines)
    
    @staticmethod
    def contextualize_er_extraction_prompt(context: str) -> str:
        """
        Create a contextualized prompt for entity and relationship extraction.
        
        Combines general extraction instructions with file-specific context
        to improve accuracy of entity recognition.
        
        Args:
            context (str): File-specific context
            
        Returns:
            str: Contextualized prompt template
        """
        general_instructions = """
    You are a top-tier algorithm designed for extracting
    information in structured formats to build a knowledge graph.

    Extract the entities (nodes) and specify their type from the following text.
    Also extract the relationships between these nodes.

    Return result as JSON using the following format:
    {{"nodes": [ {{"id": "0", "label": "Person", "properties": {{"name": "John"}} }}],
    "relationships": [{{"type": "KNOWS", "start_node_id": "0", "end_node_id": "1", "properties": {{"since": "2024-08-01"}} }}] }}

    Use only the following node and relationship types (if provided):
    {schema}

    Assign a unique ID (string) to each node, and reuse it to define relationships.
    Do respect the source and target node types for relationship and
    the relationship direction.

    Make sure you adhere to the following rules to produce valid JSON objects:
    - Do not return any additional information other than the JSON in it.
    - Omit any backticks around the JSON - simply output the JSON on its own.
    - The JSON object must not wrapped into a list - it is its own JSON object.
    - Property names must be enclosed in double quotes
    """
        
        context_goes_here = f"""
    Consider the following context to help identify entities and relationships:
    <context>
    {context}  
    </context>"""
        
        input_goes_here = """
    Input text:

    {text}
    """
        
        return general_instructions + "\n" + context_goes_here + "\n" + input_goes_here
    
    def create_entity_schema(self, approved_entities: List[str], 
                            approved_fact_types: Dict[str, Dict]) -> Dict[str, Any]:
        """
        Create entity schema from approved entities and fact types.
        
        Args:
            approved_entities: List of approved entity types
            approved_fact_types: Dictionary of approved fact types
            
        Returns:
            Dict: Complete entity schema for extraction
        """
        # Node types from approved entities
        schema_node_types = approved_entities
        
        # Relationship types from fact types
        schema_relationship_types = [key.upper() for key in approved_fact_types.keys()]
        
        # Patterns for relationships
        schema_patterns = [
            [fact['subject_label'], fact['predicate_label'].upper(), fact['object_label']]
            for fact in approved_fact_types.values()
        ]
        
        return {
            "node_types": schema_node_types,
            "relationship_types": schema_relationship_types,
            "patterns": schema_patterns,
            "additional_node_types": False,  # Strict mode
        }
    
    def make_kg_builder(self, file_path: str, entity_schema: Dict) -> SimpleKGPipeline:
        """
        Create a KG builder pipeline for a specific file.
        
        Args:
            file_path (str): Path to the file to process
            entity_schema (Dict): Entity schema for extraction
            
        Returns:
            SimpleKGPipeline: Configured KG builder pipeline
        """
        # Extract context from file
        context = self.file_context(file_path)
        contextualized_prompt = self.contextualize_er_extraction_prompt(context)
        
        return SimpleKGPipeline(
            llm=self.llm,
            driver=self.driver,
            embedder=self.embedder,
            from_pdf=True,  # Using custom loader
            pdf_loader=MarkdownDataLoader(),
            text_splitter=RegexTextSplitter("---"),
            schema=entity_schema,
            prompt_template=contextualized_prompt,
        )
    
    async def process_markdown_files(self, approved_files: List[str], 
                                     entity_schema: Dict) -> Dict[str, Any]:
        """
        Process markdown files to extract entities and create subject graph.
        
        Args:
            approved_files: List of markdown files to process
            entity_schema: Schema for entity extraction
            
        Returns:
            Dict: Processing results
        """
        neo4j_import_dir = get_neo4j_import_dir() or "."
        results = []
        
        for file_name in approved_files:
            file_path = os.path.join(neo4j_import_dir, file_name)
            print(f"Processing file: {file_name}")
            
            kg_builder = self.make_kg_builder(file_path, entity_schema)
            result = await kg_builder.run_async(file_path=str(file_path))
            
            results.append({
                "file": file_name,
                "result": result.result
            })
            print(f"\tResult: {result.result}")
        
        print("All files processed.")
        return {"status": "success", "files_processed": len(results), "results": results}
    
    @staticmethod
    def find_unique_entity_labels() -> List[str]:
        """
        Find all unique entity labels in the subject graph.
        
        Returns:
            List[str]: List of unique entity labels
        """
        result = graphdb.send_query("""MATCH (n)
            WHERE n:`__Entity__`
            WITH DISTINCT labels(n) AS entity_labels
            UNWIND entity_labels AS entity_label
            WITH entity_label
            WHERE NOT entity_label STARTS WITH "__"
            RETURN collect(entity_label) as unique_entity_labels
            """)
        
        if result['status'] == 'error':
            raise Exception(result['message'])
        
        return result['query_result'][0]['unique_entity_labels']
    
    @staticmethod
    def find_unique_entity_keys(entity_label: str) -> List[str]:
        """
        Find all unique property keys for entities of a specific label.
        
        Args:
            entity_label (str): The entity label to query
            
        Returns:
            List[str]: List of unique property keys
        """
        result = graphdb.send_query("""MATCH (n:$($entityLabel))
        WHERE n:`__Entity__`
        WITH DISTINCT keys(n) as entityKeys
        UNWIND entityKeys as entityKey
        RETURN collect(distinct(entityKey)) as unique_entity_keys
        """, {
            "entityLabel": entity_label
        })
        
        if result['status'] == 'error':
            raise Exception(result['message'])
        
        return result['query_result'][0]['unique_entity_keys']
    
    @staticmethod
    def find_unique_domain_keys(domain_label: str) -> List[str]:
        """
        Find unique property keys for nodes of a specific label in the domain graph.
        
        Args:
            domain_label (str): The domain node label to query
            
        Returns:
            List[str]: List of unique property keys
        """
        result = graphdb.send_query("""MATCH (n:$($domainLabel))
        WHERE NOT n:`__Entity__`
        WITH DISTINCT keys(n) as domainKeys
        UNWIND domainKeys as domainKey
        RETURN collect(distinct(domainKey)) as unique_domain_keys
        """, {
            "domainLabel": domain_label
        })
        
        if result['status'] == 'error':
            raise Exception(result['message'])
        
        return result['query_result'][0]['unique_domain_keys']
    
    @staticmethod
    def normalize_key(label: str, key: str) -> str:
        """
        Normalize a property key name for comparison.
        
        Keys are normalized by:
        - Converting to lowercase
        - Removing label prefixes
        - Replacing spaces with underscores
        
        Args:
            label (str): The label context
            key (str): The key to normalize
            
        Returns:
            str: Normalized key
        """
        lowercase_key = key.lower()
        unprefixed_key = re.sub(f"^{label.lower()}[_ ]*", "", lowercase_key)
        normalized_key = re.sub(" ", "_", unprefixed_key)
        return normalized_key
    
    @staticmethod
    def correlate_entity_and_domain_keys(label: str, entity_keys: List[str], 
                                        domain_keys: List[str], 
                                        similarity: float = 0.9) -> List[Tuple[str, str, float]]:
        """
        Find correlations between entity and domain property keys using fuzzy matching.
        
        Args:
            label (str): The label context
            entity_keys (List[str]): Entity property keys
            domain_keys (List[str]): Domain property keys
            similarity (float): Similarity threshold (default: 0.9)
            
        Returns:
            List[Tuple[str, str, float]]: List of (entity_key, domain_key, score)
        """
        correlated_keys = []
        
        for entity_key in entity_keys:
            for domain_key in domain_keys:
                normalized_entity_key = KGConstructionAgent.normalize_key(label, entity_key)
                normalized_domain_key = KGConstructionAgent.normalize_key(label, domain_key)
                
                # rapidfuzz similarity is 0.0 -> 100.0, so divide by 100 for 0.0 -> 1.0
                fuzzy_similarity = (fuzz.ratio(normalized_entity_key, normalized_domain_key) / 100)
                
                if fuzzy_similarity > similarity:
                    correlated_keys.append((entity_key, domain_key, fuzzy_similarity))
        
        correlated_keys.sort(key=lambda x: x[2], reverse=True)
        return correlated_keys
    
    @staticmethod
    def correlate_subject_and_domain_nodes(label: str, entity_key: str, 
                                          domain_key: str, 
                                          similarity: float = 0.9) -> Dict[str, Any]:
        """
        Correlate subject and domain nodes based on property value similarity.
        
        Uses Jaro-Winkler distance to match entity nodes from the subject graph
        with nodes in the domain graph, creating CORRESPONDS_TO relationships.
        
        Args:
            label (str): The node label
            entity_key (str): Property key in subject graph
            domain_key (str): Property key in domain graph
            similarity (float): Similarity threshold (default: 0.9)
            
        Returns:
            Dict: Correlation results
        """
        results = graphdb.send_query("""
        MATCH (entity:$($entityLabel):`__Entity__`),(domain:$($entityLabel))
        WHERE apoc.text.jaroWinklerDistance(entity[$entityKey], domain[$domainKey]) < $distance
        MERGE (entity)-[r:CORRESPONDS_TO]->(domain)
        ON CREATE SET r.created_at = datetime()
        ON MATCH SET r.updated_at = datetime()
        RETURN $entityLabel as entityLabel, count(r) as relationshipCount
        """, {
            "entityLabel": label,
            "entityKey": entity_key,
            "domainKey": domain_key,
            "distance": (1.0 - similarity)
        })
        
        if results['status'] == 'error':
            raise Exception(results['message'])
        
        return results['query_result']
    
    def perform_entity_resolution(self, similarity_threshold: float = 0.8) -> Dict[str, Any]:
        """
        Perform complete entity resolution workflow.
        
        Iterates through all extracted entity labels, finds the best property
        key correlations, and creates connections between subject and domain graphs.
        
        Args:
            similarity_threshold (float): Similarity threshold for key matching
            
        Returns:
            Dict: Entity resolution results
        """
        results = []
        
        for entity_label in self.find_unique_entity_labels():
            print(f"Correlating entities labeled {entity_label}...")
            
            entity_keys = self.find_unique_entity_keys(entity_label)
            domain_keys = self.find_unique_domain_keys(entity_label)
            
            correlated_keys = self.correlate_entity_and_domain_keys(
                entity_label, entity_keys, domain_keys, similarity=similarity_threshold
            )
            
            if len(correlated_keys) > 0:
                top_correlated_keypair = correlated_keys[0]
                print(f"\tBased on: {top_correlated_keypair}")
                
                correlation_result = self.correlate_subject_and_domain_nodes(
                    entity_label, 
                    top_correlated_keypair[0], 
                    top_correlated_keypair[1]
                )
                
                results.append({
                    "entity_label": entity_label,
                    "correlated_keys": top_correlated_keypair,
                    "result": correlation_result
                })
            else:
                print("\tNo correlation found")
                results.append({
                    "entity_label": entity_label,
                    "correlated_keys": None,
                    "result": None
                })
        
        return {
            "status": "success",
            "entities_processed": len(results),
            "results": results
        }
    
    async def build_complete_graph(self, approved_construction_plan: Dict,
                                  approved_files: List[str],
                                  approved_entities: List[str],
                                  approved_fact_types: Dict[str, Dict]) -> Dict[str, Any]:
        """
        Build the complete knowledge graph from structured and unstructured data.
        
        This is the main workflow that:
        1. Creates entity schema from approved types
        2. Processes markdown files to extract entities
        3. Performs entity resolution to connect graphs
        
        Args:
            approved_construction_plan: Construction plan for structured data
            approved_files: List of markdown files to process
            approved_entities: List of approved entity types
            approved_fact_types: Dictionary of approved fact types
            
        Returns:
            Dict: Complete build results
        """
        print("="*60)
        print("BUILDING KNOWLEDGE GRAPH")
        print("="*60)
        
        # Create entity schema
        entity_schema = self.create_entity_schema(approved_entities, approved_fact_types)
        print(f"\n✅ Entity schema created:")
        print(f"   Node types: {entity_schema['node_types']}")
        print(f"   Relationship types: {entity_schema['relationship_types']}")
        
        # Process markdown files
        print(f"\n📄 Processing {len(approved_files)} markdown files...")
        processing_results = await self.process_markdown_files(approved_files, entity_schema)
        
        # Perform entity resolution
        print(f"\n🔗 Performing entity resolution...")
        resolution_results = self.perform_entity_resolution(similarity_threshold=0.8)
        
        print("\n" + "="*60)
        print("KNOWLEDGE GRAPH CONSTRUCTION COMPLETE")
        print("="*60)
        
        return {
            "status": "success",
            "entity_schema": entity_schema,
            "processing_results": processing_results,
            "resolution_results": resolution_results
        }


# Example usage
if __name__ == "__main__":
    """
    Example usage of the KGConstructionAgent.
    
    This demonstrates how to:
    1. Create a KG construction agent
    2. Build a complete knowledge graph
    3. Process markdown files and perform entity resolution
    """
    import asyncio
    from tools import load_product_nodes
    
    async def example():
        # Initialize agent
        kg_agent = KGConstructionAgent(model="gpt-4o")
        
        # Load domain graph (products)
        load_product_nodes()
        
        # Define approved construction plan (from previous steps)
        approved_construction_plan = {
            "Product": {
                "construction_type": "node",
                "source_file": "products.csv",
                "label": "Product",
                "unique_column_name": "product_id",
                "properties": ["product_name", "price", "description"]
            }
        }
        
        # Define approved files
        approved_files = [
            "product_reviews/stockholm_chair_reviews.md",
            "product_reviews/uppsala_sofa_reviews.md"
        ]
        
        # Define approved entities
        approved_entities = ['Product', 'Issue', 'Feature', 'Location']
        
        # Define approved fact types
        approved_fact_types = {
            'has_issue': {
                'subject_label': 'Product',
                'predicate_label': 'has_issue',
                'object_label': 'Issue'
            },
            'includes_feature': {
                'subject_label': 'Product',
                'predicate_label': 'includes_feature',
                'object_label': 'Feature'
            }
        }
        
        # Build complete graph
        result = await kg_agent.build_complete_graph(
            approved_construction_plan,
            approved_files,
            approved_entities,
            approved_fact_types
        )
        
        print("\n📊 Final Results:")
        print(f"   Files processed: {result['processing_results']['files_processed']}")
        print(f"   Entities resolved: {result['resolution_results']['entities_processed']}")
    
    # Run the example
    asyncio.run(example())
