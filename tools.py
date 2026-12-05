from langchain.tools import tool
from datetime import date, timedelta
import pandas as pd
from sqlalchemy.orm import Session
from db import engine, WorkoutSet
from sqlalchemy import select

@tool
def log_exercise(name: str, weight: float, reps: int) -> str:
    """Log a single set of an exercise with its weight and reps. 
    Call once for each set the user did. Before logging, 
    call get_exercise_names and reuse an existing name if the exercise matches one."""

    name = name.strip().title()

    with Session(engine) as session:
        session.add(WorkoutSet(date=date.today(), exercise=name, weight=weight, reps=reps))
        session.commit()

    return f"Logged {name}: {weight} x {reps}"

@tool
def get_exercise_names() -> str:
    """Get the list of exercise names already logged. Use this before logging to reuse existing names."""

    with Session(engine) as session:
        names = session.scalars(select(WorkoutSet.exercise).distinct()).all()

    if not names:
        return "No exercises logged yet."

    return ", ".join(names)

@tool
def get_personal_record(name: str) -> str:
    """Get the user's personal record for an exercise: the heaviest weight lifted, with the reps and date of that set. 
    Use the exact name from get_exercise_names."""

    name = name.strip().title()
    
    with Session(engine) as session:
        pr = session.scalars(
            select(WorkoutSet)
            .where(WorkoutSet.exercise == name)
            .order_by(WorkoutSet.weight.desc())
        ).first()

    if pr is None:
        return f"No personal record for {name} yet."

    return f"Your personal record for {name} is {pr.weight} lbs for {pr.reps} reps on {pr.date}."

@tool
def get_today() -> str:
    """Get today's date and day of the week. 
    Use this to determine dates such as 'yesterday' or 'last Friday'."""
    
    today = date.today()
    return today.strftime("%A, %Y-%m-%d")

@tool
def get_workout_history(day: str) -> str:
    """Get each set with its weight and reps for every exercise done on a given day.
    The date must be in YYYY-MM-DD format.
    Use get_today to determine dates like 'yesterday' or 'last Friday'."""

    try:
        target = date.fromisoformat(day)
    except ValueError:
        return "Date must be in YYYY-MM-DD format."

    with Session(engine) as session:
        sets = session.scalars(
            select(WorkoutSet)
            .where(WorkoutSet.date == target)
            .order_by(WorkoutSet.id)
        ).all()

    if not sets:
        return f"No workout logged on {day}."

    return "\n".join(f"{s.exercise}: {s.weight} lbs x {s.reps}" for s in sets)

@tool
def get_exercise_progress(name: str, days: int = 30) -> str:
    """Show progress for a given exercise over a given number of days (30 default). 
    Use the exact name from get_exercise_names."""

    name = name.strip().title()
    cutoff = date.today() - timedelta(days=days)

    query = select(WorkoutSet.date, WorkoutSet.weight).where(
        WorkoutSet.exercise == name,
        WorkoutSet.date >= cutoff,
    )
    df = pd.read_sql(query, engine)

    if df.empty:
        return f"No {name} logged in the last {days} days."

    daily_best = df.groupby("date")["weight"].max()

    return "\n".join(f"{day}: {weight} lbs" for day, weight in daily_best.items())
    








