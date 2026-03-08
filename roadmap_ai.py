import re
from llm import get_llm

def generate_roadmap(language):
    llm = get_llm()

    prompt = f"""
Create a learning roadmap for {language} programming.

Return ONLY the **most important topics** a beginner-to-intermediate learner should focus on.
Avoid minor details or subtopics. 
Provide a numbered list of 6-12 essential topics only.
"""

    response = llm.invoke(prompt)
    text = response.content

    lines = text.split("\n")
    topics = []

    for line in lines:
        # remove numbering and markdown
        clean = re.sub(r"^\d+\.\s*", "", line)
        clean = clean.replace("**", "").strip()

        if clean:
            topics.append(clean)

    return topics