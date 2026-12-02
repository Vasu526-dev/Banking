import os
from typing import TypedDict, Any
from dotenv import load_dotenv
from groq import Groq
from langgraph.graph import StateGraph, END
from data_tools import customer_lookup, transaction_summary, loan_eligibility, suspicious_transaction_flags
from rag_engine import retrieve_policy_context

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

class BankState(TypedDict, total=False):
    question: str
    customer_id: str
    route: str
    tool_result: Any
    policy_context: str
    answer: str

def route_node(state: BankState):
    q = state["question"].lower()
    if any(w in q for w in ["fraud", "suspicious", "unknown transaction", "unusual"]):
        route = "fraud"
    elif any(w in q for w in ["transaction", "spend", "payment", "debit", "credit history"]):
        route = "transactions"
    elif any(w in q for w in ["loan", "eligible", "eligibility", "emi"]):
        route = "loan"
    elif any(w in q for w in ["balance", "account", "customer", "profile", "income"]):
        route = "customer"
    else:
        route = "policy"
    return {"route": route}

def tool_node(state: BankState):
    route = state["route"]
    cid = state.get("customer_id", "").strip()
    if route in {"customer", "transactions", "loan", "fraud"} and not cid:
        return {"tool_result": {"message": "Please enter a demo Customer ID (for example C1001) in the sidebar first."}}
    if route == "customer":
        result = customer_lookup(cid)
    elif route == "transactions":
        result = transaction_summary(cid, 5)
    elif route == "loan":
        q = state["question"].lower()
        loan_type = "Home Loan" if "home" in q else "Auto Loan" if "auto" in q or "car" in q else "Education Loan" if "education" in q else "Personal Loan"
        result = loan_eligibility(cid, loan_type)
    elif route == "fraud":
        result = suspicious_transaction_flags(cid)
    else:
        result = {"message": "No banking-data tool was selected."}
    context = retrieve_policy_context(state["question"]) if route == "policy" else ""
    return {"tool_result": result, "policy_context": context}

def answer_node(state: BankState):
    system = (
        "You are SmartBank AI, a careful assistant for a fictional banking demo. "
        "Use only the supplied tool result and retrieved policy context. "
        "Never invent balances, transactions, rates, or eligibility. If data is missing, say so. "
        "Explain that loan eligibility is illustrative, not a real credit decision. "
        "Never ask for or expose passwords, PINs, CVVs, OTPs, or full card details. "
        "For card blocking or suspected fraud, direct the user to verified official bank channels; "
        "you cannot perform real banking actions. State when policy context is unavailable."
    )
    user = (
        f"Question: {state['question']}\n"
        f"Selected agent: {state.get('route')}\n"
        f"Banking tool result: {state.get('tool_result')}\n"
        f"Retrieved policy context: {state.get('policy_context', '')}\n"
        "Answer clearly and mention any important limitations."
    )
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}]
    )
    return {"answer": response.choices[0].message.content}

def build_graph():
    graph = StateGraph(BankState)
    graph.add_node("route", route_node)
    graph.add_node("execute_agent", tool_node)
    graph.add_node("answer", answer_node)
    graph.set_entry_point("route")
    graph.add_edge("route", "execute_agent")
    graph.add_edge("execute_agent", "answer")
    graph.add_edge("answer", END)
    return graph.compile()

bank_graph = build_graph()

def ask_smartbank(question: str, customer_id: str = ""):
    return bank_graph.invoke({"question": question, "customer_id": customer_id}).get("answer", "I could not generate an answer.")
