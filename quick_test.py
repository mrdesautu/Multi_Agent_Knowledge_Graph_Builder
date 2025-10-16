#!/usr/bin/env python3
"""
Quick Test - Minimal verification of agent functionality

Este script hace una verificación rápida del sistema sin ejecutar el flujo completo.

Usage:
    python quick_test.py

Author: Martin Rodrigo Morales
Date: October 2025
"""

def quick_test():
    """Quick test of all agents"""
    print("\n" + "="*70)
    print("  QUICK TEST - Agent System Verification")
    print("="*70 + "\n")
    
    # Test 1: Imports
    print("1. Testing imports...")
    try:
        from agents import (
            UserIntentAgent,
            SchemaProposalAgent,
            SchemaCriticAgent,
            SchemaRefinementLoop,
            KGConstructionAgent
        )
        import tools
        import helper
        print("   ✓ All imports successful\n")
    except Exception as e:
        print(f"   ✗ Import failed: {e}\n")
        return False
    
    # Test 2: Agent initialization
    print("2. Testing agent initialization...")
    try:
        agent1 = UserIntentAgent(model="gpt-4o-mini")
        agent2 = SchemaProposalAgent(model="gpt-4o-mini")
        agent3 = SchemaCriticAgent(model="gpt-4o-mini")
        agent4 = KGConstructionAgent(model="gpt-4o")
        print("   ✓ All agents initialized\n")
    except Exception as e:
        print(f"   ✗ Initialization failed: {e}\n")
        return False
    
    # Test 3: Tools
    print("3. Testing tools functions...")
    try:
        # Test basic tool state (without calling tools that need ToolContext)
        import tools
        
        # Verify tool module has expected functions
        expected_functions = [
            'set_perceived_user_goal',
            'approve_perceived_user_goal',
            'get_approved_user_goal',
            'propose_node_construction',
            'get_proposed_construction_plan'
        ]
        
        missing = [f for f in expected_functions if not hasattr(tools, f)]
        if missing:
            print(f"   ✗ Missing functions: {', '.join(missing)}\n")
            return False
        
        print("   ✓ All tool functions available\n")
    except Exception as e:
        print(f"   ✗ Tools failed: {e}\n")
        return False
    
    # Test 4: Environment
    print("4. Checking environment variables...")
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    required = ["OPENAI_API_KEY", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD"]
    missing = [var for var in required if not os.getenv(var)]
    
    if missing:
        print(f"   ⚠️  Missing variables: {', '.join(missing)}")
        print("   (Configure .env file before running main.py)\n")
    else:
        print("   ✓ All environment variables configured\n")
    
    print("="*70)
    print("✅ QUICK TEST PASSED - System is ready!")
    print("="*70 + "\n")
    
    print("Next steps:")
    print("  • Run full test: python test_system.py")
    print("  • Run workflow:  python main.py")
    print("  • View web UI:   python server.py\n")
    
    return True

if __name__ == "__main__":
    import sys
    success = quick_test()
    sys.exit(0 if success else 1)
