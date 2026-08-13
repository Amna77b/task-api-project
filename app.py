import os
import time
from flask import Flask, jsonify, request
from sqlalchemy import create_engine, Column, Integer, String, Boolean, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import OperationalError

app = Flask(__name__)

# --- Database configuration ---
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "tasksdb")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

Base = declarative_base()


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), nullable=True)
    done = Column(Boolean, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "done": self.done,
        }


def wait_for_db_and_init(max_retries=10, delay=3):
    """Retry connecting to the database until it's ready (useful since
    the API container can start before Postgres is fully up)."""
    engine = create_engine(DATABASE_URL)
    for attempt in range(1, max_retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            Base.metadata.create_all(engine)
            print("Database connected and tables ready.")
            return engine
        except OperationalError:
            print(f"Database not ready (attempt {attempt}/{max_retries}), retrying in {delay}s...")
            time.sleep(delay)
    raise RuntimeError("Could not connect to the database after several retries.")


engine = wait_for_db_and_init()
SessionLocal = sessionmaker(bind=engine)


# --- Routes ---

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/tasks", methods=["GET"])
def get_tasks():
    session = SessionLocal()
    try:
        tasks = session.query(Task).all()
        return jsonify([t.to_dict() for t in tasks]), 200
    finally:
        session.close()


@app.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    session = SessionLocal()
    try:
        task = session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404
        return jsonify(task.to_dict()), 200
    finally:
        session.close()


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    if not title:
        return jsonify({"error": "'title' is required"}), 400

    session = SessionLocal()
    try:
        task = Task(
            title=title,
            description=data.get("description"),
            done=data.get("done", False),
        )
        session.add(task)
        session.commit()
        session.refresh(task)
        return jsonify(task.to_dict()), 201
    finally:
        session.close()


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    session = SessionLocal()
    try:
        task = session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404

        if "title" in data:
            task.title = data["title"]
        if "description" in data:
            task.description = data["description"]
        if "done" in data:
            task.done = data["done"]

        session.commit()
        session.refresh(task)
        return jsonify(task.to_dict()), 200
    finally:
        session.close()


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    session = SessionLocal()
    try:
        task = session.get(Task, task_id)
        if not task:
            return jsonify({"error": "Task not found"}), 404
        session.delete(task)
        session.commit()
        return jsonify({"message": "Task deleted"}), 200
    finally:
        session.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)