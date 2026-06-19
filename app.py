from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
import json

from auth import register_user, login_user
from resume_parser import analyze_resume
from interview_engine import generate_questions, evaluate_interview

app = Flask(__name__)
app.secret_key = "super_secret_key"

DB_NAME = "interview.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")


# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        success, msg = register_user(
            request.form["username"],
            request.form["email"],
            request.form["password"]
        )

        if success:
            return redirect("/login")

        return render_template("signup.html", error=msg)

    return render_template("signup.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = login_user(
            request.form["email"],
            request.form["password"]
        )

        if user:
            session["user"] = user
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        company = request.form["company"]
        role = request.form["role"]
        jd = request.form["job_description"]
        pdf = request.files["resume"]

        os.makedirs("uploads", exist_ok=True)
        pdf_path = os.path.join("uploads", pdf.filename)
        pdf.save(pdf_path)

        resume_data = analyze_resume(pdf_path)
        questions = generate_questions(resume_data, jd, role, company)

        conn = get_connection()
        cursor = conn.cursor()

        # STORE SESSION IN DB (NOT FLASK SESSION)
        cursor.execute("""
            INSERT INTO interview_sessions
            (user_id, company, role, jd, resume_data, questions)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session["user"]["id"],
            company,
            role,
            jd,
            json.dumps(resume_data),
            json.dumps(questions)
        ))

        conn.commit()
        conn.close()

        return redirect("/interview")

    return render_template("dashboard.html", user=session["user"])


# ---------------- INTERVIEW ----------------
@app.route("/interview", methods=["GET", "POST"])
def interview():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, questions, role, company, jd, resume_data
        FROM interview_sessions
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (session["user"]["id"],))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return redirect("/dashboard")

    session_id, questions, role, company, jd, resume_data = row

    questions = json.loads(questions)
    resume_data = json.loads(resume_data)

    if request.method == "POST":

        answers = [
            request.form.get(f"answer_{i}", "")
            for i in range(len(questions))
        ]

        result = evaluate_interview(
            role,
            company,
            resume_data,
            jd,
            questions,
            answers
        )

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO interviews(
            user_id, company, role,
            overall_score,
            technical_score,
            communication_score,
            problem_solving_score,
            confidence_score,
            feedback
        )
        VALUES(?,?,?,?,?,?,?,?,?)
        """, (
            session["user"]["id"],
            company,
            role,
            result["overall_score"],
            result["technical_score"],
            result["communication_score"],
            result["problem_solving_score"],
            result["confidence_score"],
            result["final_feedback"]
        ))

        conn.commit()
        conn.close()

        session["result"] = result
        return redirect("/result")

    return render_template("interview.html", questions=questions)


# ---------------- RESULT ----------------
@app.route("/result")
def result():
    if "user" not in session:
        return redirect("/login")

    return render_template("result.html", result=session.get("result"))


# ---------------- HISTORY ----------------
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT company, role, overall_score, created_at
    FROM interviews
    WHERE user_id=?
    ORDER BY id DESC
    """, (session["user"]["id"],))

    rows = cursor.fetchall()
    conn.close()

    return render_template("history.html", rows=rows)


if __name__ == "__main__":
    app.run(debug=True)