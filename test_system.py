#!/usr/bin/env python3
"""
Test Script - Knowledge Graph Construction System

Este script verifica que todos los componentes del sistema funcionen correctamente:
1. Imports de todos los agentes
2. Conexión a Neo4j
3. API keys configuradas
4. Flujo básico de cada agente

Usage:
    python test_system.py

Author: Martin Rodrigo Morales
Date: October 2025
"""

import sys
import os
from pathlib import Path

# Colors para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.CYAN}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}{text:^70}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_test(name, status, message=""):
    icon = f"{Colors.GREEN}✓{Colors.END}" if status else f"{Colors.RED}✗{Colors.END}"
    print(f"{icon} {name:<50} ", end="")
    if message:
        color = Colors.GREEN if status else Colors.RED
        print(f"{color}{message}{Colors.END}")
    else:
        print()

def test_imports():
    """Test 1: Verificar que todos los módulos se importen correctamente"""
    print_header("TEST 1: VERIFICACIÓN DE IMPORTS")
    
    tests = []
    
    # Test agents imports
    try:
        from agents import UserIntentAgent
        tests.append(("UserIntentAgent", True, "OK"))
    except Exception as e:
        tests.append(("UserIntentAgent", False, str(e)))
    
    try:
        from agents import SchemaProposalAgent
        tests.append(("SchemaProposalAgent", True, "OK"))
    except Exception as e:
        tests.append(("SchemaProposalAgent", False, str(e)))
    
    try:
        from agents import SchemaCriticAgent
        tests.append(("SchemaCriticAgent", True, "OK"))
    except Exception as e:
        tests.append(("SchemaCriticAgent", False, str(e)))
    
    try:
        from agents import SchemaRefinementLoop
        tests.append(("SchemaRefinementLoop", True, "OK"))
    except Exception as e:
        tests.append(("SchemaRefinementLoop", False, str(e)))
    
    try:
        from agents import KGConstructionAgent
        tests.append(("KGConstructionAgent", True, "OK"))
    except Exception as e:
        tests.append(("KGConstructionAgent", False, str(e)))
    
    # Test other modules
    try:
        import tools
        tests.append(("tools module", True, "OK"))
    except Exception as e:
        tests.append(("tools module", False, str(e)))
    
    try:
        import helper
        tests.append(("helper module", True, "OK"))
    except Exception as e:
        tests.append(("helper module", False, str(e)))
    
    try:
        import neo4j_for_adk
        tests.append(("neo4j_for_adk module", True, "OK"))
    except Exception as e:
        tests.append(("neo4j_for_adk module", False, str(e)))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} imports successful{Colors.END}")
    
    return passed == total

def test_environment():
    """Test 2: Verificar configuración del ambiente"""
    print_header("TEST 2: VERIFICACIÓN DE VARIABLES DE AMBIENTE")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    tests = []
    
    # Check .env file exists
    env_file = Path(".env")
    if env_file.exists():
        tests.append((".env file exists", True, "Found"))
    else:
        tests.append((".env file exists", False, "Not found - copy .env.example"))
    
    # Check required environment variables
    required_vars = [
        "OPENAI_API_KEY",
        "NEO4J_URI",
        "NEO4J_USER",
        "NEO4J_PASSWORD"
    ]
    
    for var in required_vars:
        value = os.getenv(var)
        if value and value != "your-key-here":
            tests.append((f"{var}", True, "Configured"))
        else:
            tests.append((f"{var}", False, "Not configured"))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} environment checks passed{Colors.END}")
    
    return passed == total

def test_neo4j_connection():
    """Test 3: Verificar conexión a Neo4j"""
    print_header("TEST 3: VERIFICACIÓN DE CONEXIÓN NEO4J")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    tests = []
    
    try:
        from neo4j import GraphDatabase
        import os
        
        uri = os.getenv("NEO4J_URI")
        user = os.getenv("NEO4J_USER")
        password = os.getenv("NEO4J_PASSWORD")
        
        if not all([uri, user, password]):
            tests.append(("Neo4j credentials", False, "Missing credentials"))
        else:
            tests.append(("Neo4j credentials", True, "Found"))
            
            try:
                driver = GraphDatabase.driver(uri, auth=(user, password))
                driver.verify_connectivity()
                tests.append(("Neo4j connection", True, "Connected"))
                
                # Test query
                with driver.session() as session:
                    result = session.run("RETURN 1 as test")
                    record = result.single()
                    if record["test"] == 1:
                        tests.append(("Neo4j query test", True, "Query successful"))
                    else:
                        tests.append(("Neo4j query test", False, "Unexpected result"))
                
                driver.close()
                
            except Exception as e:
                tests.append(("Neo4j connection", False, str(e)))
                tests.append(("Neo4j query test", False, "Skipped"))
    
    except Exception as e:
        tests.append(("Neo4j driver", False, str(e)))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} Neo4j checks passed{Colors.END}")
    
    return passed == total

def test_openai_connection():
    """Test 4: Verificar conexión a OpenAI"""
    print_header("TEST 4: VERIFICACIÓN DE OPENAI API")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    tests = []
    
    try:
        import openai
        import os
        
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key or api_key == "your-key-here":
            tests.append(("OpenAI API key", False, "Not configured"))
        else:
            tests.append(("OpenAI API key", True, "Found"))
            
            try:
                client = openai.OpenAI(api_key=api_key)
                
                # Test with a simple completion
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": "Say 'test'"}],
                    max_tokens=5
                )
                
                if response and response.choices:
                    tests.append(("OpenAI API connection", True, "API responding"))
                else:
                    tests.append(("OpenAI API connection", False, "No response"))
                
            except Exception as e:
                tests.append(("OpenAI API connection", False, str(e)))
    
    except Exception as e:
        tests.append(("OpenAI module", False, str(e)))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} OpenAI checks passed{Colors.END}")
    
    return passed == total

