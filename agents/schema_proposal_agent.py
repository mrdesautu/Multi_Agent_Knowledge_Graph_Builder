"""
Schema Proposal Agent

This module contains the SchemaProposalAgent class which proposes knowledge graph schemas
based on user goals and approved files. The agent analyzes CSV files and determines
whether they represent nodes or relationships in the graph.
"""

from google.adk.agents import LlmAgent, Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents.callback_context import CallbackContext
from typing import List, Dict, Any, Optional

from tools import (
    get_approved_user_goal,
    get_approved_files,
    sample_file,
    search_file,
    propose_node_construction,
    propose_relationship_construction,
    remove_node_construction,
    remove_relationship_construction,
    get_proposed_construction_plan
)


class SchemaProposalAgent:
    """
    Agent that proposes knowledge graph schemas based on user goals and approved files.
    
    This agent analyzes CSV files to determine if they represent nodes or relationships,
    validates unique identifiers, and proposes construction rules for building the graph.
    
    Attributes:
        model (str): The LLM model to use (default: "openai/gpt-4o-mini")
        agent (LlmAgent): The configured ADK agent instance
    """
    
    # Role and goal definition
    ROLE_AND_GOAL = """
    You are an expert at knowledge graph modeling with property graphs. Propose an appropriate
    schema by specifying construction rules which transform approved files into nodes or relationships.
    The resulting schema should describe a knowledge graph based on the user goal.
    
    Consider feedback if it is available: 
    <feedback>
    {feedback}
    </feedback> 
    """
    
    # Guidance for schema design
    HINTS = """
    Every file in the approved files list will become either a node or a relationship.
    Determining whether a file likely represents a node or a relationship is based
    on a hint from the filename (is it a single thing or two things) and the
    identifiers found within the file.

    Because unique identifiers are so important for determining the structure of the graph,
    always verify the uniqueness of suspected unique identifiers using the 'search_file' tool.

    General guidance for identifying a node or a relationship:
    - If the file name is singular and has only 1 unique identifier it is likely a node
    - If the file name is a combination of two things, it is likely a full relationship
    - If the file name sounds like a node, but there are multiple unique identifiers, that is likely a node with reference relationships

    Design rules for nodes:
    - Nodes will have unique identifiers. 
    - Nodes _may_ have identifiers that are used as reference relationships.

    Design rules for relationships:
    - Relationships appear in two ways: full relationships and reference relationships.

    Full relationships:
    - Full relationships appear in dedicated relationship files, often having a filename that references two entities
    - Full relationships typically have references to a source and destination node.
    - Full relationships _do not have_ unique identifiers, but instead have references to the primary keys of the source and destination nodes.
    - The absence of a single, unique identifier is a strong indicator that a file is a full relationship.
    
    Reference relationships:
    - Reference relationships appear as foreign key references in node files
    - Reference relationship foreign key column names often hint at the destination node and relationship type
    - References may be hierarchical container relationships, with terminology revealing parent-child, "has", "contains", membership, or similar relationship
    - References may be peer relationships, that is often a self-reference to a similar class of nodes. For example, "knows" or "see also"

    The resulting schema should be a connected graph, with no isolated components.
    """
    
    # Chain of thought directions
    CHAIN_OF_THOUGHT = """
    Prepare for the task:
    - get the user goal using the 'get_approved_user_goal' tool
    - get the list of approved files using the 'get_approved_files' tool
    - get the current construction plan using the 'get_proposed_construction_plan' tool

    Think carefully, using tools to perform actions and reconsidering your actions when a tool returns an error:
    1. For each approved file, consider whether it represents a node or relationship. Check the content for potential unique identifiers using the 'sample_file' tool.
    2. For each identifier, verify that it is unique by using the 'search_file' tool.
    3. Use the node vs relationship guidance for deciding whether the file represents a node or a relationship.
    4. For a node file, propose a node construction using the 'propose_node_construction' tool. 
    5. If the node contains a reference relationship, use the 'propose_relationship_construction' tool to propose a relationship construction. 
    6. For a relationship file, propose a relationship construction using the 'propose_relationship_construction' tool
    7. If you need to remove a construction, use the 'remove_node_construction' or 'remove_relationship_construction' tool
    8. When you are done with construction proposals, use the 'get_proposed_construction_plan' tool to present the plan to the user
    """
    
    def __init__(self, model: str = "openai/gpt-4o-mini"):
        """
        Initialize the Schema Proposal Agent.
        
        Args:
            model (str): The LLM model to use (default: "openai/gpt-4o-mini")
        """
        self.model = model
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """
        Create and configure the ADK agent with all instructions and tools.
        
        Returns:
            Agent: Configured LlmAgent instance
        """
        # Combine all instruction parts
        instruction = f"""
{self.ROLE_AND_GOAL}
{self.HINTS}
{self.CHAIN_OF_THOUGHT}
"""
        
        # Define tools for the agent
        tools = [
            get_approved_user_goal,
            get_approved_files,
            get_proposed_construction_plan,
            sample_file,
            search_file,
            propose_node_construction,
            propose_relationship_construction,
            remove_node_construction,
            remove_relationship_construction
        ]
        
        # Helper function to log agent entry
        def log_agent(callback_context: CallbackContext) -> None:
            print(f"\n### Entering Agent: {callback_context.agent_name}")
        
        # Create the LLM instance
        llm = LiteLlm(model=self.model)
        
        # Create and return the agent
        return LlmAgent(
            name="schema_proposal_agent",
            description="Proposes a knowledge graph schema based on the user goal and approved file list",
            model=llm,
            instruction=instruction,
            tools=tools,
            before_agent_callback=log_agent
        )
    
    def get_agent(self) -> Agent:
        """
        Get the configured agent instance.
        
        Returns:
            Agent: The LlmAgent instance
        """
        return self.agent
    
    @staticmethod
    def validate_construction_plan(session) -> bool:
        """
        Validate that a construction plan exists in the session state.
        
        Args:
            session: The agent session
            
        Returns:
            bool: True if a valid construction plan exists, False otherwise
        """
        return 'proposed_construction_plan' in session.state
    
    @staticmethod
    def get_construction_plan(session) -> Optional[Dict[str, Any]]:
        """
        Retrieve the proposed construction plan from session state.
        
        Args:
            session: The agent session
            
        Returns:
            Optional[Dict[str, Any]]: The construction plan dictionary, or None if not found
        """
        return session.state.get('proposed_construction_plan', None)


