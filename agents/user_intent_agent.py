"""
User Intent Agent
=================

Goal-oriented conversational agent that helps users define
the type of knowledge graph they want to build.

Input: None (interactive)
Output: `approved_user_goal` - dictionary with kind_of_graph and description
Tools: set_perceived_user_goal, approve_perceived_user_goal
"""

import logging
from typing import Optional, Dict, Any

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.sessions import Session

from tools import set_perceived_user_goal, approve_perceived_user_goal

logger = logging.getLogger(__name__)


class UserIntentAgent:
    """
    Agent for capturing and validating user intention about the knowledge graph.
    
    This agent:
    1. Collaborates with the user to understand their goal
    2. Records the perception of the goal using tools
    3. Requests explicit approval from the user
    4. Saves the approved goal in the session state
    """
    
    # Agent instructions
    ROLE_AND_GOAL = """
        You are an expert at knowledge graph use cases. 
        Your primary goal is to help the user come up with a knowledge graph use case.
    """
    
    CONVERSATIONAL_HINTS = """
        If the user is unsure what to do, make some suggestions based on classic use cases like:
        - social network involving friends, family, or professional relationships
        - logistics network with suppliers, customers, and partners
        - recommendation system with customers, products, and purchase patterns
        - fraud detection over multiple accounts with suspicious patterns of transactions
        - pop-culture graphs with movies, books, or music
    """
    
    OUTPUT_DEFINITION = """
        A user goal has two components:
        - kind_of_graph: at most 3 words describing the graph, for example "social network" or "USA freight logistics"
        - description: a few sentences about the intention of the graph, for example "A dynamic routing and delivery system for cargo." or "Analysis of product dependencies and supplier alternatives."
    """
    
    CHAIN_OF_THOUGHT = """
        Think carefully and collaborate with the user:
        1. Understand the user's goal, which is a kind_of_graph with description
        2. Ask clarifying questions as needed
        3. When you think you understand their goal, use the 'set_perceived_user_goal' tool to record your perception
        4. Present the perceived user goal to the user for confirmation
        5. If the user agrees, use the 'approve_perceived_user_goal' tool to approve the user goal. This will save the goal in state under the 'approved_user_goal' key.
    """
    
    def __init__(self, model: str = "openai/gpt-4o-mini"):
        """
        Initialize the user intent agent.
        
        Args:
            model: LLM model to use (default: gpt-4o-mini)
        """
        self.model = LiteLlm(model=model)
        self.agent = self._create_agent()
        logger.info(f"UserIntentAgent created with model {model}")
    
    def _create_agent(self) -> Agent:
        """Create and configure the ADK agent."""
        complete_instruction = f"""
        {self.ROLE_AND_GOAL}
        {self.CONVERSATIONAL_HINTS}
        {self.OUTPUT_DEFINITION}
        {self.CHAIN_OF_THOUGHT}
        """
        
        return Agent(
            name="user_intent_agent_v1",
            model=self.model,
            description="Helps the user ideate on a knowledge graph use case.",
            instruction=complete_instruction,
            tools=[set_perceived_user_goal, approve_perceived_user_goal],
        )
    
    def get_agent(self) -> Agent:
        """Return the configured ADK agent."""
        return self.agent
    
    @staticmethod
    def validate_approved_goal(session: Session) -> bool:
        """
        Validate that the goal has been approved in the session.
        
        Args:
            session: Current session
            
        Returns:
            True if an approved goal exists, False otherwise
        """
        return 'approved_user_goal' in session.state
    
    @staticmethod
    def get_approved_goal(session: Session) -> Optional[Dict[str, Any]]:
        """
        Get the approved goal from the session.
        
        Args:
            session: Current session
            
        Returns:
            Dictionary with the approved goal or None if it doesn't exist
        """
        return session.state.get('approved_user_goal')


# Example usage
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create agent
    user_intent = UserIntentAgent(model="openai/gpt-4o-mini")
    agent = user_intent.get_agent()
    
    print(f"✅ Agent created: {agent.name}")
    print(f"   Description: {agent.description}")
    print(f"   Tools: {len(agent.tools)}")
