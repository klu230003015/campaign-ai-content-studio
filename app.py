import os

import streamlit as st

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None


st.set_page_config(page_title="Campaign AI Content Studio", page_icon="🎯", layout="wide")


def build_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return None
    base_url = os.getenv("OPENAI_BASE_URL")
    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


def generate_content(client, model, prompt):
    if client is None:
        return (
            "Demo mode campaign pack\n\n"
            "1. Hook: Your glow routine just found its power step.\n"
            "2. Caption: Bright skin, clean ingredients, and a launch offer your audience will notice.\n"
            "3. CTA: Tap to explore the drop.\n"
            "4. Email subject: Meet the serum your skincare shelf was waiting for."
        )

    response = client.chat.completions.create(
        model=model,
        temperature=0.8,
        messages=[
            {"role": "system", "content": "You are a creative strategist at a digital agency."},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


st.title("Campaign AI Content Studio")
st.caption("Generate ad hooks, captions, and campaign copy using reusable prompt structures.")

with st.sidebar:
    model = st.text_input("Model", value=os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    campaign_type = st.selectbox("Campaign Type", ["Product Launch", "Event Promo", "Brand Awareness", "Lead Magnet"])
    tone = st.selectbox("Tone", ["Bold", "Friendly", "Premium", "Playful", "Professional"])
    channels = st.multiselect(
        "Channels",
        ["Instagram", "LinkedIn", "Email", "Google Ads", "Landing Page"],
        default=["Instagram", "Email"],
    )
    st.info("Use demo mode without an API key, or set `OPENAI_API_KEY` for live output.")

brand = st.text_input("Brand / Client", value="Luma Organics")
offer = st.text_input("Product / Offer", value="Vitamin C Serum Launch")
audience = st.text_input("Target Audience", value="Women aged 22-35 who want simple, effective skincare")
goal = st.text_input("Primary Goal", value="Drive clicks and first-week purchases")

prompt_template = f"""
Create a campaign content pack for {brand}.

Campaign type: {campaign_type}
Offer: {offer}
Audience: {audience}
Tone: {tone}
Channels: {", ".join(channels)}
Goal: {goal}

Return:
1. 5 attention-grabbing hooks
2. 2 social captions
3. 1 email subject line and preview text
4. 3 CTA options
5. A short note on why this copy works
""".strip()

editable_prompt = st.text_area("Prompt Template", value=prompt_template, height=260)

if st.button("Generate Campaign Pack", type="primary"):
    client = build_client()
    result = generate_content(client, model, editable_prompt)
    st.session_state["campaign_result"] = result

result = st.session_state.get("campaign_result")
if result:
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Generated Output")
        st.write(result)
    with right:
        st.subheader("Prompt Notes")
        st.write(
            "- Audience-specific context\n"
            "- Tone controls\n"
            "- Channel-aware output structure\n"
            "- Reusable prompt workflow for agencies"
        )
    st.download_button(
        "Download Campaign Pack",
        data=result.encode("utf-8"),
        file_name="campaign_pack.txt",
        mime="text/plain",
    )
