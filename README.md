# AI Gym Coach

An AI workout assistant that logs sets and answers training questions through a chat, with a dashboard that charts progress over time.

![AI Gym Coach demo](images/demo.png)
_Screenshot shows generated sample data._

## Features

- **Chat-based logging:** Log sets in plain English in a variety of ways instead of filling out forms (e.g. "Just benched 225 x 8" or "315 squat for 9 reps", etc.)
- **Custom agent tools:** The AI uses specific tools based on your message:
  - `log_exercise`: Saves a set (exercise, weight, reps)
  - `get_exercise_names`: Lists exercises already logged
  - `get_personal_record`: Finds the heaviest set for an exercise
  - `get_today`: Gets today's date so the agent can work out "yesterday" or "last Friday"
  - `get_workout_history`: Lists every set from a given day
  - `get_exercise_progress`: Shows the best weight per day over a time range
- **Automatic exercise-name matching:** The agent checks existing names before logging, so "bench" is saved as "Barbell Bench Press" if that name already exists
- **Progress dashboard:** Pick an exercise and a time range (7 days to all-time) to chart your best weight per day

## Tech Stack

Python, LangChain, OpenAI API (GPT-4o-mini), Streamlit, SQLAlchemy, SQLite, pandas, Docker

## How It Works

1. Your message goes to a LangChain agent running GPT-4o-mini.
2. The agent decides which tool(s) to call, for example `get_exercise_names` and then `log_exercise`.
3. The tools read from and write to a SQLite database through SQLAlchemy.
4. The agent replies with the result, and the dashboard reloads from the database.

## Project Structure

```
app.py      # Streamlit dashboard and chat interface
main.py     # Terminal version of the chat
agent.py    # Agent setup
tools.py    # The custom tools the agent can call
db.py       # SQLite database and WorkoutSet table
Dockerfile  # Container setup
```

## Setup

You need an [OpenAI API key](https://platform.openai.com/api-keys). Create a `.env` file in the project folder:

```
OPENAI_API_KEY=put-your-key-here
```

### Option 1: Run with uv

```bash
uv sync
uv run streamlit run app.py
```

### Option 2: Run with Docker

```bash
docker build -t ai-gym-coach .
docker run -p 8501:8501 --env-file .env -v "$PWD/data:/app/data" ai-gym-coach
```

Then open http://localhost:8501.

The `-v` flag stores the database in your local `data/` folder, so workouts are kept when the container stops or is removed.

## Limitations

- Single-user: all workouts are stored in one local database
- Sets are always logged with today's date
- Requires your own OpenAI API key

## Future Improvements

- Log past workouts by date ("I did bench yesterday")
- User accounts so multiple people can track their own workouts
- More statistics/charts on dashboard
