
import sqlite3
import json
import pandas as pd

from datetime import datetime
from pathlib import Path


DB_NAME = Path(__file__).parent / "crowdpulse.db"


def initialize_database():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS simulation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                total_crowd INTEGER,
                overall_risk TEXT,
                critical_zones INTEGER,
                high_risk_zones INTEGER,
                zone_reports TEXT,
                ml_results TEXT
            )
        """)

        conn.commit()


def save_simulation(result, ml_results):

    summary = result["summary"]

    with sqlite3.connect(DB_NAME) as conn:

        cursor = conn.execute("""
            INSERT INTO simulation_history (
                timestamp,
                total_crowd,
                overall_risk,
                critical_zones,
                high_risk_zones,
                zone_reports,
                ml_results
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            summary["total_crowd"],
            summary["overall_risk"],
            summary["critical_zones"],
            summary["high_risk_zones"],
            json.dumps(result["reports"]),
            json.dumps(ml_results)
        ))

        conn.commit()

        return cursor.lastrowid


def get_history():

    with sqlite3.connect(DB_NAME) as conn:

        return pd.read_sql_query("""
            SELECT
                id,
                timestamp,
                total_crowd,
                overall_risk,
                critical_zones,
                high_risk_zones
            FROM simulation_history
            ORDER BY id DESC
        """, conn)


def get_analytics():

    history = get_history()

    if history.empty:

        return {
            "total_simulations": 0,
            "average_crowd": 0,
            "critical_events": 0,
            "maximum_crowd": 0
        }

    return {
        "total_simulations": len(history),

        "average_crowd": round(
            float(history["total_crowd"].mean()), 2
        ),

        "critical_events": int(
            (history["overall_risk"] == "CRITICAL").sum()
        ),

        "maximum_crowd": int(
            history["total_crowd"].max()
        )
    }


def clear_history():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute(
            "DELETE FROM simulation_history"
        )

        conn.commit()


initialize_database()


if __name__ == "__main__":

    print("SQLITE DATABASE: OK")

    print("\nDatabase location:")
    print(DB_NAME)

    print("\nHistorical Analytics:")
    print(get_analytics())

    print("\nSimulation History:")
    print(get_history())
