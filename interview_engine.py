import json
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"


# ----------------------------
# SAFE JSON PARSER
# ----------------------------
def safe_json(content):
    try:
        return json.loads(content)
    except:
        # extract JSON block if model adds extra text
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(content[start:end+1])
            except:
                pass
    return None


# ----------------------------
# Generate Questions
# ----------------------------
def generate_questions(resume_data, job_description, role, company):

    prompt = f"""
You are a senior interviewer at {company}.

Role: {role}

Job Description:
{job_description}

Resume Skills:
{resume_data.get('skills', [])}

Resume Projects:
{resume_data.get('projects', [])}

Generate exactly 8 interview questions:
- 3 resume-based
- 3 job description based
- 2 HR/behavioral

STRICT RULES:
- Return ONLY valid JSON array
- No explanations
- No numbering

Format:
["q1","q2","q3","q4","q5","q6","q7","q8"]
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5
    )

    content = response.choices[0].message.content

    data = safe_json(content)

    if isinstance(data, list):
        return data[:8]

    # fallback
    return content.split("\n")[:8]


# ----------------------------
# Evaluate Interview (FIXED)
# ----------------------------
def evaluate_interview(role, company, resume_data, job_description, questions, answers):

    qa_text = ""

    for q, a in zip(questions, answers):
        qa_text += f"""
QUESTION: {q}
ANSWER: {a}
"""

    prompt = f"""
You are a strict senior interviewer at {company}.

Evaluate this candidate for role: {role}

IMPORTANT SCORING RULES:
- All scores MUST be between 0 and 100
- Be realistic and consistent
- Do NOT output anything except JSON

Resume:
{resume_data}

Job Description:
{job_description}

Interview QA:
{qa_text}

Return ONLY JSON in this format:

{{
"overall_score": number,
"technical_score": number,
"communication_score": number,
"problem_solving_score": number,
"confidence_score": number,

"strengths": ["..."],
"weaknesses": ["..."],
"improvements": ["..."],

"final_feedback": "short summary"
}}
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    content = response.choices[0].message.content

    data = safe_json(content)

    # ---------------- FIX BAD OUTPUT ----------------
    if not data:
        return fallback_result()

    # clamp scores (VERY IMPORTANT)
    score_keys = [
        "overall_score",
        "technical_score",
        "communication_score",
        "problem_solving_score",
        "confidence_score"
    ]

    for k in score_keys:
        if k not in data:
            data[k] = 50
        else:
            try:
                data[k] = max(0, min(100, int(data[k])))
            except:
                data[k] = 50

    data.setdefault("strengths", [])
    data.setdefault("weaknesses", [])
    data.setdefault("improvements", [])
    data.setdefault("final_feedback", "No feedback")

    return data


# ----------------------------
# FALLBACK SAFE RESULT
# ----------------------------
def fallback_result():
    return {
        "overall_score": 65,
        "technical_score": 65,
        "communication_score": 65,
        "problem_solving_score": 65,
        "confidence_score": 65,
        "strengths": ["Basic technical understanding"],
        "weaknesses": ["Needs refinement"],
        "improvements": ["Practice more interviews"],
        "final_feedback": "Fallback evaluation due to parsing issue."
    }