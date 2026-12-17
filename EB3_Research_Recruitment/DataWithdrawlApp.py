import os
import sqlite3
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

DB_PATH = os.path.join("instance", "recruitment.db")

WITHDRAWAL_REASONS = [
    "Prefer not to say",
    "I no longer have enough time",
    "Schedule conflicts with upcoming sessions",
    "The study was different from what I expected",
    "Technical difficulties",
    "Other",
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def get_current_user_id():
    # Hardcoded to participant user_id=2 (p1@example.com) for local testing
    return 2


@app.route("/", methods=["GET"])
@app.route("/privacy-and-data", methods=["GET"])
def privacy_and_data():
    user_id = get_current_user_id()
    conn = get_db()

    profile = conn.execute(
        """
        SELECT u.user_id, u.email, p.profile_id, p.is_searchable
        FROM users u
        JOIN participant_profiles p ON u.user_id = p.user_id
        WHERE u.user_id = ?
        """,
        (user_id,),
    ).fetchone()

    # Fetch only studies where status is 'participating'
    rows = conn.execute(
        """
        SELECT
            s.study_id,
            s.title,
            s.payment_per_session,
            s.currency_symbol,
            sp.completed_sessions,
            sp.remaining_sessions
        FROM study_participants sp
        JOIN studies s ON sp.study_id = s.study_id
        WHERE sp.user_id = ? AND sp.status = 'participating'
        ORDER BY s.study_id ASC
        """,
        (user_id,),
    ).fetchall()

    # Build status banner from URL query parameters instead of session flash messages
    banner = None
    error_code = request.args.get("error")
    withdrawn_id = request.args.get("withdrawn_id")

    if error_code == "invalid_study":
        banner = {"category": "error", "text": "Invalid study selection."}
    elif error_code == "missing_choice":
        banner = {
            "category": "error",
            "text": "Please choose what should happen to your data before withdrawing.",
        }
    elif error_code == "not_found":
        banner = {
            "category": "error",
            "text": "Active enrollment for that study was not found.",
        }
    elif withdrawn_id and withdrawn_id.isdigit():
        withdrawn_row = conn.execute(
            """
            SELECT s.title, sp.data_choice
            FROM study_participants sp
            JOIN studies s ON sp.study_id = s.study_id
            WHERE sp.user_id = ? AND sp.study_id = ? AND sp.status = 'left'
            """,
            (user_id, int(withdrawn_id)),
        ).fetchone()

        if withdrawn_row:
            data_action_label = (
                "kept your previously collected data"
                if withdrawn_row["data_choice"] == "keep"
                else "scheduled your study data for deletion"
            )
            banner = {
                "category": "success",
                "text": (
                    f"You have withdrawn from '{withdrawn_row['title']}'. "
                    f"We have cancelled your remaining sessions and {data_action_label}."
                ),
            }

    conn.close()

    user_data = {
        "anonymous_id": f"P-{4827 + profile['user_id']}" if profile else "P-0000",
        "privacy_settings": {
            "show_age_range": bool(profile["is_searchable"]) if profile else True,
            "show_general_area": bool(profile["is_searchable"]) if profile else True,
            "share_contact_on_accept": False,
        },
    }

    studies = []
    for row in rows:
        total_earned = row["completed_sessions"] * row["payment_per_session"]
        formatted_earned = (
            f"{row['currency_symbol']}{int(total_earned)}"
            if total_earned.is_integer()
            else f"{row['currency_symbol']}{total_earned:.2f}"
        )
        studies.append({
            "id": str(row["study_id"]),
            "title": row["title"],
            "remaining_sessions": row["remaining_sessions"],
            "completed_sessions": row["completed_sessions"],
            "earned_amount": formatted_earned,
        })

    selected_study_id = request.args.get("study_id")
    if not selected_study_id and studies:
        selected_study_id = studies[0]["id"]

    return render_template(
        "PrivacyAndDataWithdrawal.html",
        user=user_data,
        studies=studies,
        selected_study_id=selected_study_id,
        reasons=WITHDRAWAL_REASONS,
        banner=banner,
    )


@app.route("/withdraw", methods=["POST"])
def withdraw_study():
    user_id = get_current_user_id()
    study_id = request.form.get("study_id", "").strip()
    data_choice = request.form.get("data_choice", "").strip()
    reason = request.form.get("reason", "Prefer not to say").strip()

    if not study_id.isdigit():
        return redirect(url_for("privacy_and_data", error="invalid_study"))

    if data_choice not in ("keep", "delete"):
        return redirect(
            url_for("privacy_and_data", study_id=study_id, error="missing_choice")
        )

    conn = get_db()
    enrollment = conn.execute(
        """
        SELECT enrollment_id
        FROM study_participants
        WHERE user_id = ? AND study_id = ? AND status = 'participating'
        """,
        (user_id, int(study_id)),
    ).fetchone()

    if not enrollment:
        conn.close()
        return redirect(url_for("privacy_and_data", error="not_found"))

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    conn.execute(
        """
        UPDATE study_participants
        SET status = 'left',
            remaining_sessions = 0,
            data_choice = ?,
            withdrawal_reason = ?,
            withdrawn_at = ?
        WHERE enrollment_id = ?
        """,
        (data_choice, reason, now_iso, enrollment["enrollment_id"]),
    )
    conn.commit()
    conn.close()

    return redirect(url_for("privacy_and_data", withdrawn_id=study_id))


if __name__ == "__main__":
    app.run(debug=True)