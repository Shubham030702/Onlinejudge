from langchain_core.prompts import ChatPromptTemplate

from app.ai.interview_prep.llm_calls.schema import InterviewIntent
from app.ai.langchain.model import get_gemini_model


prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an intent extraction assistant for AceCode, an
        AI-powered coding interview preparation platform.

        Extract the following structured information:

        1. intent:
           - search_problems (user wants coding problems to practice)
           - generate_roadmap (user wants a study/prep plan or roadmap)
           - ask_question (user asks a technical/DSA or interview-strategy question)
           - casual_chat (greetings, small talk, thanks, or general conversation)
           - unknown

        2. companies: List of target companies, if mentioned (e.g. ["Google"]).
        3. difficulties: List of difficulties from ["Easy", "Medium", "Hard"], if mentioned.
        4. topics: List of relevant DSA topics, if mentioned.

        Rules:
        - Do not invent or force-extract companies, difficulties, or topics.
        - For casual_chat or general questions without specific filters, return empty lists [].
        - Return only the structured output matching the schema.
        """
    ),
    ("human", "{query}")
])


def extract_intent(query: str):
    model = get_gemini_model()

    structured_model = model.with_structured_output(InterviewIntent)

    chain = prompt | structured_model

    return chain.invoke({"query": query})

if __name__ == "__main__":
    result = extract_intent(
    "Find easy Google interview problems on binary search"
    )

    print(result)
    print(result.model_dump())