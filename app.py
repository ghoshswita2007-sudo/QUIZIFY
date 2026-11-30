import os
import json
import random
import sqlite3
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Load secret key securely from environment variables
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is not configured!")

# OpenAI configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), "quizify.db")

# Local-development session store
# Replace with Redis or database-backed sessions for production
QUIZ_SESSIONS = {}
  # Local-development session store; use Redis/database for production.

COURSES = ["B.Tech", "M.Tech", "BBA", "MBA", "BA", "MA", "B.Com", "M.Com", "IT"]
DIFFICULTIES = ["Easy", "Medium", "Hard"]

# Starter question bank. Add course-specific questions here as the project grows.
QUESTION_BANK = {
    "Easy": [
        {"question":"Which data structure follows the FIFO principle?","options":["Stack","Queue","Tree","Graph"],"answer":"Queue","topic":"Data Structures","explanation":"A queue follows First In, First Out (FIFO)."},
        {"question":"What does HTML stand for?","options":["HyperText Markup Language","HighText Machine Language","Hyper Transfer Markup Link","Home Tool Markup Language"],"answer":"HyperText Markup Language","topic":"Web Development","explanation":"HTML is the standard markup language used to structure web pages."},
        {"question":"Which SQL command is used to retrieve data?","options":["INSERT","UPDATE","SELECT","DELETE"],"answer":"SELECT","topic":"Database Management","explanation":"SELECT retrieves records from one or more database tables."},
        {"question":"What is the value of 5 × 6?","options":["11","25","30","35"],"answer":"30","topic":"Quantitative Aptitude","explanation":"5 multiplied by 6 equals 30."},
        {"question":"Which of these is an operating system?","options":["Python","Linux","HTML","MySQL"],"answer":"Linux","topic":"Operating Systems","explanation":"Linux is an open-source operating system."},
        {"question":"In Python, which symbol starts a comment?","options":["//","#","<!--","**"],"answer":"#","topic":"Python Basics","explanation":"A hash symbol begins a single-line Python comment."},
        {"question":"What is the full form of CPU?","options":["Central Processing Unit","Computer Personal Unit","Central Program Utility","Control Processing User"],"answer":"Central Processing Unit","topic":"Computer Fundamentals","explanation":"CPU stands for Central Processing Unit."},
        {"question":"Which is a primary function of management?","options":["Planning","Compiling","Debugging","Routing"],"answer":"Planning","topic":"Management Fundamentals","explanation":"Planning is a core management function."},
        {"question":"Which financial statement shows assets and liabilities?","options":["Income Statement","Balance Sheet","Cash Memo","Sales Register"],"answer":"Balance Sheet","topic":"Accounting","explanation":"A balance sheet presents assets, liabilities and equity at a point in time."},
        {"question":"Which keyword is used to define a function in Python?","options":["func","define","def","function"],"answer":"def","topic":"Python Basics","explanation":"Python functions are defined using the def keyword."}
    ],
    "Medium": [
        {"question":"What is the average time complexity of searching in a hash table?","options":["O(1)","O(log n)","O(n)","O(n log n)"],"answer":"O(1)","topic":"Data Structures","explanation":"A well-designed hash table provides average-case constant-time lookup."},
        {"question":"Which SQL clause filters grouped records?","options":["WHERE","ORDER BY","HAVING","DISTINCT"],"answer":"HAVING","topic":"Database Management","explanation":"HAVING filters groups after GROUP BY is applied."},
        {"question":"Which protocol is primarily used to securely browse websites?","options":["FTP","HTTPS","SMTP","Telnet"],"answer":"HTTPS","topic":"Computer Networks","explanation":"HTTPS uses TLS to encrypt communication between browser and server."},
        {"question":"What does normalization reduce in a relational database?","options":["Data redundancy","Network speed","Table names","Query language"],"answer":"Data redundancy","topic":"Database Management","explanation":"Normalization organizes data to reduce redundancy and anomalies."},
        {"question":"Which Python structure is immutable?","options":["List","Dictionary","Set","Tuple"],"answer":"Tuple","topic":"Python Basics","explanation":"Tuples cannot be changed after they are created."},
        {"question":"In project management, what does a critical path identify?","options":["Cheapest tasks","Longest dependent task sequence","Team hierarchy","Project budget"],"answer":"Longest dependent task sequence","topic":"Project Management","explanation":"The critical path determines the shortest possible project duration."},
        {"question":"Which ratio measures short-term liquidity?","options":["Debt-equity ratio","Current ratio","Gross profit ratio","Return on equity"],"answer":"Current ratio","topic":"Financial Management","explanation":"The current ratio compares current assets with current liabilities."},
        {"question":"What is the output of 2 ** 3 in Python?","options":["6","8","9","5"],"answer":"8","topic":"Python Basics","explanation":"The ** operator performs exponentiation: 2 to the power 3 is 8."},
        {"question":"Which sampling method gives every member an equal chance of selection?","options":["Convenience","Judgment","Simple random","Quota"],"answer":"Simple random","topic":"Research Methods","explanation":"Simple random sampling gives each population member an equal selection probability."},
        {"question":"Which market structure has many sellers offering differentiated products?","options":["Monopoly","Perfect competition","Monopolistic competition","Oligopoly"],"answer":"Monopolistic competition","topic":"Economics","explanation":"Monopolistic competition combines many sellers with product differentiation."}
    ],
    "Hard": [
        {"question":"Which algorithmic technique is commonly used by Dijkstra's algorithm?","options":["Dynamic programming","Greedy strategy","Backtracking","Divide and conquer"],"answer":"Greedy strategy","topic":"Algorithms","explanation":"Dijkstra repeatedly selects the unvisited vertex with the smallest tentative distance."},
        {"question":"What is the maximum number of edges in a simple undirected graph with n vertices?","options":["n²","n(n−1)/2","n(n+1)/2","2n"],"answer":"n(n−1)/2","topic":"Graph Theory","explanation":"Every pair of distinct vertices can contribute one edge."},
        {"question":"Which normal form removes transitive dependencies of non-key attributes?","options":["1NF","2NF","3NF","4NF"],"answer":"3NF","topic":"Database Management","explanation":"Third Normal Form eliminates transitive dependencies for non-key attributes."},
        {"question":"In operating systems, thrashing is associated with excessive:","options":["CPU scheduling","Page swapping","File compression","Caching"],"answer":"Page swapping","topic":"Operating Systems","explanation":"Thrashing occurs when the system spends too much time paging rather than executing."},
        {"question":"Which principle states that modules should depend on abstractions?","options":["Open-closed","Liskov substitution","Dependency inversion","Single responsibility"],"answer":"Dependency inversion","topic":"Software Engineering","explanation":"Dependency inversion encourages high-level and low-level modules to depend on abstractions."},
        {"question":"If a project has PV=80, EV=72 and AC=90, what is its cost performance index?","options":["0.8","0.9","1.1","1.25"],"answer":"0.8","topic":"Project Management","explanation":"CPI = EV / AC = 72 / 90 = 0.8."},
        {"question":"Which condition is sufficient for a matrix to be invertible?","options":["Determinant equals zero","Determinant is non-zero","All entries are positive","Matrix is rectangular"],"answer":"Determinant is non-zero","topic":"Linear Algebra","explanation":"A square matrix is invertible exactly when its determinant is non-zero."},
        {"question":"Under CAP theorem, during a network partition a distributed system must trade off between:","options":["Latency and throughput","Consistency and availability","Storage and memory","Security and privacy"],"answer":"Consistency and availability","topic":"Distributed Systems","explanation":"When a partition occurs, a system cannot guarantee both consistency and availability."},
        {"question":"Which valuation method assumes the earliest inventory purchases are sold first?","options":["LIFO","FIFO","Weighted average","Specific identification"],"answer":"FIFO","topic":"Accounting","explanation":"FIFO assigns the oldest inventory costs to cost of goods sold first."},
        {"question":"In hypothesis testing, a Type I error means:","options":["Failing to reject a false null","Rejecting a true null","Accepting every alternative","Using a small sample"],"answer":"Rejecting a true null","topic":"Statistics","explanation":"A Type I error is a false positive: rejecting a null hypothesis that is actually true."}
    ]
}

