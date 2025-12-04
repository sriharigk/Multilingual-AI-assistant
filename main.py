import speech_recognition as sr
import logging
import os
import datetime
import webbrowser
from gtts import gTTS
import google.generativeai as genai
from dotenv import load_dotenv
import streamlit as st

load_dotenv()


#Setting up logging for error handling and debugging

log_dir = "logs"
log_file_name = "application.log"

os.makedirs(log_dir, exist_ok=True)

log_path = os.path.join(log_dir, log_file_name)

logging.basicConfig(
    filename = log_path,
    format="[%(asctime)s] %(levelname)s - %(message)s",
    level=logging.INFO
)

#Below function uses gTTS for text to speech conversion
def speak(text):
    """This function will speak the text passed to it using gTTS"""
    gTTS_obj = gTTS(text=text, lang='en', slow=False)
    gTTS_obj.save("response.mp3")

def gemini_model(user_input):
    """This function interacts with Google Gemini model to get responses"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable not set")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-pro-latest")
    response = model.generate_content(user_input)
    results = response.text
    return results

def take_command():
    """It takes microphone input from the user and returns string output"""
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1 # seconds of non-speaking audio before a phrase is considered complete
        audio = recognizer.listen(source)
        
    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language='en-in')
        print(f"User said: {query}\n")
        # return query
   
    except Exception as e:
        logging.info(e)
        print("Say that again please...")
        return "None"
    return query

#this function will wish the user based on the time of the day
def wish_me():
    """Wishes the user based on the time of the day"""
    from datetime import datetime
    hour = int(datetime.now().hour)
   
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")

    speak("I am your voice assistant. How can I help you today?")

wish_me()

# # List available models to debug
# api_key = os.getenv("GOOGLE_API_KEY")
# if api_key:
#     genai.configure(api_key=api_key)
#     print("Available models:")
#     for model in genai.list_models():
#         print(f"  - {model.name}")
# else:
#     print("GOOGLE_API_KEY not set in .env file")

# text = take_command()
# re = gemini_model(text)
# print(re)

def main():
    st.title("Hari's Multilingual AI Assistant")
    st.write("Speak to the assistant and get responses powered by Google Gemini model.")

    if st.button("Ask me anything"):
        with st.spinner("Listening..."):
            query = take_command()
        
        if query == "None":
            st.write("Could not understand your command. Please try again.")
        else:
            st.write(f"You said: {query}")
            response = gemini_model(query)
            st.write(f"Assistant: {response}")
            speak(response)

        #Display audio response
        audio_file = open("response.mp3", "rb")
        audio_bytes = audio_file.read()
        st.audio(audio_bytes, format='audio/mp3')

        #Setting the text area with user query
        st.text_area(label="Your Query", value=query, height=350)

main()




