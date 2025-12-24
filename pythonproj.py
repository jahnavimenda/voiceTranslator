# Importing necessary modules required for the project
from playsound import playsound
import asyncio
import inspect
import speech_recognition as sr
from googletrans import Translator
from gtts import gTTS
import os
# Initializing flag variable
flag = 0
# A tuple containing all the language and
# codes of the language will be detcted
dic = ('Telugu', 'te', 'Tamil', 'ta','Malayalam', 'ml', 'Kannada', 'kn', 'Hindi', 'hi', 'English', 'en', 'French', 'fr', 'German', 'de', 'Spanish', 'es', 'Italian', 'it', 'Russian', 'ru', 'Chinese (Simplified)', 'zh-cn', 'Japanese', 'ja',
         'Korean', 'ko', 'Arabic', 'ar', 'Portuguese', 'pt', 'Bengali', 'bn','thai', 'th','Herbu','hb')

# Build a case-insensitive mapping from language name to code for quick lookup
lang_map = {dic[i].lower(): dic[i+1] for i in range(0, len(dic), 2)}

def takecommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("listening.....")
        r.pause_threshold = 1
        audio = r.listen(source)

    try:
        print("Recognizing.....")
        query = r.recognize_google(audio, language='en-in')
        print(f"The User said {query}\n")
    except Exception:
        print("say that again please.....")
        return "None"
    return query

def destination_language():
    print("Enter the language in which you want to convert : Ex. Hindi , English , etc.")
    print()
    # Keep prompting until we receive a supported language name
    while True:
        to_lang = takecommand()
        while to_lang == "None":
            to_lang = takecommand()

        to_lang = to_lang.lower()

        # If user spoke a language name we know, return it
        if to_lang in lang_map:
            return to_lang

        # If user spoke a language code (e.g. 'hi', 'en'), accept it and return the matching name
        if to_lang in set(lang_map.values()):
            for name, code in lang_map.items():
                if code == to_lang:
                    return name

        # Not recognized — show available choices and prompt again
        print("Language not available. Please say one of the following languages (or say its code):")
        # Show a short list (comma-separated)
        print(', '.join(sorted(lang_map.keys())))

def translate_and_speak(query, to_lang):
    translator = Translator()
    # Use the case-insensitive mapping to find language code
    if to_lang not in lang_map:
        print("Language not available. Please try another.")
        return

    to_lang_code = lang_map[to_lang]

    try:
        # Translator.translate may be synchronous or return a coroutine depending on the
        # installed googletrans implementation. Handle both cases.
        result = translator.translate(query, dest=to_lang_code)
        if inspect.isawaitable(result):
            # Run the coroutine to completion
            text_to_translate = asyncio.run(result)
        else:
            text_to_translate = result

        text = getattr(text_to_translate, 'text', None)
        if text is None:
            raise RuntimeError('Translated result has no text attribute')
    except Exception as e:
        print(f"Translation failed: {e}")
        return

    try:
        speak = gTTS(text=text, lang=to_lang_code, slow=False)
        speak.save("captured_voice.mp3")

        playsound('captured_voice.mp3')
    except Exception as e:
        print(f"Failed to play or save audio: {e}")
    finally:
        if os.path.exists('captured_voice.mp3'):
            try:
                os.remove('captured_voice.mp3')
            except Exception:
                pass

    print(text)

def main():
    query = takecommand()
    while query == "None":
        query = takecommand()

    to_lang = destination_language()
    translate_and_speak(query, to_lang)

if __name__ == "__main__":
    main()
    
