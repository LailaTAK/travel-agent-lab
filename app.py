import asyncio
import streamlit as st
from agent import run_travel_agent

st.title("Agentic Travel Planner (MCP)")

query = st.text_input("Describe your trip", "Plan a 5-day trip to Barcelona in summer. Show the budget in euros.")
max_budget = st.number_input("Max budget in USD (0 = no limit)", min_value=0, value=0, step=100)

if st.button("Plan My Trip"):
    with st.spinner("The agent is planning your trip..."):
        out = asyncio.run(run_travel_agent(query, max_budget or None))

    st.subheader("Travel Plan")
    st.write(out["plan"])

    st.subheader("Critic verdict")
    st.write(out["verdict"])

    st.subheader(f"Tool calls ({out['attempts']} attempt(s))")
    for c in out["tool_calls"]:
        with st.expander(f"Attempt {c['attempt']}: {c['tool']}"):
            st.json(c["args"])
            st.code(c["result"])