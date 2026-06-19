from PyPDF2 import PdfReader
import re


TECH_SKILLS = [
    "python",
    "java",
    "c",
    "c++",
    "javascript",
    "html",
    "css",
    "sql",
    "mysql",
    "mongodb",
    "tensorflow",
    "pytorch",
    "machine learning",
    "deep learning",
    "nlp",
    "opencv",
    "flask",
    "streamlit",
    "power bi",
    "tableau",
    "pandas",
    "numpy",
    "scikit-learn",
    "git",
    "github",
    "aws"
]


def extract_text_from_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def extract_skills(text):

    text_lower = text.lower()

    found_skills = []

    for skill in TECH_SKILLS:

        if skill.lower() in text_lower:
            found_skills.append(skill)

    return list(set(found_skills))


def extract_projects(text):

    projects = []

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        if len(line) > 10:

            keywords = [
                "project",
                "system",
                "application",
                "detector",
                "recognition",
                "prediction",
                "recommendation"
            ]

            if any(word in line.lower() for word in keywords):

                projects.append(line)

    return list(set(projects[:10]))


def analyze_resume(pdf_path):

    text = extract_text_from_pdf(pdf_path)

    skills = extract_skills(text)

    projects = extract_projects(text)

    return {
        "skills": skills,
        "projects": projects,
        "resume_text": text
    }


if __name__ == "__main__":

    pdf_file = input("Enter Resume PDF Path: ")

    result = analyze_resume(pdf_file)

    print("\n===== SKILLS =====")
    print(result["skills"])

    print("\n===== PROJECTS =====")
    print(result["projects"])