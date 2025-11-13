import os
import streamlit as st
from groq import Groq
from datetime import datetime
import time
import qrcode
from io import BytesIO
from dotenv import load_dotenv

# ---------------- CONFIG ----------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PROJECTS_FOLDER = "Project_Files"
MODEL_NAME = "llama-3.1-8b-instant"
CHATBOT_URL = st.secrets.get('PUBLIC_URL',"https://chatbot-zcnaccubqwyd62b7vqebut.streamlit.app/")  # replace with deployed URL if needed
client = Groq(api_key=GROQ_API_KEY)

# ---------------- SESSION STATE ----------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "question" not in st.session_state:
    st.session_state.question = ""
if "selected_project" not in st.session_state:
    st.session_state.selected_project = None
if "project_summary" not in st.session_state:
    st.session_state.project_summary = ""
if "bot_typing" not in st.session_state:
    st.session_state.bot_typing = False

# ---------------- HELPERS ----------------
def get_project_list():
    if not os.path.exists(PROJECTS_FOLDER):
        os.makedirs(PROJECTS_FOLDER)
    return [f for f in os.listdir(PROJECTS_FOLDER) if f.endswith(".pdf")]

def load_summary(pdf_path):
    summary_path = pdf_path.replace(".pdf", "_summary.txt")
    if os.path.exists(summary_path):
        with open(summary_path, "r", encoding="utf-8") as f:
            return f.read()
    return "⚠️ Summary not found. Please precompute summaries."

def add_message(speaker, msg):
    timestamp = datetime.now().strftime("%H:%M")
    st.session_state.chat_history.append((speaker, msg, timestamp))

def ask_project_bot(question, context):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a helpful AI assistant for student projects."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion:\n{question}"}
        ]
    )
    return response.choices[0].message.content.strip()

