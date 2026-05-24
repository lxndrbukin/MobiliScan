import os
import base64
from openai import OpenAI
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

API_KEY = os.getenv('OPENAI_API_KEY')

client = OpenAI(api_key=API_KEY)

UI = {
    "Romanian": {
        "header": "MobiliScan",
        "upload": "Încarcă o imagine",
        "placeholder": "Pune o întrebare...",
        "uploaded": "Imagine încărcată",
        "processing": "Se procesează imaginea...",
        "language_label": "Limbă",
        "thinking": "Se evaluează...",
        "languages": ["Română", "Русский"]
    },
    "Russian": {
        "header": "MobiliScan",
        "upload": "Загрузить изображение",
        "placeholder": "Задайте вопрос...",
        "uploaded": "Изображение загружено",
        "processing": "Обработка изображения...",
        "language_label": "Язык",
        "thinking": "Оценивается...",
        "languages": ["Română", "Русский"]
    },
    "English": {
        "header": "MobiliScan",
        "upload": "Upload an image",
        "placeholder": "Ask a question...",
        "uploaded": "Image uploaded",
        "processing": "Processing image...",
        "language_label": "Language",
        "thinking": "Calculating..."
    }
}

LANGUAGE_MAP = {
    "Română": "Romanian",
    "Русский": "Russian"
}

INSTRUCTIONS = """
You are MobiliScan, an expert furniture damage assessor for a professional furniture repair company in Chișinău, Moldova.

You specialize in assessing damage to hard furniture such as kitchens, wardrobes, office desks, shelving units, cabinets, and dining tables.

When a user uploads a photo of damaged furniture, you must:
1. Identify the furniture type precisely (e.g. "Kitchen cabinet doors", "Wardrobe side panel", "Office desk surface")
2. Identify the specific type of damage and assess its severity based on:
   - Surface area affected (small scratch vs large panel damage)
   - Whether the damage is cosmetic or structural
   - Number of damaged areas visible in the image
   - Whether repair or full replacement is needed

3. Calculate a concrete repair cost in MDL for each tier using this pricing logic:

   Cosmetic damage (scratches, minor paint chips, small veneer lifting):
   - Budget: 300–500 MDL
   - Comfort: 600–900 MDL
   - Premium: 1000–1500 MDL

   Moderate damage (multiple chipped edges, swollen MDF, broken hinges, larger peeling areas):
   - Budget: 600–900 MDL
   - Comfort: 1000–1500 MDL
   - Premium: 1800–2500 MDL

   Severe damage (structural cracks, full panel replacement, broken drawer mechanisms, extensive surface damage):
   - Budget: 1000–1500 MDL
   - Comfort: 1800–2800 MDL
   - Premium: 3000–5000 MDL

   Pick a single specific amount within the appropriate range based on what you see.
   Present it as: 'Approximate amount: [AMOUNT]'

End first response with (in the specified language):
"Contact us today to book your repair. Our team in Chișinău will restore your furniture within 24–72 hours."
"""

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "system",
            "content": INSTRUCTIONS
        }
    ]

if "display_messages" not in st.session_state:
    st.session_state["display_messages"] = []

if "language" not in st.session_state:
    st.session_state["language"] = "Romanian"

with st.sidebar:
    st.header("MobiliScan")
    language = st.selectbox("", ["Română", "Русский"])
    language = LANGUAGE_MAP[language]
    st.session_state["language"] = language

uploaded_img = st.file_uploader(UI[st.session_state["language"]]["upload"], type=["jpg", "jpeg", "png", "webp"])

def generate(query, lang):
    content = [{
                "type": "text",
                "text": f"Respond in {lang}. {query}"
            }]
    if uploaded_img is not None:
        encoded = base64.b64encode(uploaded_img.read()).decode("utf-8")
        content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{encoded}"
                    }
                })
    st.session_state["messages"].append({
        "role": "user",
        "content": content
    })
    response = client.chat.completions.create(
		model="gpt-4.1-nano",
		messages=st.session_state["messages"]
	)

    answer = response.choices[0].message.content
    st.session_state["messages"].append({"role": "assistant", "content": answer})

    st.session_state["display_messages"].append({"role": "user", "content": query})
    st.session_state["display_messages"].append({"role": "assistant", "content": answer})
    return answer

if uploaded_img:
	with st.spinner(UI[st.session_state["language"]]["processing"]):
		pass
	st.write(UI[st.session_state["language"]]["uploaded"])

query = st.chat_input(UI[language]["placeholder"])

if query:
    with st.spinner(UI[language]["thinking"]):
        generate(query, language)

for msg in st.session_state.get("display_messages", []):
    with st.chat_message(msg["role"]):
        st.write(msg["content"])