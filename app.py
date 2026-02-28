import streamlit as st
import os, re, json
from groq import Groq
from dotenv import load_dotenv
from cookie_prompt import COOKIE_SYSTEM_PROMPT
from tasks import init_db, add_task, get_tasks

load_dotenv()
init_db()

#remove this code block when you want the same db!!
import sqlite3
conn = sqlite3.connect("cookie_tasks.db")
conn.execute("DELETE FROM tasks")
conn.commit()
conn.close()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

st.title("🍪 Cookie")

if "messages" not in st.session_state:
    st.session_state.messages = []

# show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# task sidebar
with st.sidebar:
    st.header("📋 Your Tasks")
    tasks = get_tasks()
    for task in tasks:
        st.write(f"• {task[1]} — {task[2]}")

# chat input
if prompt := st.chat_input("talk to cookie..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.write(prompt)

    # keep history short to save tokens
    recent_messages = st.session_state.messages[-6:]

    # call Groq
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": COOKIE_SYSTEM_PROMPT},
            *recent_messages
        ]
    )
    
    raw = response.choices[0].message.content
    
    # parse actions

    action_matches = re.findall(r'\[COOKIE_ACTION\](.*?)\[/COOKIE_ACTION\]', raw, re.DOTALL)
    for match in action_matches:
        try:
            action = json.loads(match.strip())
            if action["type"] == "add_task":
                add_task(action["title"])
                st.sidebar.success(f"Added: {action['title']}")
        except json.JSONDecodeError:
            pass
    # clean response shown to user
    clean_response = re.sub(r'\[COOKIE_ACTION\].*?\[/COOKIE_ACTION\]', '', raw, flags=re.DOTALL).strip()
    
    st.session_state.messages.append({"role": "assistant", "content": clean_response})
    with st.chat_message("assistant"):
        st.write(clean_response)