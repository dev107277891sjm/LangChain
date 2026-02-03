import os

import openai
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Load .env if present (optional: pip install python-dotenv)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

if not os.getenv("OPENAI_API_KEY"):
    print("Error: Set your OpenAI API key.")
    print("  Option 1: In terminal: $env:OPENAI_API_KEY = 'your-key'  (PowerShell)")
    print("  Option 2: Create a .env file with: OPENAI_API_KEY=your-key")
    exit(1)

llm = ChatOpenAI(model="gpt-4o-mini")

prompt = ChatPromptTemplate.from_template(
    "Explain {topic} in simple terms."
)

chain = prompt | llm
try:
    result = chain.invoke({"topic": "LangChain"})
    print(result.content)
except openai.RateLimitError as e:
    if "insufficient_quota" in str(e).lower() or "quota" in str(e).lower():
        print("Error: Your OpenAI account has no API credit (insufficient quota).")
        print("  Add a payment method or credits at: https://platform.openai.com/account/billing")
    else:
        print("Error: Rate limit exceeded. Wait a moment and try again.")
except openai.APIError as e:
    print(f"OpenAI API error: {e}")
