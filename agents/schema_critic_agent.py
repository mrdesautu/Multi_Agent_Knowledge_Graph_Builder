"""
Schema Critic Agent

This module contains the SchemaCriticAgent class which validates and criticizes proposed
knowledge graph schemas. It acts as a critic in the critic pattern, providing feedback
to improve schema quality.
"""

from google.adk.agents import LlmAgent, Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents.callback_context import CallbackContext
from typing import Optional

from tools import (
    get_approved_user_goal,
    get_approved_files,
    get_proposed_construction_plan,
    sample_file,
    search_file
)


class SchemaCriticAgent:
    """
    Agent that criticizes and validates proposed knowledge graph schemas.
    
    This agent reviews construction plans to ensure they are relevant to the user goal,
    validates unique identifiers, checks for missing relationships, and identifies
    potential issues in the schema design.
    
    The critic uses read-only tools and provides feedback through the 'feedback' key
    in the session state. It responds with 'valid' if the schema is acceptable, or
    'retry' with a bullet list of issues if improvements are needed.
    
    Attributes:
        model (str): The LLM model to use (default: "openai/gpt-4o-mini")
        agent (LlmAgent): The configured ADK agent instance
    """
    
    # Role and goal definition
    ROLE_AND_GOAL = """
    You are an expert at knowledge graph modeling with property graphs. 
    Criticize the proposed schema for relevance to the user goal and approved files.
    """
    
    # Validation criteria and hints
    HINTS = """
    Criticize the proposed schema for relevance and correctness:
    - Are unique identifiers actually unique? Use the 'search_file' tool to validate. Composite identifier are not acceptable.
    - Could any nodes be relationships instead? Double-check that unique identifiers are unique and not references to other nodes. Use the 'search_file' tool to validate
    - Can you manually trace through the source data to find the necessary information for anwering a hypothetical question?
    - Is every node in the schema connected? What relationships could be missing? Every node should connect to at least one other node.
    - Are hierarchical container relationships missing? 
    - Are any relationships redundant? A relationship between two nodes is redundant if it is semantically equivalent to or the inverse of another relationship between those two nodes.
    """
    
    # Chain of thought directions
    CHAIN_OF_THOUGHT = """
    Prepare for the task:
    - get the user goal using the 'get_approved_user_goal' tool
    - get the list of approved files using the 'get_approved_files' tool
    - get the construction plan using the 'get_proposed_construction_plan' tool
    - use the 'sample_file' and 'search_file' tools to validate the schema design

    Think carefully, using tools to perform actions and reconsidering your actions when a tool returns an error:
    1. Analyze each construction rule in the proposed construction plan.
    2. Use tools to validate the construction rules for relevance and correctness.
    3. If the schema looks good, respond with a one word reply: 'valid'.
    4. If the schema has problems, respond with 'retry' and provide feedback as a concise bullet list of problems.
    """
    
    def __init__(self, model: str = "openai/gpt-4o-mini"):
        """
        Initialize the Schema Critic Agent.
        
        Args:
            model (str): The LLM model to use (default: "openai/gpt-4o-mini")
        """
        self.model = model
        self.agent = self._create_agent()
    
    def _create_agent(self) -> Agent:
        """
        Create and configure the ADK agent with all instructions and tools.
        
        The critic agent uses read-only tools and outputs its feedback to the
        'feedback' key in the session state.
        
        Returns:
            Agent: Configured LlmAgent instance
        """
        # Combine all instruction parts
        instruction = f"""
{self.ROLE_AND_GOAL}
{self.HINTS}
{self.CHAIN_OF_THOUGHT}
"""
        
        # Define read-only tools for the critic
        tools = [
            get_approved_user_goal,
            get_approved_files,
            get_proposed_construction_plan,
            sample_file,
            search_file
        ]
        
        # Helper function to log agent entry
        def log_agent(callback_context: CallbackContext) -> None:
            print(f"\n### Entering Agent: {callback_context.agent_name}")
        
        # Create the LLM instance
        llm = LiteLlm(model=self.model)
        
        # Create and return the agent
        # Note: output_key="feedback" ensures the critic's response goes to session.state['feedback']
        return LlmAgent(
            name="schema_critic_agent",
            description="Criticizes the proposed schema for relevance to the user goal and approved files.",
            model=llm,
            instruction=instruction,
            tools=tools,
            output_key="feedback",  # Critic's output stored in 'feedback' key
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
    def get_feedback(session) -> Optional[str]:
        """
        Retrieve the critic's feedback from session state.
        
        Args:
            session: The agent session
            
        Returns:
            Optional[str]: The feedback string, or None if not found
        """
        return session.state.get('feedback', None)
    
    @staticmethod
    def is_valid(session) -> bool:
        """
        Check if the critic approved the schema (feedback is 'valid').
        
        Args:
            session: The agent session
            
        Returns:
            bool: True if feedback is 'valid', False otherwise
        """
        feedback = session.state.get('feedback', '').strip().lower()
        return feedback == 'valid'
    
    @staticmethod
    def needs_retry(session) -> bool:
        """
        Check if the critic rejected the schema (feedback contains 'retry').
        
        Args:
            session: The agent session
            
        Returns:
            bool: True if feedback contains 'retry', False otherwise
        """
        feedback = session.state.get('feedback', '').strip().lower()
        return 'retry' in feedback


# Example usage
if __name__ == "__main__":
    """
    Example usage of the SchemaCriticAgent.
    
    This demonstrates how to:
    1. Create a schema critic agent
    2. Use it with a make_agent_caller
    3. Call the agent to critique a proposed schema
    4. Check the feedback
    """
    import asyncio
    from helper import make_agent_caller
    
    async def example():
        # Create the agent
        critic_agent = SchemaCriticAgent(model="openai/gpt-4o-mini")
        agent = critic_agent.get_agent()
        
        # Create agent caller with initial state including a proposed construction plan
        caller = await make_agent_caller(agent, {
            "approved_user_goal": {
                "kind_of_graph": "supply chain analysis",
                "description": "A multi-level bill of materials for manufactured products."
            },
            "approved_files": [
                'assemblies.csv',
                'parts.csv',
                'products.csv'
            ],
            "proposed_construction_plan": {
                "Product": {
                    "construction_type": "node",
                    "source_file": "products.csv",
                    "label": "Product",
                    "unique_column_name": "product_id",
                    "properties": ["product_id", "name", "description"]
                },
                "Part": {
                    "construction_type": "node",
                    "source_file": "parts.csv",
                    "label": "Part",
                    "unique_column_name": "part_id",
                    "properties": ["part_id", "name", "type"]
                }
            }
        })
        
        # Call the agent
        await caller.call("Please review the proposed schema.")
        
        # Get the session and check feedback
        session = await caller.get_session()
        
        feedback = critic_agent.get_feedback(session)
        print(f"\nCritic Feedback: {feedback}")
        
        if critic_agent.is_valid(session):
            print("✅ Schema is valid!")
        elif critic_agent.needs_retry(session):
            print("⚠️ Schema needs improvements.")
        else:
            print("❓ Unexpected feedback format.")
    
    # Run the example
    asyncio.run(example())
