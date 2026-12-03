
import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.path.join("storage", "sentiment.db")


def get_connection():
    os.makedirs("storage", exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            review TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            confidence REAL NOT NULL,
            positive_score REAL NOT NULL,
            negative_score REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully!")


def save_review(review, sentiment, confidence,
                positive_score, negative_score):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO reviews (
            review,
            sentiment,
            confidence,
            positive_score,
            negative_score,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        review,
        sentiment,
        confidence,
        positive_score,
        negative_score,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    review_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return review_id


def get_all_reviews():
    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM reviews
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def get_dashboard_stats():
    connection = get_connection()

    total = connection.execute("""
        SELECT COUNT(*) FROM reviews
    """).fetchone()[0]

    positive = connection.execute("""
        SELECT COUNT(*) FROM reviews
        WHERE sentiment = 'Positive'
    """).fetchone()[0]

    negative = connection.execute("""
        SELECT COUNT(*) FROM reviews
        WHERE sentiment = 'Negative'
    """).fetchone()[0]

    neutral = connection.execute("""
        SELECT COUNT(*) FROM reviews
        WHERE sentiment = 'Neutral'
    """).fetchone()[0]

    average_confidence = connection.execute("""
        SELECT AVG(confidence) FROM reviews
    """).fetchone()[0]

    recent = connection.execute("""
        SELECT * FROM reviews
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    connection.close()

    return {
        "total_reviews": total,
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "average_confidence": round(
            average_confidence or 0, 2
        ),
        "recent_reviews": [dict(row) for row in recent]
    }


def delete_review(review_id):
    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM reviews WHERE id = ?
    """, (review_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted
