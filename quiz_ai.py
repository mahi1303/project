
from llm import get_llm
import json
import re

def generate_quiz(topic):
    llm = get_llm()

    prompt = f"""
Generate 8 beginner-to-intermediate multiple choice questions about {topic} programming.
Make sure they cover the most important concepts of the topic.

Return ONLY valid JSON.

Format:

[
{{
"question": "What is a variable?",
"options": ["A container","A loop","A function","A compiler"],
"answer": "A container",
"concept": "Variables"
}}
]
"""

    response = llm.invoke(prompt)
    text = response.content

    try:
        # extract JSON array using regex
        json_match = re.search(r"\[.*\]", text, re.DOTALL)

        if json_match:
            quiz = json.loads(json_match.group())
        else:
            quiz = []

    except Exception as e:
        print("JSON parsing error:", e)
        quiz = []

    return quiz