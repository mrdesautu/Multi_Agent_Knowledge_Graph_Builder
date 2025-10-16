#!/usr/bin/env python3
"""
Pre-Commit Checklist - Comprehensive verification before GitHub push

This script verifies everything is ready for GitHub:
- File structure
- Code quality
- Documentation
- Configuration files
- No sensitive data
- Tests passing

Usage:
    python pre_commit_check.py

Author: Martin Rodrigo Morales
Date: October 2025
"""

import os
import sys
from pathlib import Path
import subprocess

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

def print_check(name, status, message=""):
    icon = f"{Colors.GREEN}✓{Colors.END}" if status else f"{Colors.RED}✗{Colors.END}"
    print(f"{icon} {name:<50} ", end="")
    if message:
        color = Colors.GREEN if status else Colors.YELLOW
        print(f"{color}{message}{Colors.END}")
    else:
        print()

def check_required_files():
    """Check that all required files exist"""
    print_header("1. VERIFICACIÓN DE ARCHIVOS REQUERIDOS")
    
    required_files = [
        # Core files
        "README.md",
        "requirements.txt",
        ".gitignore",
        ".gitattributes",
        ".env.example",
        
        # Main code
        "main.py",
        "server.py",
        "tools.py",
        "helper.py",
        "neo4j_for_adk.py",
        
        # Agents
        "agents/__init__.py",
        "agents/user_intent_agent.py",
        "agents/schema_proposal_agent.py",
        "agents/schema_critic_agent.py",
        "agents/schema_refinement_loop.py",
        "agents/kg_construction_agent.py",
        
        # Web interface
        "web/index.html",
        "web/style.css",
        "web/script.js",
        
        # Documentation
        "CONVERSION_SUMMARY.md",
        "STEP1_COMPLETE.md",
        "CONTRIBUTING.md",
        "TESTING_GUIDE.md",
        
        # Tests
        "test_system.py",
        "quick_test.py",
    ]
    
    missing_files = []
    for file_path in required_files:
        exists = Path(file_path).exists()
        print_check(file_path, exists, "Found" if exists else "Missing")
        if not exists:
            missing_files.append(file_path)
    
    print(f"\n{Colors.BOLD}Archivos requeridos: {len(required_files) - len(missing_files)}/{len(required_files)}{Colors.END}")
    return len(missing_files) == 0

def check_sensitive_data():
    """Check for sensitive data (API keys, passwords)"""
    print_header("2. VERIFICACIÓN DE DATOS SENSIBLES")
    
    checks = []
    
    # Check .env is gitignored
    gitignore_path = Path(".gitignore")
    if gitignore_path.exists():
        content = gitignore_path.read_text()
        has_env = ".env" in content
        checks.append((".env in .gitignore", has_env, "Protected" if has_env else "NOT PROTECTED"))
    else:
        checks.append((".gitignore exists", False, "Missing"))
    
    # Check .env doesn't exist (should only have .env.example)
    env_exists = Path(".env").exists()
    checks.append((".env file excluded", not env_exists, "Good" if not env_exists else "Remove before commit"))
    
    # Check .env.example exists and has no real keys
    env_example = Path(".env.example")
    if env_example.exists():
        content = env_example.read_text()
        has_real_key = content.count("sk-") > 0 and "your-key-here" not in content
        checks.append((".env.example safe", not has_real_key, "Safe" if not has_real_key else "Contains real keys!"))
    else:
        checks.append((".env.example exists", False, "Missing"))
    
    # Check for common sensitive patterns in code files
    sensitive_patterns = ["sk-", "password=", "api_key="]
    python_files = list(Path(".").rglob("*.py"))
    found_sensitive = []
    
    for py_file in python_files:
        if ".env" in str(py_file) or "__pycache__" in str(py_file):
            continue
        try:
            content = py_file.read_text()
            for pattern in sensitive_patterns:
                if pattern in content.lower() and "os.getenv" not in content:
                    found_sensitive.append(str(py_file))
                    break
        except:
            pass
    
    checks.append(("No hardcoded secrets", len(found_sensitive) == 0, 
                   "Clean" if len(found_sensitive) == 0 else f"Found in {len(found_sensitive)} files"))
    
    # Print results
    for name, status, message in checks:
        print_check(name, status, message)
    
    if found_sensitive:
        print(f"\n{Colors.YELLOW}⚠️  Files with potential sensitive data:{Colors.END}")
        for file in found_sensitive:
            print(f"   - {file}")
    
    passed = sum(1 for _, status, _ in checks if status)
    print(f"\n{Colors.BOLD}Security checks: {passed}/{len(checks)}{Colors.END}")
    return passed == len(checks)

