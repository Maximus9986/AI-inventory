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

2. **Create a virtual environment and activate**
    python -m venv venv
    # On Windows (PowerShell):
    .\venv\Scripts\Activate.ps1
    # On Windows (CMD):
    venv\Scripts\activate.bat

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   
4. **Set up your environment variables**
    create Create a .env file in the root directory and add your Google API key
    GOOGLE_API_KEY=your_api_key_here

5. **Initialise your database**
    python db_setup.py

6. **Run Streamlit web app**
    streamlit run app.py


## 🛡️ Validation & Security Strategy

    Handling untrusted warehouse feeds requires a defense-in-depth approach. This agent does not blindly trust inputs or rely solely on the LLM to detect malicious activity. 

    **1. Pre-LLM Deterministic Firewall**
    Before any data reaches the LLM, a Python-based firewall scans incoming text. It uses deterministic rules to block:
    *   **Prompt Injections:** Rejects phrases attempting to override system instructions (e.g., "ignore previous").
    *   **Executable Commands:** Rejects regex patterns resembling shell scripts or SQL syntax (e.g., `rm -rf`, `DROP TABLE`).
    *   **CSV Formula Injection:** Rejects strings starting with `=`, `+`, `-`, or `@` to prevent execution if data is later exported to spreadsheet software.

    **2. Parameterized SQL Queries (Injection Defense)**
    Database operations such as get_stock and update_stock use parameterized SQL queries. This separates SQL commands from user-provided values, helping prevent user input from being interpreted as SQL code.

    **3. Business Logic Guardrails (State Tampering Defense)**
    The agent compares requested changes against the live database state. If an untrusted feed attempts to push inventory below zero (e.g., removing 50 items when only 10 exist), the tool intercepts the negative integer, blocks the transaction, and escalates the failure.

    **4. Automated Snapshots & Audit Logging**
    *   **Snapshots:** Before processing untrusted inputs, the system creates a point-in-time copy of the SQLite database (`inventory_backup.db`) to allow for immediate rollback if state corruption occurs.
    *   **Audit Logs:** Every decision the agent makes (Accept, Reject, Quarantine, Escalate) is permanently recorded in an `audit_logs` table, along with its explicit reasoning, ensuring full system traceability.

---

## 🔮 Next Steps (What I would do with more time)

While the current architecture successfully isolates and neutralizes malicious inputs locally, scaling this to a production enterprise environment would require the following upgrades:

1. **Transport Layer Authentication:** I would implement HMAC signature verification and API Key requirements to ensure feeds are only accepted from verified warehouse endpoints before they even hit the parsing layer.
2. **Message Queuing:** Use a message queue to handle a large number of inventory updates safely and prevent multiple requests from conflicting with each other.
3. **Database Migration & True Failover:** I would migrate from a local SQLite file to a distributed relational database like AWS or PostgreSQL. This would allow for Multi-AZ failover, read-replicas, and better concurrency.
4. **Automated Alerting:** I would wire the "Escalate" and "Reject" logs to a webhook so human operators are immediately notified when an anomalous or malicious payload is blocked.