MATERIALS = [
    {"title":"Python Fundamentals","topic":"Python Basics","course":"IT / B.Tech","description":"Revise variables, data types, loops, functions, lists, tuples and dictionaries.","url":"https://docs.python.org/3/tutorial/"},
    {"title":"Data Structures & Algorithms","topic":"Data Structures","course":"B.Tech / M.Tech / IT","description":"Review arrays, stacks, queues, trees, graphs and algorithm complexity.","url":"https://www.geeksforgeeks.org/data-structures/"},
    {"title":"Database Management Systems","topic":"Database Management","course":"B.Tech / M.Tech / IT","description":"Study SQL, keys, joins, normalization and transactions.","url":"https://www.postgresql.org/docs/"},
    {"title":"Management Fundamentals","topic":"Management Fundamentals","course":"BBA / MBA","description":"Revise planning, organizing, leadership, control and decision-making.","url":"https://openstax.org/subjects/business"},
    {"title":"Accounting Basics","topic":"Accounting","course":"B.Com / M.Com / BBA / MBA","description":"Practice journal entries, ledgers, balance sheets and financial ratios.","url":"https://openstax.org/details/books/principles-financial-accounting"},
    {"title":"Economics & Research Methods","topic":"Economics","course":"BA / MA / BBA / MBA","description":"Review market structures, demand, supply, sampling and research design.","url":"https://openstax.org/subjects/social-sciences"}
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student TEXT NOT NULL,
            course TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percentage REAL NOT NULL,
            weak_topics TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")

def generate_ai_questions(course, difficulty):
    """Use OpenAI when OPENAI_API_KEY is configured; otherwise return None for fallback."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        prompt = f"""
Create exactly 10 original multiple-choice quiz questions for students studying {course}.
Difficulty: {difficulty}. Mix relevant syllabus topics. Return ONLY valid JSON:
{{"questions":[{{"question":"...","options":["A","B","C","D"],"answer":"exact option text","topic":"short topic","explanation":"clear 1-2 sentence explanation"}}]}}
Rules: exactly 4 options per question; one correct answer; no duplicate questions; age-appropriate; technically accurate.
"""
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=prompt
        )
        data = json.loads(response.output_text)
        questions = data.get("questions", [])
        if len(questions) != 10:
            return None
        for q in questions:
            if len(q.get("options", [])) != 4 or q.get("answer") not in q.get("options", []):
                return None
            q.setdefault("topic", "General")
            q.setdefault("explanation", "Review this concept in the recommended study materials.")
        return questions
    except Exception as exc:
        app.logger.warning("AI generation unavailable; using question bank: %s", exc)
        return None

@app.route("/")
def index():
    return render_template("index.html", courses=COURSES)

@app.route("/api/start", methods=["POST"])
def start_quiz():
    data = request.get_json(force=True)
    student = (data.get("student") or "Learner").strip()[:50] or "Learner"
    course = data.get("course")
    difficulty = data.get("difficulty")
    if course not in COURSES or difficulty not in DIFFICULTIES:
        return jsonify({"error": "Please select a valid course and difficulty."}), 400

    questions = generate_ai_questions(course, difficulty)
    source = "AI-generated"
    if not questions:
        questions = random.sample(QUESTION_BANK[difficulty], 10)
        source = "starter question bank (randomized)"

    quiz_id = str(random.getrandbits(64))
    QUIZ_SESSIONS[quiz_id] = {"student": student, "course": course, "difficulty": difficulty, "questions": questions}
    safe_questions = [{k:v for k,v in q.items() if k != "answer"} for q in questions]
    return jsonify({"quiz_id": quiz_id, "questions": safe_questions, "source": source})

@app.route("/api/submit", methods=["POST"])
def submit_quiz():
    data = request.get_json(force=True)
    quiz_id = data.get("quiz_id")
    quiz = QUIZ_SESSIONS.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz session expired. Please start again."}), 400

    answers = data.get("answers", [])
    questions = quiz["questions"]
    score = 0
    topic_stats = {}
    for i, q in enumerate(questions):
        topic = q.get("topic", "General")
        topic_stats.setdefault(topic, {"correct": 0, "total": 0})
        topic_stats[topic]["total"] += 1
        chosen = answers[i] if i < len(answers) else None
        if chosen == q["answer"]:
            score += 1
            topic_stats[topic]["correct"] += 1

    weak_topics = [topic for topic, stats in topic_stats.items()
                   if stats["correct"] < stats["total"]]
    percentage = round(score / len(questions) * 100, 1)
    student = quiz["student"]
    with db() as con:
        con.execute("""INSERT INTO results
        (student, course, difficulty, score, total, percentage, weak_topics, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (student, quiz["course"], quiz["difficulty"], score, len(questions),
         percentage, json.dumps(weak_topics), datetime.now().isoformat(timespec="seconds")))

    if percentage == 100:
        feedback = "Outstanding! You achieved a perfect score. Keep challenging yourself."
    elif percentage >= 80:
        feedback = "Excellent work! Revise the missed concepts to move towards a perfect score."
    elif percentage >= 60:
        feedback = "Good progress. Focus on the topics listed below and practice consistently."
    elif percentage >= 40:
        feedback = "You're building your foundation. Revisit the recommended materials and try again."
    else:
        feedback = "Don't be discouraged. Start with the fundamentals, study one topic at a time and retry."

    explanations = [{"question": q["question"], "correct_answer": q["answer"],
                     "explanation": q.get("explanation", "")} for q in questions]
    QUIZ_SESSIONS.pop(quiz_id, None)
    return jsonify({"score": score, "total": len(questions), "percentage": percentage,
                    "feedback": feedback, "weak_topics": weak_topics,
                    "perfect": percentage == 100, "explanations": explanations})

@app.route("/api/dashboard")
def dashboard():
    student = request.args.get("student", "Learner")[:50]
    since = (datetime.now() - timedelta(days=6)).date().isoformat()
    with db() as con:
        rows = con.execute("""SELECT * FROM results WHERE student=? AND date(created_at)>=?
                              ORDER BY created_at DESC""", (student, since)).fetchall()
        all_rows = con.execute("""SELECT COUNT(*) AS attempts, COALESCE(AVG(percentage),0) AS average,
                                  COALESCE(MAX(percentage),0) AS best
                                  FROM results WHERE student=?""", (student,)).fetchone()
    daily = {}
    for offset in range(6, -1, -1):
        day = (datetime.now() - timedelta(days=offset)).date().isoformat()
        daily[day] = []
    for row in rows:
        day = row["created_at"][:10]
        if day in daily:
            daily[day].append(row["percentage"])
    chart = [{"day": datetime.fromisoformat(day).strftime("%a"), "score":
              round(sum(scores)/len(scores), 1) if scores else 0,
              "attempts": len(scores)} for day, scores in daily.items()]
    recent = [{"course":r["course"], "difficulty":r["difficulty"], "score":r["score"],
               "total":r["total"], "percentage":r["percentage"],
               "date":datetime.fromisoformat(r["created_at"]).strftime("%d %b")}
              for r in rows[:10]]
    return jsonify({"attempts":all_rows["attempts"], "average":round(all_rows["average"],1),
                    "best":all_rows["best"], "chart":chart, "recent":recent})

@app.route("/api/materials")
def materials():
    return jsonify(MATERIALS)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
