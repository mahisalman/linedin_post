import os
import asyncio
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal
from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://models.github.ai/inference")
API_KEY = os.getenv("API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-4.1")

if not API_KEY:
    raise ValueError("Please set your GitHub PAT in API_KEY")

# -----------------------------
# LLM Client
# -----------------------------
llm = ChatOpenAI(
    model=MODEL_NAME,
    api_key=API_KEY,
    base_url=BASE_URL,
    temperature=0.7,
)

# -----------------------------
# Pydantic Model for structured output
# -----------------------------
class LinkedInPost(BaseModel):
    topic: str = Field(description="Main topic of the LinkedIn post")
    language: Literal["English", "Bengali", "Spanish"] = Field(description="Language of the LinkedIn post")
    content: str = Field(description="Generated LinkedIn-style post content (2–4 paragraphs)")

# -----------------------------
# Prompt Template (escaped JSON)
# -----------------------------
prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are a professional LinkedIn post writer.
Always return output as valid JSON matching this schema:
{{
  "topic": "string",
  "language": "string",
  "content": "string"
}}
Do not include any extra text outside JSON.
The "content" field must contain 3–4 well-structured paragraphs.
Each paragraph should focus on a separate aspect of the topic and be separated by a blank line.
Use rich, professional language suitable for LinkedIn.
"""),
    ("human", "Generate a LinkedIn post about '{topic}' in {language}, with 3–4 paragraphs.")
])

# -----------------------------
# Output Parser
# -----------------------------
parser = PydanticOutputParser(pydantic_object=LinkedInPost)

# -----------------------------
# Chain: Prompt -> LLM -> Parser
# -----------------------------
linkedin_chain = prompt | llm | parser

# -----------------------------
# Main Function
# -----------------------------
async def main():
    queries = [
        {"topic": "AI in Healthcare", "language": "English"},
        {"topic": "Remote Work Productivity", "language": "Bengali"},
    ]

    for q in queries:
        print("\n" + "="*80)
        print(f"QUERY: {q}")

        # Run the chain
        output = await linkedin_chain.ainvoke(q)

        # Display structured output
        print("\n📝 LINKEDIN POST OUTPUT 📝")
        print(f"Topic: {output.topic}")
        print(f"Language: {output.language}")
        print("\nContent:\n")
        print(output.content)

# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    asyncio.run(main())
