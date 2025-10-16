// ============================================
// File Content Database
// ============================================
const fileContents = {
    'structure': `# Project Structure

L10/
├── agents/                          # AI Agents Implementation
│   ├── __init__.py                 # Package initialization
│   ├── user_intent_agent.py        # Step 1: User Intent Capture
│   ├── schema_proposal_agent.py    # Step 2: Schema Proposal
│   ├── schema_critic_agent.py      # Step 2: Schema Validation
│   ├── schema_refinement_loop.py   # Step 2: Refinement Orchestration
│   └── kg_construction_agent.py    # Step 3: KG Construction
│
├── web/                            # Web Interface
│   ├── index.html                  # Main page
│   ├── style.css                   # Styling
│   └── script.js                   # Interactivity
│
├── images/                         # Documentation images
│
├── main.py                         # Main workflow orchestrator
├── tools.py                        # Agent tool functions
├── helper.py                       # Helper utilities
├── neo4j_for_adk.py               # Neo4j integration
│
├── .env.example                    # Environment template
├── .gitignore                      # Git ignore rules
├── .gitattributes                  # Git attributes
│
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── CONVERSION_SUMMARY.md          # Conversion details
├── STEP1_COMPLETE.md              # Progress tracking
└── CONTRIBUTING.md                # Contribution guide`,

    'agents/__init__': `"""
Agents Package - Multi-Agent System for Knowledge Graph Construction

This package contains 5 specialized AI agents:
1. UserIntentAgent - Captures and validates user goals
2. SchemaProposalAgent - Analyzes data and proposes schemas
3. SchemaCriticAgent - Validates proposed schemas
4. SchemaRefinementLoop - Orchestrates proposal-critic loop
5. KGConstructionAgent - Builds complete knowledge graphs
"""

from .user_intent_agent import UserIntentAgent
from .schema_proposal_agent import SchemaProposalAgent
from .schema_critic_agent import SchemaCriticAgent
from .schema_refinement_loop import SchemaRefinementLoop, CheckStatusAndEscalate
from .kg_construction_agent import KGConstructionAgent

__all__ = [
    'UserIntentAgent',
    'SchemaProposalAgent', 
    'SchemaCriticAgent',
    'SchemaRefinementLoop',
    'CheckStatusAndEscalate',
    'KGConstructionAgent'
]

__version__ = '1.0.0'`,

    'agents/user_intent': `"""
UserIntentAgent - Step 1: User Intent Capture

This agent interactively captures and validates the user's goals
for knowledge graph construction.

Features:
- Interactive goal definition
- Graph type identification (subject vs domain)
- Conversational validation
- Records approved user intent

Author: Martin Rodrigo Morales
Date: October 2025
"""

from genai.adk.agents import BaseAgent
import tools

class UserIntentAgent(BaseAgent):
    """Agent for capturing and validating user intent."""

    ROLE_AND_GOAL = """
    You are a helpful assistant specialized in understanding user goals
    for knowledge graph construction. Your role is to:
    1. Ask clarifying questions to understand the user's objective
    2. Identify whether they want to build a subject or domain graph
    3. Validate and record their intent
    """

    CONVERSATIONAL_HINTS = """
    - Be friendly and conversational
    - Ask one question at a time
    - Provide examples when needed
    - Confirm understanding before proceeding
    """

    OUTPUT_DEFINITION = """
    Output the approved user goal using:
    - set_perceived_user_goal() to propose understanding
    - approve_perceived_user_goal() to confirm
    - get_approved_user_goal() to retrieve final goal
    """

    # ... implementation continues ...`,

    'agents/schema_proposal': `"""
SchemaProposalAgent - Step 2: Schema Proposal

This agent analyzes CSV files and proposes a graph schema
with nodes and relationships.

Features:
- CSV file analysis
- Node construction proposals
- Relationship identification
- Unique identifier validation
- Construction plan generation

Author: Martin Rodrigo Morales
Date: October 2025
"""

from genai.adk.agents import BaseAgent
import tools

class SchemaProposalAgent(BaseAgent):
    """Agent for proposing graph schemas from CSV data."""

    # Schema analysis and proposal logic
    # Includes file search, node/relationship proposal
    # and unique identifier validation

    # ... implementation continues ...`,

    'agents/schema_critic': `"""
SchemaCriticAgent - Step 2: Schema Validation

This agent critiques proposed schemas using a read-only
toolset to validate correctness.

Features:
- Schema validation
- Unique identifier verification
- Relationship correctness checks
- Constructive feedback generation

Author: Martin Rodrigo Morales
Date: October 2025
"""

from genai.adk.agents import BaseAgent
import tools

class SchemaCriticAgent(BaseAgent):
    """Critic agent for validating proposed schemas."""

    # Read-only validation logic
    # Outputs to 'feedback' key
    # No modification capabilities

    # ... implementation continues ...`,

    'agents/schema_refinement': `"""
SchemaRefinementLoop - Step 2: Refinement Orchestration

Orchestrates the proposal-critic refinement loop with
automatic escalation after max iterations.

Features:
- Proposal-critic loop (max 2 iterations)
- Automatic escalation
- Status checking
- Final schema approval

Author: Martin Rodrigo Morales
Date: October 2025
"""

from genai.adk.agents import BaseAgent, Route
from .schema_proposal_agent import SchemaProposalAgent
from .schema_critic_agent import SchemaCriticAgent

class CheckStatusAndEscalate(BaseAgent):
    """Checks refinement status and escalates if needed."""
    pass

class SchemaRefinementLoop:
    """Orchestrates the schema refinement process."""
    
    # ... implementation continues ...`,

    'agents/kg_construction': `"""
KGConstructionAgent - Step 3: Knowledge Graph Construction

This agent builds the complete knowledge graph using:
- Neo4j GraphRAG for entity extraction
- CSV and Markdown data processing
- Entity resolution with Jaro-Winkler distance
- Vector embeddings for semantic search

Features:
- SimpleKGPipeline integration
- RegexTextSplitter for markdown chunking
- Entity extraction from unstructured data
- Subject ↔ Domain graph connection
- Fuzzy string matching for correlation

Author: Martin Rodrigo Morales
Date: October 2025
"""

from neo4j_graphrag.llm import OpenAILLM
from neo4j_graphrag.embeddings import OpenAIEmbeddings
from neo4j_graphrag.experimental.pipeline.kg_builder import SimpleKGPipeline
from neo4j_graphrag.indexes import create_vector_index
from rapidfuzz import fuzz
import asyncio

class RegexTextSplitter:
    """Custom text splitter using regex patterns."""
    pass

class MarkdownDataLoader:
    """Data loader for markdown files."""
    pass

class KGConstructionAgent:
    """Main agent for knowledge graph construction."""
    
    def __init__(self, model="gpt-4o"):
        self.model = model
        self.llm = None
        self.embedder = None
        
    async def build_complete_graph(self, ...):
        """Complete workflow for KG construction."""
        # 1. Create entity schema
        # 2. Initialize GraphRAG pipeline
        # 3. Process markdown files
        # 4. Extract entities
        # 5. Perform entity resolution
        # 6. Connect subject ↔ domain graphs
        pass
    
    # ... implementation continues ...`,

    'main': `"""
Main Workflow - Complete KG Construction Pipeline

Orchestrates the 3-step workflow:
1. User Intent Capture
2. Schema Proposal & Refinement
3. Knowledge Graph Construction

Usage:
    python main.py

Requirements:
    - Neo4j database running
    - .env file with API keys
    - CSV and markdown files in data/

Author: Martin Rodrigo Morales
Date: October 2025
"""

import asyncio
from agents import (
    UserIntentAgent,
    SchemaProposalAgent,
    SchemaCriticAgent,
    SchemaRefinementLoop,
    KGConstructionAgent
)
from helper import load_product_nodes
import tools

async def main():
    """Execute complete KG construction workflow."""
    
    # Step 1: Capture User Intent
    print("\\n=== STEP 1: User Intent ===")
    user_intent_agent = UserIntentAgent(model="gpt-4o-mini")
    # ... intent capture logic
    
    # Step 2: Schema Proposal & Refinement
    print("\\n=== STEP 2: Schema Proposal ===")
    refinement_loop = SchemaRefinementLoop(...)
    # ... refinement logic
    
    # Step 3: KG Construction
    print("\\n=== STEP 3: KG Construction ===")
    kg_agent = KGConstructionAgent(model="gpt-4o")
    await kg_agent.build_complete_graph(...)
    
    print("\\n✅ Knowledge Graph Construction Complete!")

if __name__ == "__main__":
    asyncio.run(main())`,

    'tools': `"""
Tools Module - Agent Tool Functions

Provides all tool functions used by agents:
- User intent management
- Schema proposal/modification
- Construction plan management
- File search and analysis

Total Functions: 15+
Lines of Code: ~650

Author: Martin Rodrigo Morales
Date: October 2025
"""

# Global state
PERCEIVED_USER_GOAL = None
APPROVED_USER_GOAL = None
PROPOSED_CONSTRUCTION_PLAN = {}
APPROVED_CONSTRUCTION_PLAN = {}

def set_perceived_user_goal(goal: str) -> str:
    """Set the perceived user goal."""
    global PERCEIVED_USER_GOAL
    PERCEIVED_USER_GOAL = goal
    return f"Perceived goal set: {goal}"

def approve_perceived_user_goal() -> str:
    """Approve the perceived user goal."""
    global APPROVED_USER_GOAL, PERCEIVED_USER_GOAL
    APPROVED_USER_GOAL = PERCEIVED_USER_GOAL
    return f"Goal approved: {APPROVED_USER_GOAL}"

# ... 13+ more tool functions ...`,

    'helper': `"""
Helper Module - Utility Functions

Provides helper functions for:
- CSV file loading
- Data processing
- Neo4j operations
- Logging and debugging

Author: Martin Rodrigo Morales
Date: October 2025
"""

import pandas as pd
from pathlib import Path

def load_product_nodes():
    """Load product data from CSV."""
    # Implementation
    pass

def validate_csv_schema(file_path):
    """Validate CSV file schema."""
    # Implementation
    pass

# ... more helper functions ...`,

    'neo4j': `"""
Neo4j for ADK - Neo4j Integration

Provides Neo4j database operations for agents:
- Connection management
- Query execution
- Transaction handling
- APOC utilities

Author: Martin Rodrigo Morales
Date: October 2025
"""

from neo4j import GraphDatabase
import os

class Neo4jConnection:
    """Neo4j database connection manager."""
    
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI")
        self.user = os.getenv("NEO4J_USER")
        self.password = os.getenv("NEO4J_PASSWORD")
        self.driver = None
        
    def connect(self):
        """Establish connection."""
        self.driver = GraphDatabase.driver(
            self.uri, 
            auth=(self.user, self.password)
        )
        
    # ... more methods ...`,

    'requirements': `# Knowledge Graph Construction System
# Python 3.11+ Required

# Google Agent Development Kit
google-genai-adk==1.5.0

# Neo4j Database
neo4j==5.14.0
neo4j-graphrag==1.8.0

# OpenAI Integration
openai==1.12.0
litellm==1.30.0

# Data Processing
pandas==2.1.3
numpy==1.26.2

# String Matching
rapidfuzz==3.5.2

# Utilities
python-dotenv==1.0.0
pydantic==2.5.0`,

    'readme': `# Knowledge Graph Construction System

A production-ready multi-agent system for automated knowledge graph construction
using Google ADK, Neo4j, and OpenAI.

## Features

- 🤖 Multi-agent orchestration with Google ADK
- 🔄 Iterative schema refinement with critic pattern
- 🧠 GraphRAG integration for entity extraction
- 🔗 Entity resolution with Jaro-Winkler distance
- 📊 Dual data sources (CSV + Markdown)
- ⚡ Production-ready async implementation

## Quick Start

1. Clone repository
2. Install dependencies: pip install -r requirements.txt
3. Configure .env with API keys
4. Start Neo4j database
5. Run: python main.py

## Architecture

The system uses 5 specialized agents in a 3-step workflow:

Step 1: UserIntentAgent - Captures user goals
Step 2: SchemaProposalAgent + SchemaCriticAgent - Proposes and validates schemas
Step 3: KGConstructionAgent - Builds complete knowledge graph

## Documentation

- README.md - This file
- CONVERSION_SUMMARY.md - Detailed conversion process
- STEP1_COMPLETE.md - Implementation progress
- CONTRIBUTING.md - Contribution guidelines`
};

