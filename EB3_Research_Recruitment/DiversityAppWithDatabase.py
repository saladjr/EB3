from flask import Flask, render_template, request
import random
import os
import sqlite3
app = Flask(__name__)


DB_PATH = os.path.join("instance", "recruitment.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_age_bracket(age):
    """Converts an exact integer age from the DB into a chart bracket."""
    if age < 50:
        return "Under 50"
    elif age <= 54:
        return "50-54"
    elif age <= 64:
        return "55-64"
    elif age <= 74:
        return "65-74"
    return "75+"

def get_diversity_records():
    """Queries searchable participants and formats them into the Records list."""
    conn = get_db()
    rows = conn.execute("""
        SELECT p.*
        FROM users u
        JOIN participant_profiles p ON u.user_id = p.user_id
        WHERE u.role = 'participant'
          AND p.is_searchable = 1
    """).fetchall()
    conn.close()

    records = []
    for row in rows:
        # Safely read 'ethnicity' if the column exists; otherwise default to 'Other'
        ethnicity = row["ethnicity"] if "ethnicity" in row.keys() and row["ethnicity"] else "Other"

        records.append({
            "age": get_age_bracket(row["age"]),
            "Gender": row["gender"] or "Prefer not to say",
            "Ethnicity": ethnicity,
            "Location": row["location"] or "Other",
        })
        print(records)

    return records

Records = get_diversity_records()
def GenerateBreakdown(Records):
    AgeBracket=[]
    Gender=[]
    Ethnicity=[]
    Location=[]

    for i in Records:
        AgeBracket.append(i["age"])
        Gender.append(i["Gender"])
        Ethnicity.append(i["Ethnicity"])
        Location.append(i["Location"])
    print(Ethnicity)

    AgeSet=["50-54","55-64","65-74","75+"]
    GenderSet=["Male","Female","Non-binary","Prefer not to say"]
    EthnicitySet=["White","Asian","Black","Mixed","Other"]
    LocationSet=["Newcastle","Gateshead","Tyneside","Sunderland"]
    Gendersetpct=[]
    Agesetpct = []
    Ethnicitysetpct=[]
    Locationsetpct=[]
    for i in AgeSet:
        agecount = AgeBracket.count(i)
        if agecount <5:
            agecount=0
        Agesetpct.append([i,int((agecount / len(AgeBracket))*100)])
    for i in GenderSet:
        Gendercount =Gender.count(i)
        if Gendercount <5:
            Gendercount = 0
        Gendersetpct.append([i,int((Gendercount/len(Gender))*100)])
    for i in EthnicitySet:
        EthnicityCount = Ethnicity.count(i)
        if EthnicityCount<5:
            EthnicityCount = 0
        Ethnicitysetpct.append([i,int((EthnicityCount/len(Ethnicity))*100)])
    for i in LocationSet:
        LocationCount = Location.count(i)
        if LocationCount <5:
            LocationCount = 0
        Locationsetpct.append([i,int((LocationCount/len(Location))*100)])


    return [Agesetpct, Gendersetpct, Ethnicitysetpct, Locationsetpct]
Breakdown = GenerateBreakdown(Records)
@app.route("/")
@app.route("/diversity")
def diversity():
    return render_template("diversity.html",
                           Rec=Breakdown)
app.run()