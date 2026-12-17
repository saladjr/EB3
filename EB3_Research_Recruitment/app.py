import os
import sqlite3
from flask import Flask, render_template, request, abort

app = Flask(__name__)
DB_PATH = os.path.join("instance", "recruitment.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/", methods=["GET"])
@app.route("/search", methods=["GET"])
def search_participants():
    conn = get_db()
    

    # this is for simulation (choosing which user type)
    current_user_id = 1
    user = conn.execute("SELECT * FROM users WHERE user_id = ?", (current_user_id,)).fetchone()

    #role and verification gate
    if not user or user["role"] != "researcher" or user["is_verified"] != 1:
        conn.close()
        abort(403, description="Access Denied")

    # Filter values
    keyword = request.args.get("keyword", "").strip()
    location = request.args.get("location", "").strip()
    min_age = request.args.get("min_age", "").strip()
    max_age = request.args.get("max_age", "").strip()

    # Only returns public status participants (is_searchable = 1)
    query = """
        SELECT u.user_id, p.age, p.gender, p.location, p.eligibility_tags
        FROM users u
        JOIN participant_profiles p ON u.user_id = p.user_id
        WHERE u.role = 'participant'
          AND p.is_searchable = 1
    """
    params = []

    if keyword:
        query += " AND p.eligibility_tags LIKE ?"
        params.append(f"%{keyword}%")

    if location:
        query += " AND p.location LIKE ?"
        params.append(f"%{location}%")

    if min_age.isdigit():
        query += " AND p.age >= ?"
        params.append(int(min_age))

    if max_age.isdigit():
        query += " AND p.age <= ?"
        params.append(int(max_age))

    participants = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        "search_participants.html",
        participants=participants,
        filters={"keyword": keyword, "location": location, "min_age": min_age, "max_age": max_age}
    )

if __name__ == "__main__":
    app.run(debug=True)