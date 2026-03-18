# 🛒 SmartVoucherAgent - Autonomous AI Deals Hunter

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-00a393.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61dafb.svg)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5+-646CFF.svg)](https://vitejs.dev/)
[![Tailwind](https://img.shields.io/badge/Tailwind_CSS-3.4+-38B2AC.svg)](https://tailwindcss.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> An Enterprise-Grade Multi-Agent AI System to automatically scout, evaluate, and save E-commerce vouchers using LangChain, Google Gemini, and n8n webhooks.

---

## 🚀 Features & Multi-Agent Architecture

This project is built using a modern **Agentic Workflow** representing a highly decoupled, scalable architecture standard in modern AI applications. 

### The Agents
1. **Scout Agent (Web Navigation):** Utilizes browser-automation and scraping mechanisms to navigate Shopee, Lazada, and TikTok Shop Flash Sale pages to bypass captchas and extract raw voucher text.
2. **Evaluator Agent (LLM + Tools):** A LangChain-powered analytical engine using Google's Gemini 1.5 Flash. It parses the chaos of HTML into structured JSON data. **If it detects a "Hot Deal" (>30% discount), it autonomously binds and triggers a Custom Tool to alert an external n8n/webhook.**
3. **Action Agent (Execution):** Safely interacts with a local SQLite database and prepares to execute the physical "Save to Wallet" browser steps.

---

## 🧠 System Architecture (Mermaid)

```mermaid
graph TD
    subgraph "Frontend (React + Vite + Tailwind)"
        A[Dashboard UI] -->|Initiate Scan| B[Agent Process Component]
        B -->|Server-Sent Events| C[Live Agent Logs]
    end

    subgraph "Backend (FastAPI + LangChain)"
        D(Agent Manager) --> E(Scout Agent)
        E -->|Raw Text| F[Evaluator Agent Gemini 1.5]
        F -->|Tool Binding| G{Is Hot Deal?}
        G -->|Yes| H[n8n / Webhook API]
        G -->|No| I[Standard Log]
        F -->|Structured JSON| J(Action Agent)
        J --> K[(SQLite Database)]
    end

    B <-->|REST API| D
```

---

## 🛠️ Tech Stack
- **AI Core:** LangChain, Google Generative AI (Gemini 1.5)
- **Backend:** Python, FastAPI, SQLAlchemy
- **Frontend:** TypeScript, React, Vite, Tailwind CSS, Framer Motion, Lucide React
- **Integration:** n8n Community Nodes (Mocked Webhook)

## 📋 Roadmap & Branches
We maintain a professional Git Flow setup. Below are the experimental and upcoming features currently residing in their own feature branches:

- [x] **`main`** - Core Engine (Scraping, Evaluation, DB, UI)
- [ ] **`feat/telegram-discord-alerts`** - Auto-pushing hot deals directly to Telegram/Discord via n8n community integrations.
- [ ] **`feat/human-in-the-loop`** (HITL) - High-value vouchers require a Telegram button click (approve/deny) before the Action Agent actually uses an account login to save it.
- [ ] **`feat/cron-scheduler`** - Adding a recurring background agent (Celery or APScheduler) to hunt autonomously based on Flash Sale timeframes (e.g., 00:00, 12:00).
- [ ] **`feat/auto-checkout`** - Binding `browser-use` directly to perform an end-to-end checkout with the voucher.

## ⚙️ Installation & Usage

1. **Clone the repository:**
```bash
git clone https://github.com/kietoichoiDXD/SmartVoucherAgent.git
cd SmartVoucherAgent
```

2. **Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
# Add your Gemini key to a .env file: GEMINI_API_KEY=your_key
uvicorn main:app --reload
```

3. **Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```

## 📜 License
Distributed under the MIT License. See `LICENSE` for more information.