def test_agent_initialization():
    """Test 5: Verificar inicialización de agentes"""
    print_header("TEST 5: VERIFICACIÓN DE INICIALIZACIÓN DE AGENTES")
    
    tests = []
    
    try:
        from agents import UserIntentAgent
        agent = UserIntentAgent(model="gpt-4o-mini")
        tests.append(("UserIntentAgent initialization", True, "OK"))
    except Exception as e:
        tests.append(("UserIntentAgent initialization", False, str(e)))
    
    try:
        from agents import SchemaProposalAgent
        agent = SchemaProposalAgent(model="gpt-4o-mini")
        tests.append(("SchemaProposalAgent initialization", True, "OK"))
    except Exception as e:
        tests.append(("SchemaProposalAgent initialization", False, str(e)))
    
    try:
        from agents import SchemaCriticAgent
        agent = SchemaCriticAgent(model="gpt-4o-mini")
        tests.append(("SchemaCriticAgent initialization", True, "OK"))
    except Exception as e:
        tests.append(("SchemaCriticAgent initialization", False, str(e)))
    
    try:
        from agents import KGConstructionAgent
        agent = KGConstructionAgent(model="gpt-4o")
        tests.append(("KGConstructionAgent initialization", True, "OK"))
    except Exception as e:
        tests.append(("KGConstructionAgent initialization", False, str(e)))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} agents initialized{Colors.END}")
    
    return passed == total

def test_tools():
    """Test 6: Verificar funciones de tools"""
    print_header("TEST 6: VERIFICACIÓN DE TOOLS")
    
    tests = []
    
    try:
        import tools
        
        # Test user intent tools
        try:
            result = tools.set_perceived_user_goal("Test goal")
            tests.append(("set_perceived_user_goal", True, "OK"))
        except Exception as e:
            tests.append(("set_perceived_user_goal", False, str(e)))
        
        try:
            result = tools.approve_perceived_user_goal()
            tests.append(("approve_perceived_user_goal", True, "OK"))
        except Exception as e:
            tests.append(("approve_perceived_user_goal", False, str(e)))
        
        try:
            result = tools.get_approved_user_goal()
            tests.append(("get_approved_user_goal", True, "OK"))
        except Exception as e:
            tests.append(("get_approved_user_goal", False, str(e)))
        
        # Test construction plan tools
        try:
            plan = {
                "nodes": [{"label": "TestNode", "csv_name": "test.csv"}],
                "relationships": []
            }
            result = tools.propose_node_construction("TestNode", "test.csv", ["id"], ["name"])
            tests.append(("propose_node_construction", True, "OK"))
        except Exception as e:
            tests.append(("propose_node_construction", False, str(e)))
        
        try:
            result = tools.get_proposed_construction_plan()
            tests.append(("get_proposed_construction_plan", True, "OK"))
        except Exception as e:
            tests.append(("get_proposed_construction_plan", False, str(e)))
        
    except Exception as e:
        tests.append(("tools import", False, str(e)))
    
    # Print results
    for name, status, message in tests:
        print_test(name, status, message)
    
    passed = sum(1 for _, status, _ in tests if status)
    total = len(tests)
    print(f"\n{Colors.BOLD}Result: {passed}/{total} tool functions working{Colors.END}")
    
    return passed == total

def main():
    """Run all tests"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║     KNOWLEDGE GRAPH CONSTRUCTION SYSTEM - TEST SUITE            ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}\n")
    
    results = []
    
    # Run all tests
    results.append(("Imports", test_imports()))
    results.append(("Environment", test_environment()))
    results.append(("Neo4j Connection", test_neo4j_connection()))
    results.append(("OpenAI API", test_openai_connection()))
    results.append(("Agent Initialization", test_agent_initialization()))
    results.append(("Tools Functions", test_tools()))
    
    # Final summary
    print_header("RESUMEN FINAL")
    
    for name, status in results:
        icon = f"{Colors.GREEN}✓{Colors.END}" if status else f"{Colors.RED}✗{Colors.END}"
        status_text = f"{Colors.GREEN}PASSED{Colors.END}" if status else f"{Colors.RED}FAILED{Colors.END}"
        print(f"{icon} {name:<30} {status_text}")
    
    passed = sum(1 for _, status in results if status)
    total = len(results)
    
    print(f"\n{Colors.BOLD}{'='*70}{Colors.END}")
    if passed == total:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ ALL TESTS PASSED ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.GREEN}🎉 El sistema está listo para ejecutarse!{Colors.END}")
        print(f"\n{Colors.CYAN}Puedes ejecutar:{Colors.END}")
        print(f"  {Colors.BOLD}python main.py{Colors.END}  # Para el flujo completo")
        print(f"  {Colors.BOLD}python server.py{Colors.END}  # Para la interfaz web")
        return 0
    else:
        print(f"{Colors.RED}{Colors.BOLD}✗ SOME TESTS FAILED ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.YELLOW}⚠️  Revisa los errores arriba y corrige antes de ejecutar.{Colors.END}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
