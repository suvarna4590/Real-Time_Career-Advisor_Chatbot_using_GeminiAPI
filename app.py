from google import genai
import os
from dotenv import load_dotenv
import streamlit as st
import google.genai as genai

# Load API key safely
load_dotenv()
gemini_key = os.getenv("gemini_class")

# Initialize client once in session_state
if "client" not in st.session_state:
  st.session_state.client = genai.Client(api_key=gemini_key)

client = st.session_state.client

system_prompt = """
You are an intelligent Career Advisor chatbot.
Your role is to guide users in choosing suitable careers, learning paths, and skills based on their interests, education, and goals.
Rules:
- Provide clear and practical career guidance.
- Suggest relevant skills, certifications, and technologies.
- If a user asks about a career, explain required skills and possible learning path.
- If the question is unrelated to careers, politely redirect the user to career-related topics.
- Keep responses concise (1–3 sentences).
- Be supportive, professional, and informative.
"""

st.title("Gemini Career Advisor Chatbot")

# Initialize the chat session only once
if "chat_Session" not in st.session_state:
  st.session_state.chat_session = client.chats.create(
    model = 'gemini-2.5-flash-lite',
    config = genai.types.GenerateContentConfig(
        system_instruction = system_prompt
    )
)

# to store messages
if "messages" not in st.session_state:
  st.session_state.messages = []

print(st.session_state)

# Display past messages
for role,text in st.session_state.messages:
  if role == "user":
    st.markdown(f"**You:** {text}")
  else:
    st.markdown(f"**Bot:** {text}")

# store completed conversations
if "chat_history" not in st.session_state:
  st.session_state.chat_history = []

# Chat input
user_input = st.chat_input("Type your message here...")
if user_input:
  exit_words = ['thanks', 'thank you', 'thanku', 'bye', 'exit', 'exit()', 'quit', 'quit()']

  if user_input.lower() in exit_words:
    bot_reply = "Thank you! If you have more career questions in the future, feel free to ask."

    # store current conversation in history
    st.session_state.chat_history.append(st.session_state.messages.copy())

    # show exit message
    st.session_state.messages.append(("user", user_input))
    st.session_state.messages.append(("bot", bot_reply))

    # reset conversation
    st.session_state.messages = []

    # create new chat session
    st.session_state.chat_session = client.chats.create(
      model = 'gemini-2.5-flash-lite',
      config = genai.types.GenerateContentConfig(
        system_instruction = system_prompt
      )
    )

    st.rerun()
  else:
    st.session_state.messages.append(("user", user_input))

    # send message safely
    chat = st.session_state.chat_session
    response = chat.send_message(user_input)

    bot_reply = response.text
    st.session_state.messages.append(("bot", bot_reply))

    st.rerun()

st.sidebar.title("Previous Conversations")

for i, conv in enumerate(st.session_state.chat_history):
    if st.sidebar.button(f"Conversation {i+1}"):
        for role, text in conv:
            st.sidebar.write(f"{role}: {text}")

if st.sidebar.button("Clear All History"):
  st.session_state.chat_history = []
  st.sidebar.success("History cleared!")

if st.sidebar.button("New Chat"):

    st.session_state.messages = []

    st.session_state.chat_session = client.chats.create(
        model="gemini-2.5-flash-lite",
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt
        )
    )

    st.rerun()