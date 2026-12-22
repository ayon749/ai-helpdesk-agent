import sqlite3

from memory import DB_PATH

connection = sqlite3.connect(DB_PATH)

rows = connection.execute("""
    SELECT *
    FROM conversation_turns
    ORDER BY id
""").fetchall()

for row in rows:
    print(row)

connection.close()