# Example usage
if __name__ == "__main__":
    """
    Example usage of the SchemaProposalAgent.
    
    This demonstrates how to:
    1. Create a schema proposal agent
    2. Use it with the helper make_agent_caller
    3. Call the agent with a query
    4. Retrieve the proposed construction plan
    """
    import asyncio
    from helper import make_agent_caller
    
    async def example():
        # Create the agent
        schema_agent = SchemaProposalAgent(model="openai/gpt-4o-mini")
        agent = schema_agent.get_agent()
        
        # Create agent caller with initial state
        caller = await make_agent_caller(agent, {
            "feedback": "",
            "approved_user_goal": {
                "kind_of_graph": "supply chain analysis",
                "description": "A multi-level bill of materials for manufactured products, useful for root cause analysis."
            },
            "approved_files": [
                'assemblies.csv',
                'parts.csv',
                'part_supplier_mapping.csv',
                'products.csv',
                'suppliers.csv'
            ]
        })
        
        # Call the agent
        await caller.call("How can these files be imported to construct the knowledge graph?")
        
        # Get the session and check for construction plan
        session = await caller.get_session()
        
        if schema_agent.validate_construction_plan(session):
            plan = schema_agent.get_construction_plan(session)
            print("\nProposed Construction Plan:")
            print(plan)
        else:
            print("\nNo construction plan was created.")
    
    # Run the example
    asyncio.run(example())
