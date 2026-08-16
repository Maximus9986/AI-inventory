# AI-inventory# 📦 AI-Powered Warehouse Inventory Agent

A tool-calling AI assistant built with Python, LangChain, and Streamlit that interacts with a local SQLite database to manage warehouse inventory.

## 🚀 Features
* **Natural Language Queries:** Ask the agent for current stock levels and prices.
* **Database Updates:** Add or remove stock using conversational commands.
* **Intelligent Guardrails:** The system prevents negative inventory states (e.g., trying to remove 50 items when only 10 exist).
* **Automated Audits:** Instantly checks for items that have fallen below their reorder thresholds.

## 🛠️ Architecture & Tech Stack
* **LLM:** Google Gemini 3.7 Flash via `langchain-google-genai`
* **Framework:** LangChain (Tool-calling Agent setup)
* **Database:** SQLite3 (Local, no external server required)
* **Frontend:** Streamlit

## 💻 How to Run Locally

1. **Clone the repository and navigate to the folder:**
    git clone https://github.com/Maximus9986/AI-inventory.git
    cd AI-inventory

2. **To install dependencies**
    run pip freeze > requirements.txt