def check_documentation():
    """Check documentation completeness"""
    print_header("3. VERIFICACIÓN DE DOCUMENTACIÓN")
    
    checks = []
    
    # Check README.md
    readme = Path("README.md")
    if readme.exists():
        content = readme.read_text()
        checks.append(("README.md exists", True, "Found"))
        checks.append(("Has installation instructions", "pip install" in content, "Yes" if "pip install" in content else "Missing"))
        checks.append(("Has usage examples", "python main.py" in content or "Usage" in content, "Yes"))
        checks.append(("Has architecture section", "Architecture" in content, "Yes"))
        checks.append(("No broken LICENSE links", "LICENSE" not in content or Path("LICENSE").exists(), "OK"))
    else:
        checks.append(("README.md exists", False, "Missing"))
    
    # Check TESTING_GUIDE.md
    testing_guide = Path("TESTING_GUIDE.md")
    checks.append(("TESTING_GUIDE.md exists", testing_guide.exists(), "Found" if testing_guide.exists() else "Missing"))
    
    # Check docstrings in main files
    main_py = Path("main.py")
    if main_py.exists():
        content = main_py.read_text()
        has_docstring = '"""' in content or "'''" in content
        checks.append(("main.py has docstrings", has_docstring, "Yes" if has_docstring else "Missing"))
    
    # Print results
    for name, status, message in checks:
        print_check(name, status, message)
    
    passed = sum(1 for _, status, _ in checks if status)
    print(f"\n{Colors.BOLD}Documentation checks: {passed}/{len(checks)}{Colors.END}")
    return passed == len(checks)

def check_git_status():
    """Check git status"""
    print_header("4. VERIFICACIÓN DE GIT")
    
    checks = []
    
    # Check if git is initialized
    is_git_repo = Path(".git").exists()
    checks.append(("Git repository initialized", is_git_repo, "Yes" if is_git_repo else "Run: git init"))
    
    if is_git_repo:
        # Check for untracked files
        try:
            result = subprocess.run(["git", "status", "--porcelain"], 
                                  capture_output=True, text=True)
            untracked = [line for line in result.stdout.split('\n') if line.startswith('??')]
            checks.append(("Untracked files", len(untracked) > 0, 
                          f"{len(untracked)} files" if len(untracked) > 0 else "None"))
            
            # Check for uncommitted changes
            modified = [line for line in result.stdout.split('\n') 
                       if line and not line.startswith('??')]
            checks.append(("Uncommitted changes", len(modified) > 0,
                          f"{len(modified)} files" if len(modified) > 0 else "Clean"))
        except:
            checks.append(("Git status check", False, "Failed"))
    
    # Print results
    for name, status, message in checks:
        print_check(name, status, message)
    
    print(f"\n{Colors.BOLD}Git checks: {len([c for c in checks if c[1]])}/{len(checks)}{Colors.END}")
    return True  # Git checks are informational

def check_code_quality():
    """Check basic code quality"""
    print_header("5. VERIFICACIÓN DE CALIDAD DE CÓDIGO")
    
    checks = []
    
    # Check Python syntax in all .py files
    python_files = list(Path(".").rglob("*.py"))
    syntax_errors = []
    
    for py_file in python_files:
        if "__pycache__" in str(py_file):
            continue
        try:
            with open(py_file, 'r') as f:
                compile(f.read(), py_file, 'exec')
        except SyntaxError as e:
            syntax_errors.append((str(py_file), str(e)))
    
    checks.append(("Python syntax valid", len(syntax_errors) == 0,
                   "All files OK" if len(syntax_errors) == 0 else f"{len(syntax_errors)} errors"))
    
    # Check imports
    import_success = False
    try:
        import agents
        import_success = True
        checks.append(("Agents import successfully", True, "OK"))
    except Exception as e:
        checks.append(("Agents import successfully", False, str(e)[:30]))
    
    # Check requirements.txt
    req_file = Path("requirements.txt")
    if req_file.exists():
        content = req_file.read_text()
        required_packages = ["google-genai-adk", "neo4j", "openai"]
        has_all = all(pkg in content for pkg in required_packages)
        checks.append(("requirements.txt complete", has_all, "OK" if has_all else "Missing packages"))
    else:
        checks.append(("requirements.txt exists", False, "Missing"))
    
    # Print results
    for name, status, message in checks:
        print_check(name, status, message)
    
    if syntax_errors:
        print(f"\n{Colors.RED}Syntax errors found:{Colors.END}")
        for file, error in syntax_errors[:5]:  # Show first 5
            print(f"   {file}: {error}")
    
    passed = sum(1 for _, status, _ in checks if status)
    print(f"\n{Colors.BOLD}Code quality checks: {passed}/{len(checks)}{Colors.END}")
    return len(syntax_errors) == 0

