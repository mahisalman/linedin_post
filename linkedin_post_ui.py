# linkedin_post_ui.py
import streamlit as st
import asyncio
from linkedin_post_generator import linkedin_agent, Runner, LinkedInPost

st.set_page_config(page_title="LinkedIn Post Generator", page_icon="💼", layout="centered")

st.title("💼 LinkedIn Post Generator")
st.write("Generate professional LinkedIn posts with AI.")

# --- User Inputs ---
topic = st.text_input("Enter a topic", placeholder="e.g., AI in Healthcare")
language = st.selectbox("Select Language", ["English", "Bengali", "Spanish"])

if st.button("Generate Post"):
    if topic.strip():
        with st.spinner("Generating LinkedIn post..."):
            async def generate():
                query = f"Generate a LinkedIn post about '{topic}' in {language}."
                result = await Runner.run(linkedin_agent, query)
                return result.final_output

            output: LinkedInPost = asyncio.run(generate())

            st.subheader("📝 Generated LinkedIn Post")
            st.write(output.content)

            # Editable text area
            edited_post = st.text_area("✏️ Edit your post before publishing:", output.content, height=200)

            # (Optional) LinkedIn publish button
            #if st.button("Publish to LinkedIn"):
            #    st.success("✅ Post sent to LinkedIn API (stub — integrate OAuth here).")

    else:
        st.warning("Please enter a topic before generating a post.")