// ============================================
// File Explorer Functions
// ============================================
function loadFileContent(fileKey) {
    const content = fileContents[fileKey];
    const codeContent = document.getElementById('code-content');
    const currentFile = document.getElementById('current-file');
    
    if (content) {
        codeContent.innerHTML = `<code>${escapeHtml(content)}</code>`;
        currentFile.textContent = `📄 ${getFileName(fileKey)}`;
        
        // Update active state
        document.querySelectorAll('.tree-item').forEach(item => {
            item.classList.remove('active');
        });
        event.target.closest('.tree-item, .tree-folder').classList.add('active');
    }
}

function getFileName(fileKey) {
    const fileNames = {
        'structure': 'Project Structure',
        'agents/__init__': 'agents/__init__.py',
        'agents/user_intent': 'agents/user_intent_agent.py',
        'agents/schema_proposal': 'agents/schema_proposal_agent.py',
        'agents/schema_critic': 'agents/schema_critic_agent.py',
        'agents/schema_refinement': 'agents/schema_refinement_loop.py',
        'agents/kg_construction': 'agents/kg_construction_agent.py',
        'main': 'main.py',
        'tools': 'tools.py',
        'helper': 'helper.py',
        'neo4j': 'neo4j_for_adk.py',
        'requirements': 'requirements.txt',
        'readme': 'README.md'
    };
    return fileNames[fileKey] || fileKey;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function copyCode() {
    const codeContent = document.getElementById('code-content');
    const text = codeContent.textContent;
    
    navigator.clipboard.writeText(text).then(() => {
        const btn = document.querySelector('.btn-copy');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-check"></i> Copied!';
        btn.style.background = 'var(--success)';
        
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.style.background = '';
        }, 2000);
    });
}

