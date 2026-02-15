## 🐍 AI Multi-Agent Code Reviewer
A high-speed, terminal-based Python code auditor powered by LangGraph, Gemma 3, and Llama 3.3. This system uses a sequential multi-agent architecture to explain, debug, and refactor code snippets instantly.

## 🚀 Features
Dual-Model Intelligence: Uses Llama 3.3 (70B) for precision bug hunting and Gemma 3 for creative refactoring and explanations.

Interactive Terminal: Supports multi-line code pasting and "Enter-to-Run" shortcuts.

Concise Reporting: Minimalist output designed for professional developers—no AI "chatter," just data.

Automated Refactoring: Don't just find bugs; get the corrected code immediately.

## 🛠️ Setup & Installation

pip install langgraph langchain-openai rich

## 🤖 The Agent Team
Agent 1: The Explainer (Gemma 3): Analyzes the code's intent and provides a 1-sentence summary.

Agent 2: The Bug Hunter (Llama 3.3): Scans for syntax errors, logical flaws, and edge cases.

Agent 3: The Fixer (Gemma 3): Combines the findings to output a perfectly refactored, Pythonic version of the code.