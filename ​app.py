import streamlit as st
import google.generativeai as genai
from PIL import Image

# 1. पेज की सेटिंग और प्रीमियम डार्क थीम (Custom CSS)
st.set_page_config(page_title="Super AI Bot", layout="centered")

st.markdown("""
    <style>
    .stApp {
        background-color: #0F172A;
        color: #FFFFFF;
    }
    .premium-banner {
        background: linear-gradient(90deg, #8B5CF6, #06B6D4);
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        font-size: 18px;
        margin-bottom: 25px;
        color: white;
        box-shadow: 0px 4px 15px rgba(139, 92, 246, 0.4);
    }
    .user-bubble {
        background-color: #8B5CF6;
        padding: 12px;
        border-radius: 15px 15px 0px 15px;
        margin: 10px 0px;
        float: right;
        width: 80%;
        color: white;
    }
    .ai-bubble {
        background-color: #1E293B;
        padding: 12px;
        border-radius: 15px 15px 15px 0px;
        margin: 10px 0px;
        float: left;
        width: 80%;
        border: 1px solid #334155;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# 2. प्रीमियम टॉप बैनर
st.markdown('<div class="premium-banner">👑 Pro Plan Active - 500,000 Words Monthly Limit</div>', unsafe_allow_html=True)

# 3. Streamlit Secrets से सुरक्षित तरीके से API Key उठाना
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
except Exception:
    st.error("कृपया Streamlit Secrets में 'GEMINI_API_KEY' सेट करें।")
    st.stop()

# 4. चैट हिस्ट्री (याददाश्त) को संभालना
if "messages" not in st.session_state:
    st.session_state.messages = []

# पुराने मैसेजेस को स्क्रीन पर दिखाना
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="ai-bubble">🤖 {msg["content"]}</div>', unsafe_allow_html=True)

# 5. साइडबार में फोटो/वीडियो अपलोड और वॉयस गाइडेंस
st.sidebar.title("📁 मीडिया अटैचमेंट")
uploaded_file = st.sidebar.file_uploader("फोटो या वीडियो चुनें", type=["png", "jpg", "jpeg", "mp4"])

st.sidebar.markdown("---")
st.sidebar.info("🎤 **Voice Command:** मोबाइल की इन-बिल्ट वॉयस टाइपिंग (कीबोर्ड माइक) का उपयोग करके सीधे नीचे चैट बॉक्स में बोलकर लिखें।")

# 6. चैट इनपुट बॉक्स
user_input = st.chat_input("यहाँ कुछ लिखें या कीबोर्ड का माइक दबाकर बोलें...")

if user_input:
    st.markdown(f'<div class="user-bubble">{user_input}</div>', unsafe_allow_html=True)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        if uploaded_file is not None:
            if uploaded_file.type.startswith("image"):
                image = Image.open(uploaded_file)
                response = model.generate_content([user_input, image])
            else:
                file_bytes = uploaded_file.read()
                response = model.generate_content([user_input, {"data": file_bytes, "mime_type": uploaded_file.type}])
        else:
            response = model.generate_content(user_input)
            
        ai_response = response.text
        
        st.markdown(f'<div class="ai-bubble">🤖 {ai_response}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": ai_response})
        
    except Exception as e:
        st.error(f"एआई जवाब देने में असमर्थ रहा: {e}")