def generate_qr(url):
    qr = qrcode.QRCode(version=1, box_size=6, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf

# ---------------- STREAMLIT PAGE ----------------
st.set_page_config(page_title="Project Assistant", layout="wide", page_icon="👩🏻‍🎓")

# ---------------- TITLE ----------------
st.markdown("<h2 style='text-align:center; color:black;'>Let's know more ...!</h2>", unsafe_allow_html=True)

# ---------------- PROJECT SELECTION ----------------
# st.sidebar.markdown("<h4 style='color:blue;'>📂 Select Project</h4>", unsafe_allow_html=True)
st.sidebar.markdown("""
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">

<h4 style='
    color: black; 
    font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif; 
    font-size: 18px;
    display: flex;
    align-items: center;
'>
    <i class="fas fa-folder-open" style="margin-right:8px;"></i>
    Select Project
</h4>
""", unsafe_allow_html=True)

st.sidebar.markdown("<div style='background-color:black; padding:1px; border-radius:6px;'>", unsafe_allow_html=True)
projects = get_project_list()
if projects:
    st.session_state.selected_project = st.sidebar.selectbox("", projects)
    if st.session_state.selected_project:
        pdf_path = os.path.join(PROJECTS_FOLDER, st.session_state.selected_project)
        st.session_state.project_summary = load_summary(pdf_path)
st.sidebar.markdown("</div>", unsafe_allow_html=True)

# ---------------- STYLING ----------------
bg_color = "#0d6efd"
chat_bg = "#ffffff"
user_bubble = "#DCF8C6"
bot_bubble = "#ECECEC"
text_color = "#000"

st.markdown(f"""
<style>
body {{ background-color: {bg_color}; color: {text_color}; }}
.chat-container {{
    max-width: 720px;
    margin: auto;
    height: 75vh;
    border-radius: 12px;
    background-color: {chat_bg};
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}}
.chat-header {{
    position: sticky;
    top: 0;
    background-color: #0d6efd;
    color: white;
    padding: 12px;
    font-weight: bold;
    font-size: 18px;
    border-radius: 12px 12px 0 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    z-index: 10;
}}
#messages {{
    flex: 1;
    padding: 16px;
    overflow-y: auto;
}}
.message-row {{
    margin-bottom: 10px;
    display: flex;
}}
.message-user {{ justify-content: flex-end; }}
.message-bot {{ justify-content: flex-start; }}
.bubble {{
    padding: 12px 18px;
    border-radius: 20px;
    max-width: 70%;
    word-wrap: break-word;
    font-size: 14px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    color: {text_color};
}}
.user-bubble {{ background-color: {user_bubble}; }}
.bot-bubble {{ background-color: {bot_bubble}; }}
.typing {{
    display: inline-block;
}}
.dot {{ 
    height: 8px; width: 8px; 
    margin: 0 2px;
    background-color: #888; 
    border-radius: 50%; 
    display: inline-block;
    animation: blink 1.4s infinite both;
}}
.dot:nth-child(2) {{ animation-delay: 0.2s; }}
.dot:nth-child(3) {{ animation-delay: 0.4s; }}
@keyframes blink {{
    0%, 80%, 100% {{ opacity: 0; }}
    40% {{ opacity: 1; }}
}}
.input-bar {{
    display: flex;
    border-radius: 25px;
    padding: 8px;
    background-color: #ffffff;
    position: fixed;
    bottom: 50px;
    left: 50%;
    transform: translateX(-50%);
    max-width: 720px;
    width: 90%;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    z-index: 10;
}}
.input-bar input {{
    flex: 1;
    padding: 10px 14px;
    border-radius: 25px;
    border: 1px solid #ccc;
    outline: none;
    font-size: 14px;
}}
.input-bar button {{
    margin-left: 8px;
    background-color: #0d6efd;
    border-radius: 50%;
    width: 44px;
    height: 44px;
    border: none;
    color: white;
    cursor: pointer;
    font-size: 20px;
    transition: background 0.2s;
}}
.input-bar button:hover {{ background-color: #0b5ed7; }}
#messages::-webkit-scrollbar {{ width: 8px; }}
#messages::-webkit-scrollbar-thumb {{ background: rgba(0,0,0,0.3); border-radius: 4px; }}
.footer-container {{
    position: fixed;
    bottom: 0;
    width: 100%;
    text-align: center;
    z-index: 9999;
    background-color: transparent;
}}
.footer-line {{
    border-top: 1px solid #ccc;
    width: 90%;
    margin: auto;
    margin-bottom: 4px;
}}
.footer-text {{
    color: #555;
    font-size: 12px;
    margin-bottom: 6px;
}}
</style>
""", unsafe_allow_html=True)

chat_placeholder = st.empty()

# ---------------- RENDER CHAT ----------------
def render_chat():
    html = "<div class='chat-container'>"
    html += "<div class='chat-header'>Master</div>"
    html += "<div id='messages'>"
    for speaker, msg, timestamp in st.session_state.chat_history:
        if speaker == "You":
            html += f"<div class='message-row message-user'><div class='bubble user-bubble'>{msg}<br><small>{timestamp}</small></div></div>"
        else:
            html += f"<div class='message-row message-bot'><div class='bubble bot-bubble'>{msg}<br><small>{timestamp}</small></div></div>"
    if st.session_state.bot_typing:
        html += "<div class='message-row message-bot'><div class='bubble bot-bubble typing'><span class='dot'></span><span class='dot'></span><span class='dot'></span></div></div>"
    html += "</div></div>"
    chat_placeholder.markdown(html, unsafe_allow_html=True)
    st.markdown("""
    <script>
    var container = window.parent.document.querySelector('#messages');
    if(container){ container.scrollTop = container.scrollHeight; }
    </script>
    """, unsafe_allow_html=True)

# ---------------- SEND FUNCTION ----------------
def send_message():
    if st.session_state.question.strip() and st.session_state.selected_project:
        add_message("You", st.session_state.question)
        st.session_state.bot_typing = True
        render_chat()
        st.session_state.question = ""
        time.sleep(0.5)
        answer = ask_project_bot(st.session_state.chat_history[-1][1], st.session_state.project_summary)
        st.session_state.bot_typing = False
        add_message("Bot", answer)
        render_chat()

# ---------------- INPUT BAR ----------------
input_col, button_col = st.columns([8,1])
with input_col:
    st.text_input("Type message...", key="question", placeholder="Ask a question...", on_change=send_message)
with button_col:
    if st.button("➤", key="send"):
        send_message()

render_chat()

# ---------------- QR CODE ----------------
# st.sidebar.markdown("<h4 style='color:blue;'>📱 Scan to open chatbot</h4>", unsafe_allow_html=True)
st.sidebar.markdown("""
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">

<h4 style='
    color: black; 
    font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif; 
    font-size: 18px;
    display: flex;
    align-items: center;
'>
    <i class="fas fa-qrcode" style="margin-right:8px;"></i>
    Scan to Open ChatBot
</h4>
""", unsafe_allow_html=True)
st.sidebar.markdown("<div style='background-color:black; padding:1px; border-radius:6px;'>", unsafe_allow_html=True)
qr_img_buf = generate_qr(CHATBOT_URL)
st.sidebar.image(qr_img_buf, width=200)

# ---------------- FOOTER ----------------
st.markdown("""
<style>
/* Ensure main content has bottom padding so chat doesn't overlap footer */
.chat-container {
    margin-bottom: 80px; /* space for footer */
}

/* Footer container spanning full screen width */
footer, .footer-container {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100vw; /* full viewport width */
    text-align: center;
    z-index: 9999;
    background-color: #ffffff; /* white background */
    padding-bottom: 5px;
    box-shadow: 0 -1px 5px rgba(0,0,0,0.1);
}

/* Horizontal line */
.footer-line {
    border-top: 1px solid #ccc;
    width: 100%;
    margin: 0;
}

/* Footer text */
.footer-text {
    color: #555;
    font-size: 12px;
    margin: 4px 0 0 0;
}
</style>

<div class="footer-container">
    <div class="footer-line"></div>
    <div class="footer-text">© 2025 Project Assistant. All rights reserved.</div>
</div>
""", unsafe_allow_html=True)


