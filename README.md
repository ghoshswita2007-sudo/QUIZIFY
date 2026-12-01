# QUIZIFY — AI-powered Quiz Application
## 🚀 Live Demo

Try QUIZIFY here:

**[Click here to use QUIZIFY](https://quizify-1-kf7t.onrender.com)**

## 💻 Source Code

[View QUIZIFY on GitHub](https://github.com/ghoshswita2007-sudo/QUIZIFY)

A Flask-based quiz application with a modern responsive interface, timed quizzes, performance feedback, study materials and weekly analytics.

## Features
- 9 degree programmes: B.Tech, M.Tech, BBA, MBA, BA, MA, B.Com, M.Com and IT
- Easy, Medium and Hard difficulty levels
- 10 questions per quiz and a 15-second timer per question
- Randomized starter question bank
- Optional AI question generation using the OpenAI API
- Results, topic-level improvement suggestions and answer explanations
- Study materials library
- Weekly dashboard with daily score averages
- Perfect-score appreciation badge
- SQLite result storage

## Requirements
- Python 3.10+
- pip
- An OpenAI API key only if you want live AI-generated questions (otherwise the app uses its randomized starter bank)

## Run locally (Windows)
1. Download and extract the project ZIP.
2. Open the extracted `quizify_project` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Copy `.env.example` and rename the copy to `.env`.
7. Add your API key to `.env` if you have one. Never upload `.env` to GitHub.
8. Start the app:

   ```bash
   python app.py
   ```

9. Open `http://127.0.0.1:5000` in your browser.

## AI question generation
When `OPENAI_API_KEY` is configured, the backend asks the selected model for 10 fresh questions for the selected course and difficulty. If the key is missing or generation fails, the app falls back to the built-in randomized question bank. The starter bank is a demo and is not a complete syllabus for every degree.

Set `OPENAI_MODEL` in `.env` to a model available to your API account.

## Important next improvements
- Add student login and password hashing before deploying publicly.
- Add a larger, reviewed question bank for each programme and subject.
- Validate AI-generated questions and store question history to reduce repeats.
- Add pagination/filtering to study materials and admin tools to upload notes/PDFs.
- Add CSRF protection, rate limits and production configuration before deployment.
- For production, use a persistent database and a production WSGI server.

## GitHub upload
Create a new public repository named `quizify-quiz-application`. From the project folder:

```bash
git init
git add .
git commit -m "Initial commit - Quizify quiz application"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/quizify-quiz-application.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.
