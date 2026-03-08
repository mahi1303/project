from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3

from projects_data import projects
from roadmap_ai import generate_roadmap
from quiz_ai import generate_quiz
from recs_ai import get_learning_recs

app = Flask(__name__)
app.secret_key = "secret123"


# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (name,email,password) VALUES (?,?,?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cur.fetchone()

        conn.close()

        if user:
            session["user_id"] = user[0]
            session["name"] = user[1]

            return redirect("/dashboard")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("dashboard.html", name=session["name"])


# ---------------- SELECT PROGRAMMING LANGUAGE ----------------
@app.route("/goal", methods=["GET", "POST"])
def goal():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        language = request.form["language"]

        session["language"] = language
        session["topic_index"] = 0

        return redirect("/path")

    return render_template("goal.html")


# ---------------- AI ROADMAP ----------------
@app.route("/path")
def path():

    if "language" not in session:
        return redirect("/goal")

    language = session.get("language")

    # generate roadmap
    topics = generate_roadmap(language)

    # store roadmap in session
    session["topics"] = topics
    session["topic_index"] = 0

    return render_template(
        "path.html",
        language=language,
        path=topics
    )


# ---------------- AI QUIZ ----------------
@app.route("/test", methods=["GET", "POST"])
def test():

    if "language" not in session:
        return redirect("/goal")

    topics = session.get("topics", [])
    index = session.get("topic_index", 0)

    # if all topics finished
    if index >= len(topics):
        return render_template("result.html", finished=True)

    topic = topics[index]

    # generate quiz for current topic
    if request.method == "GET":
        session["quiz"] = generate_quiz(topic)

    quiz = session.get("quiz", [])

    if request.method == "POST":

        score = 0
        weak_topics = []

        # Check answers and identify weak topics
        for i, q in enumerate(quiz):
            selected = request.form.get(f"question{i}")
            if selected == q.get("answer"):
                score += 1
            else:
                weak_topics.append(q.get("concept"))

        total = len(quiz)
        percentage = (score / total) * 100 if total > 0 else 0

        # store weak topics in session
        session["weak_topics"] = weak_topics

        # Fetch AI-curated learning resources for weak topics
        learning_links = get_learning_recs(weak_topics) if weak_topics else {}

        # move to next topic
        session["topic_index"] = index + 1

        # Render result page with score, weak topics, and resources
        return render_template(
            "result.html",
            score=score,
            total=total,
            percentage=percentage,
            weak_topics=weak_topics,
            learning_links=learning_links,
            language=session.get("language")
        )

    return render_template(
        "test.html",
        topic=topic,
        quiz=quiz
    )
# ---------------- PROJECT RECOMMENDATIONS ----------------
@app.route("/recommend-projects")
def recommend_projects():

    if "language" not in session:
        return jsonify({"recommended_projects": []})

    language = session.get("language")

    recommended = []

    for p in projects:

        if language.lower() in [s.lower() for s in p["skills"]]:
            recommended.append(p)

    return jsonify({"recommended_projects": recommended})

@app.route("/recs")
def recs():
    if "user_id" not in session:
        return redirect("/login")

    weak_topics = session.get("weak_topics", [])
    language = session.get("language", "Python")  # fallback

    if not weak_topics:
        return render_template("recs.html", resources={}, message="No weak topics yet!", language=language)

    # Get AI-curated learning resources
    resources = get_learning_recs(weak_topics)

    return render_template("recs.html", resources=resources, language=language)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)