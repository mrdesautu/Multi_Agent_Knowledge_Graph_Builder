# 🧪 Guía de Pruebas - Knowledge Graph Construction System

Esta guía te ayudará a verificar que todo el flujo de agentes funcione correctamente.

## 📋 Índice

1. [Tests Rápidos](#tests-rápidos)
2. [Tests Completos](#tests-completos)
3. [Verificación del Flujo Paso a Paso](#verificación-del-flujo-paso-a-paso)
4. [Tests de Integración](#tests-de-integración)
5. [Troubleshooting](#troubleshooting)

---

## 🚀 Tests Rápidos

### 1. Verificación Básica (30 segundos)

```bash
# Test rápido de imports y configuración
python quick_test.py
```

**Qué verifica:**
- ✓ Imports de todos los agentes
- ✓ Inicialización de agentes
- ✓ Funciones de tools disponibles
- ✓ Variables de ambiente configuradas

**Resultado esperado:**
```
======================================================================
✅ QUICK TEST PASSED - System is ready!
======================================================================
```

### 2. Test Completo del Sistema (2-3 minutos)

```bash
# Test exhaustivo de todos los componentes
python test_system.py
```

**Qué verifica:**
- ✓ Imports de módulos
- ✓ Variables de ambiente (.env)
- ✓ Conexión a Neo4j
- ✓ Conexión a OpenAI API
- ✓ Inicialización de agentes
- ✓ Funciones de tools

**Resultado esperado:**
```
✓ ALL TESTS PASSED (6/6)
🎉 El sistema está listo para ejecutarse!
```

---

## 🔬 Tests Completos

### Test 1: Imports y Módulos

```python
# Ejecuta en Python interactivo
python3

>>> from agents import *
>>> print("✓ UserIntentAgent:", UserIntentAgent)
>>> print("✓ SchemaProposalAgent:", SchemaProposalAgent)
>>> print("✓ SchemaCriticAgent:", SchemaCriticAgent)
>>> print("✓ SchemaRefinementLoop:", SchemaRefinementLoop)
>>> print("✓ KGConstructionAgent:", KGConstructionAgent)
```

### Test 2: Inicialización de Agentes

```python
# Cada agente debe inicializarse sin errores
from agents import *

# Step 1 Agent
agent1 = UserIntentAgent(model="gpt-4o-mini")
print("✓ UserIntentAgent initialized")

# Step 2 Agents
agent2 = SchemaProposalAgent(model="gpt-4o-mini")
print("✓ SchemaProposalAgent initialized")

agent3 = SchemaCriticAgent(model="gpt-4o-mini")
print("✓ SchemaCriticAgent initialized")

loop = SchemaRefinementLoop(
    proposal_agent=agent2,
    critic_agent=agent3,
    max_iterations=2
)
print("✓ SchemaRefinementLoop initialized")

# Step 3 Agent
agent4 = KGConstructionAgent(model="gpt-4o")
print("✓ KGConstructionAgent initialized")
```

### Test 3: Conexión Neo4j

```python
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv("NEO4J_URI")
user = os.getenv("NEO4J_USER", "neo4j")
password = os.getenv("NEO4J_PASSWORD")

driver = GraphDatabase.driver(uri, auth=(user, password))

# Test de conexión
try:
    driver.verify_connectivity()
    print("✓ Neo4j connected!")
    
    # Test de query
    with driver.session() as session:
        result = session.run("RETURN 'Hello Neo4j!' as message")
        print(f"✓ Query result: {result.single()['message']}")
    
finally:
    driver.close()
```

### Test 4: OpenAI API

```python
import openai
import os
from dotenv import load_dotenv

load_dotenv()

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Test simple
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say 'OpenAI works!'"}],
    max_tokens=10
)

print(f"✓ OpenAI response: {response.choices[0].message.content}")
```

---

## 🔄 Verificación del Flujo Paso a Paso

### Opción A: Flujo Completo (10-20 minutos)

```bash
# Ejecuta el flujo completo end-to-end
python main.py
```

**Qué hace:**
1. **Step 1:** UserIntentAgent captura tu objetivo
2. **Step 2:** SchemaProposalAgent analiza archivos CSV
3. **Step 2:** SchemaCriticAgent valida el schema
4. **Step 2:** Refinement loop (max 2 iteraciones)
5. **Step 3:** KGConstructionAgent construye el grafo

**Salida esperada:**
```
=== STEP 1: User Intent ===
[Conversación interactiva]
✓ Goal approved

=== STEP 2: Schema Proposal ===
[Análisis de CSVs]
✓ Schema proposed
✓ Schema validated
✓ Construction plan approved

=== STEP 3: KG Construction ===
[Procesando archivos...]
✓ Entities extracted
✓ Entity resolution complete
✓ Graph built in Neo4j

🎉 Knowledge Graph Construction Complete!
```

### Opción B: Flujo por Pasos (Recomendado para debugging)

#### **Step 1: User Intent**

```python
import asyncio
from agents import UserIntentAgent
import tools

async def test_step1():
    agent = UserIntentAgent(model="gpt-4o-mini")
    
    # Simular conversación
    # El agente pedirá información sobre tu objetivo
    
    # Verificar resultado
    goal = tools.get_approved_user_goal()
    print(f"✓ Approved goal: {goal}")

asyncio.run(test_step1())
```

#### **Step 2: Schema Proposal**

```python
from agents import SchemaProposalAgent, SchemaCriticAgent, SchemaRefinementLoop
import tools

# Inicializar agentes
proposal = SchemaProposalAgent(model="gpt-4o-mini")
critic = SchemaCriticAgent(model="gpt-4o-mini")
loop = SchemaRefinementLoop(proposal, critic, max_iterations=2)

# Ejecutar refinement
# ... (código del flujo)

# Verificar resultado
plan = tools.get_approved_construction_plan()
print(f"✓ Approved plan: {len(plan.get('nodes', []))} nodes, {len(plan.get('relationships', []))} relationships")
```

#### **Step 3: KG Construction**

```python
import asyncio
from agents import KGConstructionAgent
import tools

async def test_step3():
    agent = KGConstructionAgent(model="gpt-4o")
    
    # Obtener plan aprobado
    plan = tools.get_approved_construction_plan()
    
    # Construir grafo
    await agent.build_complete_graph(
        construction_plan=plan,
        markdown_files=["./data/your_file.md"],
        # ... más parámetros
    )
    
    print("✓ Graph construction complete!")

asyncio.run(test_step3())
```

---

## 🧩 Tests de Integración

### Test 1: Verificar Grafo en Neo4j

Después de ejecutar el flujo completo:

```cypher
// Conectar a Neo4j Browser (http://localhost:7474)

// 1. Contar nodos creados
MATCH (n) RETURN count(n) as total_nodes;

// 2. Ver tipos de nodos
MATCH (n) RETURN DISTINCT labels(n) as node_types, count(*) as count;

// 3. Contar relaciones
MATCH ()-[r]->() RETURN count(r) as total_relationships;

// 4. Ver tipos de relaciones
MATCH ()-[r]->() RETURN DISTINCT type(r) as rel_types, count(*) as count;

// 5. Visualizar muestra del grafo
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 25;

// 6. Verificar nodos Subject
MATCH (n:Subject) RETURN n LIMIT 10;

// 7. Verificar nodos Domain
MATCH (n) WHERE NOT n:Subject RETURN labels(n), count(*) LIMIT 10;

// 8. Verificar conexiones Subject-Domain
MATCH (s:Subject)-[r]->(d) WHERE NOT d:Subject 
RETURN s, r, d LIMIT 10;
```

### Test 2: Query de Ejemplo

```cypher
// Buscar entidades relacionadas
MATCH path = (n:Product)-[*1..2]-(m)
RETURN path LIMIT 10;

// Buscar por propiedad
MATCH (n) 
WHERE n.name CONTAINS 'test'
RETURN n;

// Estadísticas del grafo
CALL apoc.meta.stats();
```

### Test 3: Verificar Embeddings

```cypher
// Ver nodos con embeddings
MATCH (n:Subject) 
WHERE n.embedding IS NOT NULL 
RETURN n.title, size(n.embedding) as embedding_size 
LIMIT 5;

// Verificar vector index
SHOW INDEXES;
```

---

## 🐛 Troubleshooting

### Problema 1: ImportError

**Error:**
```
ModuleNotFoundError: No module named 'genai'
```

**Solución:**
```bash
pip install google-genai-adk==1.5.0
# O reinstalar todas las dependencias:
pip install -r requirements.txt
```

### Problema 2: Neo4j Connection Refused

**Error:**
```
ServiceUnavailable: Failed to establish connection to neo4j://localhost:7687
```

**Solución:**
```bash
# Verificar que Neo4j esté corriendo
docker ps | grep neo4j

# Si no está corriendo, iniciar:
docker start neo4j

# O crear nuevo contenedor:
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5-enterprise
```

### Problema 3: OpenAI API Error

**Error:**
```
openai.error.AuthenticationError: Incorrect API key provided
```

**Solución:**
```bash
# Verificar API key en .env
cat .env | grep OPENAI_API_KEY

# Actualizar .env con tu key real
echo "OPENAI_API_KEY=sk-your-real-key" >> .env

# O editar manualmente:
nano .env
```

### Problema 4: Agent No Responde

**Error:**
```
Agent stuck or not responding
```

**Solución:**
```python
# Verificar modelo disponible
import openai
client = openai.OpenAI()
models = client.models.list()
print([m.id for m in models.data if 'gpt-4' in m.id])

# Usar modelo alternativo si es necesario
agent = UserIntentAgent(model="gpt-3.5-turbo")
```

### Problema 5: CSV Files Not Found

**Error:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/file.csv'
```

**Solución:**
```bash
# Verificar estructura de directorios
ls -la data/

# Crear directorio si no existe
mkdir -p data

# Copiar archivos CSV al directorio
cp /path/to/your/file.csv data/

# Actualizar paths en el código
# O usar paths absolutos
```

---

## ✅ Checklist Final

Antes de considerar el sistema completamente funcional, verifica:

- [ ] **Imports**: `python quick_test.py` pasa ✓
- [ ] **Environment**: `.env` configurado con todas las keys
- [ ] **Neo4j**: Conexión exitosa, query test funciona
- [ ] **OpenAI**: API responde correctamente
- [ ] **Agents**: Todos se inicializan sin errores
- [ ] **Step 1**: UserIntentAgent captura objetivo
- [ ] **Step 2**: SchemaProposal + Critic + Loop funcionan
- [ ] **Step 3**: KGConstructionAgent construye grafo
- [ ] **Neo4j Graph**: Nodos y relaciones creados correctamente
- [ ] **Embeddings**: Vector index creado y funcional
- [ ] **Entity Resolution**: Conexiones Subject-Domain existen

---

## 📊 Métricas de Éxito

Un flujo exitoso debe mostrar:

| Métrica | Esperado | Comando |
|---------|----------|---------|
| Nodos Subject | > 0 | `MATCH (n:Subject) RETURN count(n)` |
| Nodos Domain | > 0 | `MATCH (n) WHERE NOT n:Subject RETURN count(n)` |
| Relaciones | > 0 | `MATCH ()-[r]->() RETURN count(r)` |
| Embeddings | > 0 | `MATCH (n) WHERE n.embedding IS NOT NULL RETURN count(n)` |
| Vector Index | 1 | `SHOW INDEXES` |
| Tiempo ejecución | 10-20 min | - |

---

## 🎯 Próximos Pasos

Una vez que todos los tests pasen:

1. **Ejecutar flujo completo**: `python main.py`
2. **Explorar grafo**: Neo4j Browser → http://localhost:7474
3. **Verificar resultados**: Ejecutar queries de validación
4. **Documentar**: Capturar screenshots del grafo
5. **Optimizar**: Ajustar parámetros según resultados

---

## 📚 Recursos Adicionales

- [README.md](README.md) - Documentación completa
- [CONVERSION_SUMMARY.md](CONVERSION_SUMMARY.md) - Detalles de conversión
- [Neo4j Browser](http://localhost:7474) - Interfaz visual del grafo
- [OpenAI Playground](https://platform.openai.com/playground) - Test de prompts

---

**Fecha de actualización**: 16 de octubre de 2025
**Autor**: Martin Rodrigo Morales
