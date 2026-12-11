from textwrap import dedent
from dotenv import load_dotenv
from agno.models.groq import Groq

load_dotenv()

GROQ_MODEL_ID = "openai/gpt-oss-120b"

def get_model():
    return Groq(id=GROQ_MODEL_ID)

def agent_instructions(text: str) -> str:
    return dedent(text).strip()
