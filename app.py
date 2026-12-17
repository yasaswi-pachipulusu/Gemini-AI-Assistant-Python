
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors
from datetime import datetime

# ==========================================
# STEP 1: PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"
HISTORY_FILE = BASE_DIR / "chat_history.txt"

MODEL = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """
You are a friendly and professional AI tutor.

Follow these rules:
1. Explain technical concepts in simple English.
2. Give practical examples wherever possible.
3. Use headings and bullet points.
4. Keep answers beginner-friendly.
5. Be polite, helpful, and professional.
6. For programming questions, provide code examples.
7. Explain difficult topics step by step.
8. Ask clarifying questions when necessary.
"""


# ==========================================
# STEP 2: LOAD API KEY
# ==========================================

load_dotenv(ENV_FILE)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key not found! "
        "Please check your .env file."
    )


# ==========================================
# STEP 3: INITIALIZE GEMINI CLIENT
# ==========================================

client = genai.Client(api_key=api_key)


# ==========================================
# STEP 4: CREATE CHAT SESSION
# ==========================================

def create_chat():

    return client.chats.create(
        model=MODEL,
        config=genai.types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION
        )
    )


chat = create_chat()


# ==========================================
# STEP 5: SAVE CHAT HISTORY
# ==========================================


def save_chat(user_message, gemini_response):

    try:
        timestamp = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        with open(
            HISTORY_FILE,
            "a",
            encoding="utf-8"
        ) as file:

            file.write("=" * 60 + "\n")
            file.write(f"Date & Time: {timestamp}\n")
            file.write(f"User: {user_message}\n")
            file.write(f"Gemini: {gemini_response}\n")
            file.write("=" * 60 + "\n\n")

        print("\nConversation saved successfully!")

    except OSError as e:
        print("\nCould not save conversation:", e)


# ==========================================
# STEP 6: VIEW CHAT HISTORY
# ==========================================

def view_history():

    try:
        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            history = file.read()

        if history.strip():

            print("\n========== CHAT HISTORY ==========")
            print(history)
            print("==================================")

        else:
            print("\nNo chat history found.")

    except FileNotFoundError:
        print("\nNo chat history file exists yet.")

    except OSError as e:
        print("\nCould not read chat history:", e)


# ==========================================
# STEP 7: CLEAR CHAT HISTORY
# ==========================================

def clear_history():

    confirmation = input(
        "\nAre you sure you want to clear saved chat history? (yes/no): "
    )

    if confirmation.strip().lower() == "yes":

        try:
            with open(
                HISTORY_FILE,
                "w",
                encoding="utf-8"
            ) as file:
                file.write("")

            print("\nSaved chat history cleared successfully.")

        except OSError as e:
            print("\nCould not clear chat history:", e)

    else:
        print("\nClear operation cancelled.")


# ==========================================
# STEP 8: DISPLAY HELP
# ==========================================

def show_help():

    print("""
========== AVAILABLE COMMANDS ==========

1. reset   - Start a new conversation
2. history - View saved conversations
3. clear   - Clear saved chat history
4. help    - Display available commands
5. exit    - Close the application

=========================================
""")


# ==========================================
# STEP 9: APPLICATION WELCOME MESSAGE
# ==========================================

print("\n" + "=" * 40)
print("          GEMINI AI ASSISTANT")
print("=" * 40)

print("\nWelcome! Ask me anything.")
print("Type 'help' to see available commands.")


# ==========================================
# STEP 10: MAIN CHAT LOOP
# ==========================================

while True:

    try:
        question = input(
            "\nAsk me anything: "
        ).strip()

    except (EOFError, KeyboardInterrupt):
        print("\n\nThank you for using Gemini AI!")
        break


    # --------------------------------------
    # EXIT COMMAND
    # --------------------------------------

    if question.lower() == "exit":

        print("\nThank you for using Gemini AI!")
        break


    # --------------------------------------
    # RESET COMMAND
    # --------------------------------------

    if question.lower() == "reset":

        try:
            chat = create_chat()
            print("\nConversation session has been reset!")

        except errors.APIError as e:
            print("\nCould not reset conversation:", e)

        continue


    # --------------------------------------
    # HISTORY COMMAND
    # --------------------------------------

    if question.lower() == "history":

        view_history()
        continue


    # --------------------------------------
    # CLEAR COMMAND
    # --------------------------------------

    if question.lower() == "clear":

        clear_history()
        continue


    # --------------------------------------
    # HELP COMMAND
    # --------------------------------------

    if question.lower() == "help":

        show_help()
        continue


    # --------------------------------------
    # INPUT VALIDATION
    # --------------------------------------

    if not question:

        print("\nPlease enter a question.")
        continue


    if len(question) > 2000:

        print(
            "\nQuestion is too long! "
            "Maximum 2000 characters."
        )
        continue


    # --------------------------------------
    # SEND QUESTION TO GEMINI
    # --------------------------------------

    try:

        print("\nSending question to Gemini...")

        response = chat.send_message(question)

        answer = response.text

        if not answer:
            print("\nGemini returned an empty response.")
            continue

        print("\n========== GEMINI RESPONSE ==========")
        print(answer)
        print("=====================================")

        # Save successful conversation
        save_chat(question, answer)


    # --------------------------------------
    # API ERROR HANDLING
    # --------------------------------------

    except errors.APIError as e:

        print("\nGemini API Error:", e)


    # --------------------------------------
    # GENERAL ERROR HANDLING
    # --------------------------------------

    except Exception as e:

        print("\nUnexpected Error:", e)