function scrollToExplorer() {
    document.getElementById('explorer').scrollIntoView({ 
        behavior: 'smooth' 
    });
}

// ============================================
// Event Listeners
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    // Add click handlers to file tree items
    document.querySelectorAll('.tree-item, .tree-folder').forEach(item => {
        item.addEventListener('click', (e) => {
            const fileKey = item.getAttribute('data-file');
            if (fileKey && fileContents[fileKey]) {
                loadFileContent(fileKey);
            }
        });
    });

    // Smooth scroll for navigation links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Add scroll animation to header
    let lastScroll = 0;
    window.addEventListener('scroll', () => {
        const header = document.querySelector('.header');
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > lastScroll && currentScroll > 100) {
            header.style.transform = 'translateY(-100%)';
        } else {
            header.style.transform = 'translateY(0)';
        }
        lastScroll = currentScroll;
    });
});

// ============================================
// Console Easter Egg
// ============================================
console.log('%c🚀 KG Construction System', 'color: #4F46E5; font-size: 24px; font-weight: bold;');
console.log('%cBuilt with Google ADK + Neo4j + OpenAI', 'color: #06B6D4; font-size: 14px;');
console.log('%c5 AI Agents | ~1,750 Lines | 100% Production Ready', 'color: #10B981; font-size: 12px;');
console.log('\\nInterested in the code? Check it out on GitHub! →');