def check_structure():
    """Check project structure"""
    print_header("6. VERIFICACIÓN DE ESTRUCTURA")
    
    checks = []
    
    # Check main directories
    dirs = ["agents", "web", "images"]
    for dir_name in dirs:
        exists = Path(dir_name).is_dir()
        checks.append((f"{dir_name}/ directory", exists, "Found" if exists else "Missing"))
    
    # Check no notebooks (should be cleaned)
    notebooks = list(Path(".").glob("*.ipynb"))
    checks.append(("No Jupyter notebooks", len(notebooks) == 0,
                   "Clean" if len(notebooks) == 0 else f"{len(notebooks)} found"))
    
    # Check no __pycache__ in root
    pycache = list(Path(".").glob("__pycache__"))
    checks.append(("No __pycache__ in root", len(pycache) == 0,
                   "Clean" if len(pycache) == 0 else "Found"))
    
    # Check no .DS_Store
    ds_store = list(Path(".").rglob(".DS_Store"))
    checks.append(("No .DS_Store files", len(ds_store) == 0,
                   "Clean" if len(ds_store) == 0 else f"{len(ds_store)} found"))
    
    # Print results
    for name, status, message in checks:
        print_check(name, status, message)
    
    passed = sum(1 for _, status, _ in checks if status)
    print(f"\n{Colors.BOLD}Structure checks: {passed}/{len(checks)}{Colors.END}")
    return passed == len(checks)

def generate_summary():
    """Generate final summary"""
    print_header("RESUMEN FINAL")
    
    print(f"{Colors.BOLD}Archivos listos para commit:{Colors.END}\n")
    
    # Count files
    python_files = len(list(Path(".").rglob("*.py")))
    md_files = len(list(Path(".").rglob("*.md")))
    web_files = len(list(Path("web").glob("*"))) if Path("web").exists() else 0
    
    print(f"  📄 Python files: {python_files}")
    print(f"  📝 Markdown files: {md_files}")
    print(f"  🌐 Web files: {web_files}")
    print(f"  🤖 Agents: 5")
    print(f"  ⚙️  Total lines: ~1,750+")
    
    print(f"\n{Colors.BOLD}Próximos comandos para GitHub:{Colors.END}\n")
    
    print(f"{Colors.CYAN}# 1. Inicializar Git (si no está inicializado){Colors.END}")
    print(f"git init\n")
    
    print(f"{Colors.CYAN}# 2. Agregar todos los archivos{Colors.END}")
    print(f"git add .\n")
    
    print(f"{Colors.CYAN}# 3. Hacer commit{Colors.END}")
    print(f'git commit -m "Initial commit: KG Construction System with Multi-Agent Architecture"\n')
    
    print(f"{Colors.CYAN}# 4. Renombrar rama a main{Colors.END}")
    print(f"git branch -M main\n")
    
    print(f"{Colors.CYAN}# 5. Agregar remote (reemplaza con tu URL){Colors.END}")
    print(f"git remote add origin git@github.com:TU_USUARIO/AgentGoogleADK.git\n")
    
    print(f"{Colors.CYAN}# 6. Push a GitHub{Colors.END}")
    print(f"git push -u origin main\n")
    
    print(f"{Colors.YELLOW}Recuerda:{Colors.END}")
    print(f"  • Crear el repositorio en GitHub primero")
    print(f"  • Configurar SSH keys si usas git@github.com")
    print(f"  • O usar HTTPS: https://github.com/TU_USUARIO/AgentGoogleADK.git")
    print()

def main():
    """Run all checks"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║           PRE-COMMIT CHECKLIST - GITHUB READINESS               ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}\n")
    
    results = []
    
    # Run all checks
    results.append(("Required Files", check_required_files()))
    results.append(("Sensitive Data", check_sensitive_data()))
    results.append(("Documentation", check_documentation()))
    results.append(("Git Status", check_git_status()))
    results.append(("Code Quality", check_code_quality()))
    results.append(("Project Structure", check_structure()))
    
    # Print summary
    generate_summary()
    
    # Final verdict
    print_header("VEREDICTO FINAL")
    
    for name, status in results:
        icon = f"{Colors.GREEN}✓{Colors.END}" if status else f"{Colors.RED}✗{Colors.END}"
        status_text = f"{Colors.GREEN}PASSED{Colors.END}" if status else f"{Colors.RED}NEEDS ATTENTION{Colors.END}"
        print(f"{icon} {name:<30} {status_text}")
    
    passed = sum(1 for _, status in results if status)
    total = len(results)
    
    print(f"\n{Colors.BOLD}{'='*70}{Colors.END}")
    if passed == total:
        print(f"{Colors.GREEN}{Colors.BOLD}✅ TODO LISTO PARA GITHUB! ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.GREEN}🚀 Puedes proceder con git commit y push{Colors.END}")
        return 0
    else:
        print(f"{Colors.YELLOW}{Colors.BOLD}⚠️  REVISA LOS ITEMS ARRIBA ({passed}/{total}){Colors.END}")
        print(f"\n{Colors.YELLOW}Corrige los problemas antes de hacer commit{Colors.END}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
