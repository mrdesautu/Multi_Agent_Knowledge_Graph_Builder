"""
Schema Refinement Loop

This module creates a refinement loop that coordinates the Schema Proposal and Schema Critic
agents using the critic pattern. The loop iterates until the critic approves the schema or
the maximum number of iterations is reached.
"""

from google.adk.agents import LoopAgent, BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.agents.callback_context import CallbackContext
from google.adk.events import Event, EventActions
from typing import AsyncGenerator

from .schema_proposal_agent import SchemaProposalAgent
from .schema_critic_agent import SchemaCriticAgent


class CheckStatusAndEscalate(BaseAgent):
    """
    Helper agent that checks the critic's feedback and determines whether to continue
    the refinement loop or escalate (stop).
    
    This agent examines the 'feedback' key in the session state. If the feedback is 'valid',
    it escalates (stops the loop). Otherwise, it continues the loop for another iteration.
    """
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        """
        Check the feedback and decide whether to escalate.
        
        Args:
            ctx (InvocationContext): The invocation context with session state
            
        Yields:
            Event: An event with escalate=True if feedback is 'valid', False otherwise
        """
        feedback = ctx.session.state.get("feedback", "valid")
        should_stop = (feedback == "valid")
        yield Event(author=self.name, actions=EventActions(escalate=should_stop))


class SchemaRefinementLoop:
    """
    Refinement loop that coordinates Schema Proposal and Schema Critic agents.
    
    This loop implements the critic pattern:
    1. SchemaProposalAgent proposes a schema
    2. SchemaCriticAgent reviews and provides feedback
    3. CheckStatusAndEscalate decides whether to continue or stop
    4. If not 'valid', loop returns to step 1 with feedback
    
    The loop continues until the critic approves (feedback='valid') or max_iterations is reached.
    
    Attributes:
        max_iterations (int): Maximum number of refinement iterations
        model (str): The LLM model to use for both agents
        loop_agent (LoopAgent): The configured loop agent
    """
    
    def __init__(self, max_iterations: int = 2, model: str = "openai/gpt-4o-mini"):
        """
        Initialize the Schema Refinement Loop.
        
        Args:
            max_iterations (int): Maximum number of refinement cycles (default: 2)
            model (str): The LLM model to use (default: "openai/gpt-4o-mini")
        """
        self.max_iterations = max_iterations
        self.model = model
        self.loop_agent = self._create_loop()
    
    def _create_loop(self) -> LoopAgent:
        """
        Create the refinement loop with all sub-agents.
        
        Returns:
            LoopAgent: Configured loop agent with proposal, critic, and checker agents
        """
        # Create the sub-agents
        proposal_agent = SchemaProposalAgent(model=self.model)
        critic_agent = SchemaCriticAgent(model=self.model)
        checker = CheckStatusAndEscalate(name="StopChecker")
        
        # Helper function to log loop entry
        def log_agent(callback_context: CallbackContext) -> None:
            print(f"\n### Entering Agent: {callback_context.agent_name}")
        
        # Create and return the loop agent
        return LoopAgent(
            name="schema_refinement_loop",
            description="Analyzes approved files to propose a schema based on user intent and feedback",
            max_iterations=self.max_iterations,
            sub_agents=[
                proposal_agent.get_agent(),
                critic_agent.get_agent(),
                checker
            ],
            before_agent_callback=log_agent
        )
    
    def get_loop_agent(self) -> LoopAgent:
        """
        Get the configured loop agent.
        
        Returns:
            LoopAgent: The loop agent instance
        """
        return self.loop_agent


# Example usage
if __name__ == "__main__":
    """
    Example usage of the SchemaRefinementLoop.
    
    This demonstrates how to:
    1. Create a refinement loop
    2. Use it with make_agent_caller
    3. Run the loop until schema is approved
    4. Retrieve the final construction plan
    """
    import asyncio
    from helper import make_agent_caller
    
    async def example():
        # Create the refinement loop
        refinement = SchemaRefinementLoop(max_iterations=2, model="openai/gpt-4o-mini")
        loop_agent = refinement.get_loop_agent()
        
        # Create agent caller with initial state
        caller = await make_agent_caller(loop_agent, {
            "feedback": "",
            "approved_user_goal": {
                "kind_of_graph": "supply chain analysis",
                "description": "A multi-level bill of materials for manufactured products, useful for root cause analysis."
            },
            "approved_files": [
                'products.csv',
                'assemblies.csv',
                'parts.csv',
                'part_supplier_mapping.csv',
                'suppliers.csv'
            ]
        })
        
        # Run the refinement loop
        print("Starting schema refinement loop...")
        print("This may take 3-8 minutes depending on file complexity.")
        
        await caller.call("How can these files be imported?")
        
        # Get the final session state
        session = await caller.get_session()
        
        print("\n" + "="*60)
        print("REFINEMENT LOOP COMPLETE")
        print("="*60)
        
        # Check if construction plan was approved
        if 'proposed_construction_plan' in session.state:
            plan = session.state['proposed_construction_plan']
            print(f"\n✅ Construction plan created with {len(plan)} rules:")
            for key, rule in plan.items():
                print(f"   - {key}: {rule['construction_type']}")
        
        # Check feedback
        if 'feedback' in session.state:
            feedback = session.state['feedback']
            if feedback == 'valid':
                print("\n✅ Schema approved by critic!")
            else:
                print(f"\n⚠️ Final feedback: {feedback}")
    
    # Run the example
    asyncio.run(example())
