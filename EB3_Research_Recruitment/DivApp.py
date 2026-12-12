from flask import Flask, render_template, request
import random
app = Flask(__name__)

Records = [
    {"age": "55-64", "Gender": "Female", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Female", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Female", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Female", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Female", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Male", "Ethnicity": "White", "Location":"Tyneside"},
    {"age": "55-64", "Gender": "Male", "Ethnicity": "White", "Location": "Tyneside"},
    {"age": "55-64", "Gender": "Male", "Ethnicity": "White", "Location": "Tyneside"},
]
# for i in range(30):
#     Records.append({"age":random.choice(["50-54","55-64","65-74","75+"]),
#                     "Gender":random.choice(["Male","Female","Non-binary","Prefer not to say"]),
#                     "Ethnicity": random.choice(["White","Asian","Black","Mixed","Other"]),
#                     "Location":random.choice(["Newcastle","Gateshead","Tyneside","Sunderland"])})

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
        Locationsetpct.append([i,int((Location.count(i)/len(Location))*100)])


    return [Agesetpct, Gendersetpct, Ethnicitysetpct, Locationsetpct]
Breakdown = GenerateBreakdown(Records)
@app.route("/")
@app.route("/diversity")
def diversity():
    return render_template("diversity.html",
                           Rec=Breakdown)
app.run()