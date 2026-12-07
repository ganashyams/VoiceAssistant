import sqlite3
from datetime import datetime


class Memory:

    def __init__(self):

        self.database = "assistant_memory.db"

        self.create_tables()

    def connect(self):

        return sqlite3.connect(self.database)

    def create_tables(self):

        with self.connect() as connection:

            cursor = connection.cursor()

            # EXISTING CONVERSATION TABLE
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)

            # EXISTING GENERAL MEMORY TABLE
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    information TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)

            # NEW PERSONAL PROFILE TABLE
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT NOT NULL UNIQUE,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # NEW PREFERENCES TABLE
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preferences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT NOT NULL UNIQUE,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

    # ---------------------------------
    # CONVERSATION HISTORY
    # ---------------------------------

    def save_message(self, role, message):

        with self.connect() as connection:

            connection.execute("""
                INSERT INTO conversations
                (role, message, timestamp)
                VALUES (?, ?, ?)
            """, (
                role,
                message,
                datetime.now().isoformat()
            ))

    def add_conversation(self, role, message):

        self.save_message(role, message)

    def get_recent_conversations(self, limit=12):

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT role, message
                FROM conversations
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            results = cursor.fetchall()

        return list(reversed(results))

    def clear_conversations(self):

        with self.connect() as connection:

            connection.execute(
                "DELETE FROM conversations"
            )

    # ---------------------------------
    # GENERAL PERSONAL MEMORIES
    # ---------------------------------

    def save_memory(self, information):

        information = information.strip()

        if not information:
            return False

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT id FROM memories
                WHERE LOWER(information) = LOWER(?)
            """, (information,))

            if cursor.fetchone():
                return False

            connection.execute("""
                INSERT INTO memories
                (information, timestamp)
                VALUES (?, ?)
            """, (
                information,
                datetime.now().isoformat()
            ))

        return True

    def get_memories(self, limit=30):

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT information
                FROM memories
                ORDER BY id DESC
                LIMIT ?
            """, (limit,))

            results = cursor.fetchall()

        return [item[0] for item in results]

    # ---------------------------------
    # PERSONAL PROFILE
    # ---------------------------------

    def set_profile(self, key, value):

        key = key.strip().lower()
        value = value.strip()

        if not key or not value:
            return False

        with self.connect() as connection:

            connection.execute("""
                INSERT INTO profile
                (key, value, updated_at)
                VALUES (?, ?, ?)

                ON CONFLICT(key)
                DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
            """, (
                key,
                value,
                datetime.now().isoformat()
            ))

        return True

    def get_profile(self):

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT key, value
                FROM profile
                ORDER BY key
            """)

            results = cursor.fetchall()

        return dict(results)

    def delete_profile_item(self, key):

        key = key.strip().lower()

        with self.connect() as connection:

            cursor = connection.execute("""
                DELETE FROM profile
                WHERE LOWER(key) = LOWER(?)
            """, (key,))

            return cursor.rowcount > 0

    # ---------------------------------
    # PERSONAL PREFERENCES
    # ---------------------------------

    def set_preference(self, key, value):

        key = key.strip().lower()
        value = value.strip()

        if not key or not value:
            return False

        with self.connect() as connection:

            connection.execute("""
                INSERT INTO preferences
                (key, value, updated_at)
                VALUES (?, ?, ?)

                ON CONFLICT(key)
                DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at
            """, (
                key,
                value,
                datetime.now().isoformat()
            ))

        return True

    def get_preferences(self):

        with self.connect() as connection:

            cursor = connection.execute("""
                SELECT key, value
                FROM preferences
                ORDER BY key
            """)

            results = cursor.fetchall()

        return dict(results)

    def delete_preference(self, key):

        key = key.strip().lower()

        with self.connect() as connection:

            cursor = connection.execute("""
                DELETE FROM preferences
                WHERE LOWER(key) = LOWER(?)
            """, (key,))

            return cursor.rowcount > 0