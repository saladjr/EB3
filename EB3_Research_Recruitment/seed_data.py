import os
import sqlite3

os.makedirs("instance", exist_ok=True)
DB_PATH = os.path.join("instance", "recruitment.db")

def seed():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    cursor.executescript("""
        DROP TABLE IF EXISTS participant_profiles;
        DROP TABLE IF EXISTS users;

        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'researcher', 'participant')),
            is_verified INTEGER DEFAULT 0
        );

        CREATE TABLE participant_profiles (
            profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            ethnicity TEXT,
            location TEXT,
            eligibility_tags TEXT,
            is_searchable INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
    """)

    # Inserting users
    users = [
        (1, "dr.smith@newcastle.ac.uk", "researcher", 1),
        (2, "p1@example.com", "participant", 1),
        (3, "p2@example.com", "participant", 1),
        (4, "p3@example.com", "participant", 1),
        (5, "p4@example.com", "participant", 1),
        (6, "p5@example.com", "participant", 1),
        (7, "p6@example.com", "participant", 1),
        (8, "p7@example.com", "participant", 1),
        (9, "p8@example.com", "participant", 1),
        (10, "p9@example.com", "participant", 1),
        (11, "p10@example.com", "participant", 1),
        (12, "p11@example.com", "participant", 1),
        (13, "p12@example.com", "participant", 1),
        (14, "p13@example.com", "participant", 1),
        (15, "p14@example.com", "participant", 1),
        (16, "p15@example.com", "participant", 1),
        (17, "p16@example.com", "participant", 1),
        (18, "p17@example.com", "participant", 1),
        (19, "p18@example.com", "participant", 1),
        (20, "p19@example.com", "participant", 1),
        (21, "p20@example.com", "participant", 1),
    ]
    cursor.executemany("INSERT INTO users (user_id, email, role, is_verified) VALUES (?, ?, ?, ?);", users)

    # Inserting participant profiles
    profiles = [
        (2, 56, "Female", "White", "Newcastle", "over-50, non-smoker, english-fluent", 1),
        (3, 61, "Female", "White", "Newcastle", "over-50, glasses-wearer, english-fluent", 1),
        (4, 58, "Female", "White", "Newcastle", "over-50, non-smoker, right-handed", 1),
        (5, 63, "Female", "White", "Newcastle", "over-50, mild-hearing-loss, english-fluent", 1),
        (6, 55, "Male", "White", "Newcastle", "over-50, non-smoker, english-fluent", 1),
        (7, 60, "Male", "Asian", "Newcastle", "over-50, bilingual, non-smoker", 1),
        (8, 64, "Female", "Asian", "Newcastle", "over-50, english-fluent, right-handed", 1),
        (9, 66, "Female", "White", "Newcastle", "over-60, non-smoker, english-fluent", 1),
        (10, 68, "Female", "White", "Gateshead", "over-60, glasses-wearer, english-fluent", 1),
        (11, 71, "Male", "White", "Gateshead", "over-60, non-smoker, retired", 1),
        (12, 69, "Male", "White", "Gateshead", "over-60, mild-hearing-loss, non-smoker", 1),
        (13, 73, "Female", "Black", "Gateshead", "over-60, non-smoker, english-fluent", 1),
        (14, 67, "Male", "Mixed", "Gateshead", "over-60, right-handed, english-fluent", 1),
        (15, 51, "Female", "White", "N. Tyneside", "over-50, non-smoker, right-handed", 1),
        (16, 53, "Non-binary", "Asian", "N. Tyneside", "over-50, english-fluent, non-smoker", 1),
        (17, 54, "Prefer not to say", "White", "N. Tyneside", "over-50, glasses-wearer", 1),
        (18, 76, "Female", "White", "Sunderland", "over-75, non-smoker, home-visit-preferred", 1),
        (19, 79, "Male", "Other", "Sunderland", "over-75, mild-hearing-loss, english-fluent", 1),
        (20, 70, "Male", "White", "Newcastle", "over-60, non-smoker, hidden-profile", 0),
        (21, 59, "Female", "Black", "Gateshead", "over-50, non-smoker, hidden-profile", 0),
    ]
    cursor.executemany("""
        INSERT INTO participant_profiles (user_id, age, gender,ethnicity, location, eligibility_tags, is_searchable)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    """, profiles)

    conn.commit()
    conn.close()
    print("Database seeded successfully at instance/recruitment.db")

if __name__ == "__main__":
    seed()
    