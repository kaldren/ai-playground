import os

import streamlit as st
from langchain_anthropic import ChatAnthropic
from langgraph.store.postgres import PostgresStore
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from agents import Context, build_graph

ROWS = "SELECT prefix, key, value, created_at, updated_at FROM store ORDER BY updated_at DESC"


# Streamlit reruns this file on every click, so the connections and graph are cached.
@st.cache_resource
def connect():
    pool = ConnectionPool(
        os.environ["DATABASE_URL"],
        kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
        check=ConnectionPool.check_connection,  # reconnects if the database restarted
        open=True,
    )
    store = PostgresStore(pool)
    store.setup()  # creates the tables, and does nothing if they already exist
    return pool, build_graph(ChatAnthropic(model="claude-opus-5-6", max_tokens=16000), store)


st.set_page_config(page_title="LangGraph + PostgreSQL store", layout="wide")
pool, graph = connect()

user = st.sidebar.selectbox("User", ["alice", "bob"])
if st.sidebar.button("New chat") or st.session_state.get("user") != user:
    st.session_state.user = user
    st.session_state.messages = []
st.sidebar.caption("A new chat forgets the messages. The memories stay in PostgreSQL.")

chat, database = st.columns(2)

with chat:
    st.subheader(f"Chat as {user}")
    text = st.chat_input("Tell me something about yourself")
    if text:
        st.session_state.messages.append({"role": "user", "content": text})
    for message in st.session_state.messages:
        st.chat_message(message["role"]).write(message["content"])
    if text:
        with st.spinner("The agents are working..."):
            result = graph.invoke(
                {"messages": st.session_state.messages}, context=Context(user_id=user)
            )
        answer = result["messages"][-1].text
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.chat_message("assistant").write(answer)

# This reads the table with plain SQL, to show what is really in the database.
with database:
    st.subheader("Rows in PostgreSQL")
    st.code(ROWS, language="sql", wrap_lines=True)
    with pool.connection() as connection:
        rows = connection.execute(ROWS).fetchall()
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info("The store table is empty.")
