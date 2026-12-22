
import streamlit as st
from translator import TravelTranslator

st.set_page_config(
    page_title="Viajero | Travel Translator",
    page_icon="✈️",
    layout="centered"
)

translator = TravelTranslator()

st.markdown("""
<style>
.stApp {
    background-color: #F7F4EC;
}

.block-container {
    max-width: 850px;
    padding-top: 3rem;
}

.hero {
    background: #142B45;
    padding: 38px 25px;
    border-radius: 14px;
    text-align: center;
    color: #F8F3E8;
    margin-bottom: 28px;
}

.hero h1 {
    color: #E6C47A;
    font-size: 38px;
    margin-bottom: 8px;
}

.hero p {
    color: #E8E2D5;
    font-size: 16px;
}

.section-title {
    color: #142B45;
    font-size: 21px;
    font-weight: 600;
    margin-bottom: 12px;
}

.stTextArea textarea {
    background-color: white;
    border: 1px solid #D8CBAE;
    border-radius: 10px;
    color: #24364B;
    font-size: 16px;
}

.stButton button {
    background-color: #142B45;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px;
    font-weight: 600;
    width: 100%;
}

.stButton button:hover {
    background-color: #294766;
    color: #E6C47A;
}

.result-box {
    background: white;
    border-left: 5px solid #C49A45;
    padding: 24px;
    border-radius: 10px;
    margin-top: 20px;
    color: #142B45;
    font-size: 22px;
}

.footer {
    text-align: center;
    color: #817D72;
    font-size: 13px;
    margin-top: 45px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>✈️ VIAJERO</h1>
    <p>Your Personal Travel & Tourism Translator</p>
    <p>English → Spanish</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="section-title">🌍 Enter Your Sentence</div>',
    unsafe_allow_html=True
)

sentence = st.text_area(
    "English",
    placeholder="Example: Where is the nearest airport?",
    height=130,
    label_visibility="collapsed"
)

if st.button("✦ Translate to Spanish"):

    if sentence.strip():
        try:
            result = translator.translate(sentence)

            if result:
                st.markdown("""
                <div class="section-title">
                    🇪🇸 Spanish Translation
                </div>
                """, unsafe_allow_html=True)

                st.markdown(
                    f'<div class="result-box">{result}</div>',
                    unsafe_allow_html=True
                )
            else:
                st.warning(
                    "This sentence is not currently supported. "
                    "Please try another travel-related sentence."
                )

        except Exception as e:
            st.error(f"Translation error: {e}")

    else:
        st.warning("Please enter a sentence first.")

st.markdown("""
<div class="footer">
    VIAJERO | English to Spanish Travel Translation
    <br><br>
    Making travel communication easier.
</div>
""", unsafe_allow_html=True)
