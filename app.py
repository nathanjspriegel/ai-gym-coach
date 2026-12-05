import streamlit as st
import pandas as pd
from agent import get_agent
from langchain_core.messages import HumanMessage
from sqlalchemy import select
from db import engine, WorkoutSet

st.title("AI Gym Coach")

df = pd.read_sql(select(WorkoutSet), engine, parse_dates=["date"])

if df.empty:
    st.info("No workouts logged yet. Log a set in the chat below")
else:
    st.write("Choose exercise from the dropdown to view progress")

    exercise_names = df["exercise"].unique()
    exercise = st.selectbox("Pick an exercise", exercise_names)
    days = st.select_slider("Time range (days)", [7, 30, 90, 365, "All-Time"])

    if days == "All-Time":
        exercise_rows = df[df["exercise"] == exercise]
    else:
        date_cutoff = pd.Timestamp.today().normalize() - pd.Timedelta(days=days)
        exercise_rows = df[(df["exercise"] == exercise) & (df["date"] >= date_cutoff)]

    if exercise_rows.empty:
        st.info("No sets logged in this time range")
    else:
        daily_best = exercise_rows.groupby("date")["weight"].max()
        st.line_chart(daily_best)

if "agent" not in st.session_state:
    st.session_state.agent = get_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    if message.type == "human":
        role = "user"
    elif message.type == "ai" and message.content:
        role = "assistant"
    else:
        continue
    with st.chat_message(role):
        st.write(message.content)

user_input = st.chat_input("Log a set, ask about progress, or chat")
if user_input:
    st.session_state.messages.append(HumanMessage(content=user_input))

    with st.spinner(text="Processing..."):
        result = st.session_state.agent.invoke({"messages": st.session_state.messages})

    st.session_state.messages = result["messages"]

    st.rerun()

