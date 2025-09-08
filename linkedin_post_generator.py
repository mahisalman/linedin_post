import os
import asyncio
from typing import Literal
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, set_tracing_disabled

# Load environment variables
load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME")

if not BASE_URL or not API_KEY or not MODEL_NAME:
    raise ValueError("Please set BASE_URL, API_KEY, and MODEL_NAME.")

client = AsyncOpenAI(base_url=BASE_URL, api_key=API_KEY)
set_tracing_disabled(disabled=True)

# --- Structured Output Models ---
class LinkedInPost(BaseModel):
    topic: str = Field(description="Main topic of the LinkedIn post")
    language: Literal["English", "Bengali", "Spanish"] = Field(description="Language of the LinkedIn post")
    content: str = Field(description="Generated LinkedIn-style post content (2–4 paragraphs)")

class AnalyticsAdvice(BaseModel):
    best_time: str
    recommended_hashtags: list[str]
    engagement_tips: str

class SchedulePlan(BaseModel):
    frequency: str
    suggested_days: list[str]
    notes: str

# --- Function Tool for structured inputs ---
@function_tool
def generate_linkedin_post(topic: str, language: Literal["English", "Bengali", "Spanish"]) -> str:
    """Generate a professional LinkedIn post based on a topic and language."""
    return f"Generate a LinkedIn post about '{topic}' in {language}."

# --- Specialist Agents ---
analytics_agent = Agent(
    name="LinkedIn Analytics Specialist",
    handoff_description="Helps users with engagement strategies, hashtags, and best posting times.",
    instructions="""
    You are a LinkedIn analytics expert.
    - Recommend the best time to post based on general trends.
    - Suggest 5-8 relevant hashtags.
    - Provide 2-3 engagement tips to maximize visibility.
    Keep responses short, actionable, and professional.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    output_type=AnalyticsAdvice
)

scheduling_agent = Agent(
    name="LinkedIn Scheduling Specialist",
    handoff_description="Helps users schedule posts and build a posting calendar.",
    instructions="""
    You are a scheduling assistant for LinkedIn content.
    - Recommend posting frequency (e.g., 3 times a week).
    - Suggest specific days of the week.
    - Add practical notes (like using scheduling tools or consistency tips).
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    output_type=SchedulePlan
)

# --- Main LinkedIn Post Generator Agent ---
linkedin_agent = Agent(
    name="LinkedIn Post Generator",
    instructions="""
    You are a professional LinkedIn post writer.
    
    Task:
    - Generate LinkedIn posts based on a given topic and language.
    - Ensure posts are professional, structured, and engaging.
    - Write in the requested language.
    - Format content into 2–4 paragraphs.
    
    If the user asks about:
    - Analytics (hashtags, engagement, posting times) → hand off to Analytics Specialist.
    - Scheduling (when/how often to post) → hand off to Scheduling Specialist.
    """,
    model=OpenAIChatCompletionsModel(model=MODEL_NAME, openai_client=client),
    tools=[generate_linkedin_post],
    handoffs=[analytics_agent, scheduling_agent],
    output_type=LinkedInPost
)

# --- Main Function ---
async def main():
    queries = [
        {"topic": "AI in Healthcare", "language": "English"},  # Normal post
        {"topic": "Remote Work Productivity", "language": "Bengali"},  # Another post
        "What are the best hashtags for a post on Data Science?",  # Analytics handoff
        "Help me schedule my LinkedIn posts for next month."  # Scheduling handoff
    ]

    for q in queries:
        print("\n" + "="*50)
        print(f"QUERY: {q}")

        if isinstance(q, dict):
            # Convert structured input into a user-friendly query
            user_prompt = f"Generate a LinkedIn post about '{q['topic']}' in {q['language']}."
        else:
            user_prompt = q

        result = await Runner.run(linkedin_agent, user_prompt)
        output = result.final_output

        # --- Handle Outputs Dynamically ---
        if isinstance(output, LinkedInPost):
            print("\n📝 LINKEDIN POST OUTPUT 📝")
            print(f"Topic: {output.topic}")
            print(f"Language: {output.language}")
            print("\nContent:\n")
            print(output.content)

        elif isinstance(output, AnalyticsAdvice):
            print("\n📊 LINKEDIN ANALYTICS 📊")
            print(f"Best time to post: {output.best_time}")
            print(f"Hashtags: {', '.join(output.recommended_hashtags)}")
            print(f"Engagement Tips: {output.engagement_tips}")

        elif isinstance(output, SchedulePlan):
            print("\n📅 LINKEDIN SCHEDULE 📅")
            print(f"Frequency: {output.frequency}")
            print(f"Suggested Days: {', '.join(output.suggested_days)}")
            print(f"Notes: {output.notes}")

        else:
            print(output)


if __name__ == "__main__":
    asyncio.run(main())
