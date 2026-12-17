import sqlite3

conn = sqlite3.connect("instance/recruitment.db")
user_id = 2

rows = conn.execute("""
    SELECT s.title, sp.status, sp.withdrawal_reason
    FROM study_participants sp
    JOIN studies s ON sp.study_id = s.study_id
    WHERE sp.user_id = ?
""", (user_id,)).fetchall()

if not rows:
    print(f"No studies found for user_id {user_id}.")
else:
    for title, status, reason in rows:
        print(f"Study: {title} | Status: {status} | Reason: {reason or 'N/A'}")

conn.close()