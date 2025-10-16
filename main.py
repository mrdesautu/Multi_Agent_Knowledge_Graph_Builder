"""
Main Entry Point for Knowledge Graph Construction System
=========================================================

This module provides the main workflow for building knowledge graphs
using a multi-agent system.
"""

import asyncio
import logging
from pathlib import Path

from agents import UserIntentAgent
from agents.schema_refinement_loop import SchemaRefinementLoop
from helper import make_agent_caller

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_user_intent_workflow():
    """
    Run the user intent workflow to capture the user's goal.
    
    Returns:
        Dictionary with the approved user goal
    """
    logger.info("=" * 80)
    logger.info("STEP 1: USER INTENT - Defining the Knowledge Graph Goal")
    logger.info("=" * 80)
    
    # Create the user intent agent
    user_intent = UserIntentAgent(model="openai/gpt-4o-mini")
    agent = user_intent.get_agent()
    
    logger.info(f"Agent created: {agent.name}")
    
    # Create agent caller
    caller = await make_agent_caller(agent)
    
    # Start the conversation
    logger.info("\nStarting conversation with user intent agent...")
    
    # Example goal - you can modify this or make it interactive
    goal_description = """
    I'd like a bill of materials graph (BOM graph) which includes all levels 
    from suppliers to finished product, which can support root-cause analysis.
    I'm concerned about possible manufacturing or supplier issues.
    """
    
    await caller.call(goal_description)
    
    # Approve the goal
    await caller.call("Yes, approve that goal.")
    
    # Get the session and approved goal
    session = await caller.get_session()
    approved_goal = session.state.get('approved_user_goal')
    
    logger.info(f"\n✅ User goal approved:")
    logger.info(f"   Kind of graph: {approved_goal.get('kind_of_graph')}")
    logger.info(f"   Description: {approved_goal.get('graph_description')}")
    
    # Also get approved files if available
    approved_files = session.state.get('approved_files', [])
    
    return {
        'approved_user_goal': approved_goal,
        'approved_files': approved_files
    }


async def run_schema_proposal_workflow(approved_goal: dict):
    """
    Run the schema proposal workflow using the refinement loop.
    
    Args:
        approved_goal: Dictionary with 'approved_user_goal' and 'approved_files'
        
    Returns:
        Dictionary with the session state including construction plan
    """
    logger.info("\n" + "=" * 80)
    logger.info("STEP 2: SCHEMA PROPOSAL - Analyzing Data and Proposing Schema")
    logger.info("=" * 80)
    
    # Create the schema refinement loop
    refinement = SchemaRefinementLoop(max_iterations=2, model="openai/gpt-4o-mini")
    loop_agent = refinement.get_loop_agent()
    
    # Initialize state with approved goal from Step 1
    initial_state = {
        "feedback": "",
        "approved_user_goal": approved_goal.get('approved_user_goal', {}),
        "approved_files": approved_goal.get('approved_files', [
            'products.csv',
            'assemblies.csv',
            'parts.csv',
            'part_supplier_mapping.csv',
            'suppliers.csv'
        ])
    }
    
    logger.info(f"User Goal: {initial_state['approved_user_goal']}")
    logger.info(f"Approved Files: {initial_state['approved_files']}")
    logger.info("\n⏱️  Starting schema refinement loop...")
    logger.info("   This may take 3-8 minutes depending on file complexity.\n")
    
    # Create agent caller and run the refinement loop
    caller = await make_agent_caller(loop_agent, initial_state)
    await caller.call("How can these files be imported?")
    
    # Get the final session state
    session = await caller.get_session()
    
    # Extract construction plan
    construction_plan = session.state.get('proposed_construction_plan', {})
    
    if construction_plan:
        logger.info(f"\n✅ Construction plan created with {len(construction_plan)} rules:")
        for key, rule in construction_plan.items():
            logger.info(f"   - {key}: {rule['construction_type']}")
    else:
        logger.warning("⚠️  No construction plan was created")
    
    # Check critic feedback
    feedback = session.state.get('feedback', '')
    if feedback == 'valid':
        logger.info("\n✅ Schema approved by critic!")
    elif feedback:
        logger.warning(f"\n⚠️  Final feedback: {feedback}")
    
    return session.state


async def run_kg_construction_workflow(schema_result: dict) -> dict:
    """
    Step 3: Knowledge Graph Construction
    
    Builds the complete knowledge graph from structured and unstructured data.
    Processes markdown files, extracts entities, and performs entity resolution.
    
    Args:
        schema_result (dict): The session state from Step 2 with construction plan
        
    Returns:
        dict: The KG construction results
    """
    logger.info("="*60)
    logger.info("STEP 3: KNOWLEDGE GRAPH CONSTRUCTION")
    logger.info("="*60)
    
    # Load domain graph (products) first
    logger.info("Loading domain graph (products)...")
    load_product_nodes()
    
    # Initialize KG Construction Agent
    kg_agent = KGConstructionAgent(model="gpt-4o")
    
    # Get construction plan from previous step
    approved_construction_plan = schema_result.get('proposed_construction_plan', {})
    
    # Define markdown files to process (these would come from approved_files in real scenario)
    approved_files = [
        "product_reviews/stockholm_chair_reviews.md",
        "product_reviews/uppsala_sofa_reviews.md",
        "product_reviews/malmo_desk_reviews.md",
        "product_reviews/gothenburg_table_reviews.md",
        "product_reviews/linkoping_bed_reviews.md"
    ]
    
    # Define approved entities (these would come from NER agent in full workflow)
    approved_entities = ['Product', 'Issue', 'Feature', 'Location']
    
    # Define approved fact types (these would come from fact extraction agent)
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
        },
        'used_in_location': {
            'subject_label': 'Product',
            'predicate_label': 'used_in_location',
            'object_label': 'Location'
        }
    }
    
    logger.info(f"Construction plan: {len(approved_construction_plan)} rules")
    logger.info(f"Files to process: {len(approved_files)}")
    logger.info(f"Entity types: {approved_entities}")
    logger.info("\n⏱️  Building knowledge graph...")
    logger.info("   This may take 5-15 minutes depending on file count.\n")
    
    # Build complete graph
    result = await kg_agent.build_complete_graph(
        approved_construction_plan,
        approved_files,
        approved_entities,
        approved_fact_types
    )
    
    logger.info(f"\n✅ Knowledge graph construction complete!")
    logger.info(f"   Files processed: {result['processing_results']['files_processed']}")
    logger.info(f"   Entities resolved: {result['resolution_results']['entities_processed']}")
    
    return result


async def main():
    """Main workflow orchestrator."""
    try:
        logger.info("🚀 Starting Knowledge Graph Construction System")
        logger.info("=" * 80)
        
        # Step 1: Capture user intent
        user_goal_result = await run_user_intent_workflow()
        
        # Step 2: Propose schema
        schema_result = await run_schema_proposal_workflow(user_goal_result)
        
        # Step 3: Construct knowledge graph
        kg_result = await run_kg_construction_workflow(schema_result)
        
        logger.info("\n" + "=" * 80)
        logger.info("✅ Workflow completed successfully")
        logger.info("=" * 80)
        
    except KeyboardInterrupt:
        logger.info("\n⚠️  Workflow interrupted by user")
    except Exception as e:
        logger.error(f"\n❌ Error in workflow: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    # Run the main workflow
    asyncio.run(main())
