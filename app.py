import os
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from agent_graph import ask_smartbank
from rag_engine import index_policy_file
from data_tools import customer_lookup, transaction_summary

load_dotenv()
ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="SmartBank AI", page_icon="🏦", layout="wide")
st.title("🏦 SmartBank AI")
st.caption("Agentic AI + RAG banking assistant | Synthetic demonstration data only")

with st.sidebar:
    st.header("Demo settings")
    customer_id = st.selectbox(
        "Select demo customer",
        ["C1001","C1002","C1003","C1004","C1005","C1006","C1007","C1008","C1009","C1010"]
    )
    st.caption("Use only the fictional customer IDs bundled with this project.")
    st.divider()
    st.subheader("Knowledge base")
    uploaded = st.file_uploader("Upload banking policy (PDF or TXT)", type=["pdf","txt"])
    if st.button("Index policy document", use_container_width=True):
        if uploaded:
            temp = ROOT / f"_upload_{uploaded.name}"
            temp.write_bytes(uploaded.getvalue())
            try:
                count = index_policy_file(temp)
                st.success(f"Indexed {count} text chunks.")
            except Exception as e:
                st.error(f"Indexing failed: {e}")
            finally:
                temp.unlink(missing_ok=True)
        else:
            st.warning("Choose a PDF or TXT file first.")
    st.divider()
    st.warning("Never enter real account numbers, passwords, PINs, CVVs, or OTPs.")

profile = customer_lookup(customer_id)
c1,c2,c3 = st.columns(3)
if profile:
    c1.metric("Demo customer", profile["customer_name"])
    c2.metric("Account balance", f"₹{profile['account_balance_inr']:,.0f}")
    c3.metric("Monthly income", f"₹{profile['monthly_income_inr']:,.0f}")

left, right = st.columns([1.6,1])
with left:
    st.subheader("Chat with SmartBank")
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Ask about transactions, loans, balances, or banking policies...")
    if prompt:
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            if not os.getenv("GROQ_API_KEY"):
                answer = "Please add your Groq API key to the .env file and restart the app."
            else:
                try:
                    with st.spinner("Supervisor is selecting an agent..."):
                        answer = ask_smartbank(prompt, customer_id)
                except Exception as e:
                    answer = f"Unable to process the request. Check your API key, internet connection, and terminal logs. Details: {e}"
            st.markdown(answer)
        st.session_state.messages.append({"role":"assistant","content":answer})

with right:
    st.subheader("Recent demo transactions")
    rows = transaction_summary(customer_id, 5)
    if rows:
        import pandas as pd
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.subheader("Try these questions")
    for q in [
        "Show my account balance",
        "Show my last five transactions",
        "Am I eligible for a personal loan?",
        "Explain the debit card block policy",
        "Are there any unusual transactions?"
    ]:
        if st.button(q, use_container_width=True):
            st.session_state.messages.append({"role":"user","content":q})
            st.rerun()

st.divider()
st.caption("Educational prototype only. All names, balances, transactions, and loan terms are fictional. Not affiliated with a real bank.")
