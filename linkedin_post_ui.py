# linkedin_post_ui.py
import streamlit as st
import asyncio
from linkedin_post_generator import linkedin_chain, LinkedInPost

st.set_page_config(page_title="LinkedIn Post Generator", page_icon="💼", layout="centered")

st.title("💼 LinkedIn Post Generator")
st.write("Generate professional LinkedIn posts with AI.")

# -----------------------------
# User Inputs
# -----------------------------
topic = st.text_input("Enter a topic", placeholder="e.g., AI in Healthcare")
language = st.selectbox("Select Language", ["English", "Bengali", "Spanish"])

# -----------------------------
# Generate Button
# -----------------------------
if st.button("Generate Post"):
    if not topic.strip():
        st.warning("Please enter a topic before generating a post.")
    else:
        async def generate_post(topic: str, language: str) -> LinkedInPost:
            # Pass variables as a dictionary, not string
            query = {"topic": topic, "language": language}
            result = await linkedin_chain.ainvoke(query)
            return result

        with st.spinner("Generating LinkedIn post..."):
            output: LinkedInPost = asyncio.run(generate_post(topic, language))

            st.subheader("📝 Generated LinkedIn Post")
            st.write(output.content)

            # Editable text area
            edited_post = st.text_area(
                "✏️ Edit your post before publishing:",
                value=output.content,
                height=210
            )


