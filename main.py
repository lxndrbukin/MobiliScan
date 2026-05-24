import os
from openai import OpenAI
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

API_KEY = os.getenv('OPENAI_API_KEY')

client = OpenAI(api_key=API_KEY)

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "system",
            "content": ""
        }
    ]

