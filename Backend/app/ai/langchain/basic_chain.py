import os
from dotenv import load_dotenv

load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.ai.prompts.evaluator import EVALUATOR_SYSTEM_PROMPT

# 1. Create a prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    ("human", "{question}")
])
# 2. Initialize Gemini

gemini = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL"),
    google_api_key=os.getenv("GEMINI_API_KEY"))

# 3. Connect prompt and model using LCEL

output = prompt | gemini 


# 4. Invoke the chain with:
# question = "Explain binary search"


if __name__ == "__main__":
    result = output.invoke({
    "question": "Explain binary search in two sentences."
    })

    print(result.content)