
import sqlite3
import json
import pandas as pd

from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).parent / "crowdpulse.db"


class HumanReviewAgent:

    def __init__(self):

        self.initialize_database()

    def initialize_database(self):

        with sqlite3.connect(DB_PATH) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS human_reviews (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    overall_risk TEXT,
                    recommendation TEXT,
                    decision TEXT,
                    feedback TEXT,
                    simulation_data TEXT
                )
            """)

            conn.commit()

    def submit_review(
        self,
        result,
        decision,
        feedback,
        ai_report=None
    ):

        valid_decisions = [
            "Approved",
            "Rejected",
            "Needs Further Review"
        ]

        if decision not in valid_decisions:

            raise ValueError("Invalid decision")

        snapshot = {
            "simulation": result,
            "ai_report": ai_report
        }

        with sqlite3.connect(DB_PATH) as conn:

            cursor = conn.execute("""
                INSERT INTO human_reviews (
                    timestamp,
                    overall_risk,
                    recommendation,
                    decision,
                    feedback,
                    simulation_data
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                result["summary"]["overall_risk"],
                result["recommendation"],
                decision,
                feedback,
                json.dumps(snapshot, default=str)
            ))

            conn.commit()

            return cursor.lastrowid

    def get_reviews(self):

        with sqlite3.connect(DB_PATH) as conn:

            return pd.read_sql_query("""
                SELECT
                    id,
                    timestamp,
                    overall_risk,
                    recommendation,
                    decision,
                    feedback
                FROM human_reviews
                ORDER BY id DESC
            """, conn)

    def get_statistics(self):

        reviews = self.get_reviews()

        return {
            "total": len(reviews),

            "approved": int(
                (reviews["decision"] == "Approved").sum()
            ),

            "rejected": int(
                (reviews["decision"] == "Rejected").sum()
            ),

            "needs_review": int(
                (
                    reviews["decision"] ==
                    "Needs Further Review"
                ).sum()
            )
        }


if __name__ == "__main__":

    agent = HumanReviewAgent()

    print("HUMAN-IN-THE-LOOP SYSTEM: OK")

    print(agent.get_statistics())
