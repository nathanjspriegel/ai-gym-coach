import os 
import datetime 
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

os.makedirs("data", exist_ok=True)
engine = create_engine("sqlite:///data/gym.db")

class Base(DeclarativeBase):
    pass

class WorkoutSet(Base):
    __tablename__ = "workout_sets"
    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime.date]
    exercise: Mapped[str]
    weight: Mapped[float]
    reps: Mapped[int]

Base.metadata.create_all(engine)

