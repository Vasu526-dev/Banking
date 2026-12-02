# SmartBank AI — Agentic AI + RAG Banking Assistant

A VS Code portfolio project using Streamlit, LangGraph, Groq, ChromaDB, Hugging Face embeddings, and synthetic banking CSV data.

## Features
- Supervisor workflow built with LangGraph
- Customer profile and balance lookup agent
- Transaction history agent
- Simplified loan guideline agent
- Rule-based unusual-transaction flagging agent
- RAG retrieval over banking policy documents
- Upload PDF/TXT policies and index them into ChromaDB
- Streamlit chat UI and demo dashboard

## 1. Requirements
- Python 3.12
- VS Code
- Git
- A Groq API key (create one in the Groq developer console)

## 2. Open in VS Code
Extract the ZIP, then open the `SmartBank_AI` folder in VS Code.

## 3. Create the virtual environment (PowerShell)
```powershell
if (-not (Test-Path .venv\Scripts\python.exe)) { py -3.12 -m venv .venv }
.\.venv\Scripts\python.exe --version
```

## 4. Install packages
```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
If pip prints `ERROR: Operation cancelled by user`, the install was interrupted (for example, with Ctrl+C); it does not identify a package failure. Run the requirements command again and let it finish. Pip can reuse the downloaded packages. Confirm the environment with:
```powershell
.\.venv\Scripts\python.exe -m pip check
```
The first RAG indexing run downloads the embedding model and may take a few minutes.

## 5. Configure Groq
```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```
Open `.env` and replace the placeholder with your own key. Keep `.env` local; it is ignored by Git:
```env
GROQ_API_KEY=your_actual_key
GROQ_MODEL=llama-3.3-70b-versatile
```
Never commit `.env` or put the real API key in `.env.example`.

## 6. Run the application
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open the local URL shown in the terminal, normally http://localhost:8501.

## 7. Test
Choose a demo customer such as `C1001` in the sidebar and ask:
- Show my account balance
- Show my last five transactions
- Am I eligible for a personal loan?
- Explain the debit card block policy
- Are there any unusual transactions?

The bundled `knowledge_base/smartbank_policy.txt` is indexed automatically on first query only if you upload it through the sidebar. Upload it once to populate the RAG collection.

## 8. Push the project to GitHub
Run these commands from the `SmartBank_AI` project folder. First confirm Git is scoped to this project:
```powershell
git rev-parse --show-toplevel
```
The output should be the `SmartBank_AI` folder. If it names a parent folder, do not run `git add .` there; initialize/use a repository scoped to this project first. Then:
```powershell
git init
git status --short
git check-ignore .env
git add .
git status --short
git commit -m "Initial SmartBank AI project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/smartbank-ai.git
git push -u origin main
```
Confirm `.env` is not shown as a staged file before committing. Create the empty GitHub repository first; do not add a README or license there if this project already has its own.

## 9. Deploy on Render
1. Push `render.yaml` to the GitHub repository.
2. In Render, choose **New + > Blueprint** and connect the repository.
3. Review the `smartbank-ai` service. The Blueprint selects Render's free plan and reads the Python version from `.python-version`.
4. Enter your real `GROQ_API_KEY` when prompted by Render. The key is intentionally not stored in `render.yaml`; `GROQ_MODEL` defaults to `llama-3.3-70b-versatile`.
5. Apply the Blueprint, check the build and runtime logs, then open the service URL and test the app.

Note: The free plan has 512 MB of memory, which may be insufficient when PyTorch and Sentence Transformers load the embedding model; upgrade the service plan if it runs out of memory. Render's local filesystem may be ephemeral. ChromaDB contents created at runtime may be lost on redeploy/restart unless you configure persistent storage. For a demo, upload/index your policy after deployment or use persistent storage.

## Project structure
```text
SmartBank_AI/
├── app.py
├── agent_graph.py
├── data_tools.py
├── rag_engine.py
├── requirements.txt
├── render.yaml
├── .env.example
├── .gitignore
├── README.md
├── data/
│   ├── customers.csv
│   ├── transactions.csv
│   └── loan_products.csv
└── knowledge_base/
    └── smartbank_policy.txt
```

## Important safety note
This project uses entirely synthetic records. It is not connected to a real bank, does not execute payments or block cards, and does not make real lending or fraud decisions. Never upload real customer data or credentials.
