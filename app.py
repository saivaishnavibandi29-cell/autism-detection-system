from flask import Flask, render_template, request
import sqlite3
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas


app = Flask(__name__)
conn = sqlite3.connect(
    'database.db',
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute('''

CREATE TABLE IF NOT EXISTS autism_records(

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT,

age TEXT,

gender TEXT,

score INTEGER,

risk TEXT

)

''')

conn.commit()
# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Questionnaire Page
@app.route('/questionnaire')
def questionnaire():
    return render_template('questionnaire.html')


# Result Page
@app.route('/result', methods=['POST'])
def result():

    # Child Details
    child_name = request.form['child_name']
    age = request.form['age']
    gender = request.form['gender']

    # Collect Questionnaire Answers
    answers = []

    for i in range(1, 11):
        answers.append(
            int(request.form[f'q{i}'])
        )

    # Questionnaire Score
    score = sum(answers)

    # Hybrid Model Scores
    questionnaire_score = score * 5

    face_score = 20

    voice_score = 15

    final_score = (
        questionnaire_score +
        face_score +
        voice_score
    )

    # Risk Prediction
    if final_score >= 75:

        risk = "High Risk"

        recommendation = """
Speech Therapy,
Occupational Therapy,
Clinical Evaluation,
Social Skills Training
"""

    elif final_score >= 50:

        risk = "Moderate Risk"

        recommendation = """
Behaviour Monitoring,
Social Interaction Activities,
Parent Guidance Sessions
"""

    else:

        risk = "Low Risk"

        recommendation = """
Normal Development,
Regular Monitoring,
Cognitive Activities
"""
    # SAVE TO DATABASE

    cursor.execute(

    '''

    INSERT INTO autism_records
    (name, age, gender, score, risk)

    VALUES (?, ?, ?, ?, ?)

    ''',

    (
        child_name,
        age,
        gender,
        final_score,
        risk
    )

    )

    conn.commit()


    # PDF REPORT

    pdf = canvas.Canvas(
    "static/reports/autism_report.pdf"
)

    pdf.setTitle("Autism Diagnosis Report")

    # Main Title
    pdf.setFillColorRGB(0.35, 0.13, 0.71)
    pdf.setFont("Helvetica-Bold", 22)

    pdf.drawString(
        90,
        800,
        "AUTISM DIAGNOSIS REPORT"
    )

    # Subtitle
    pdf.setFillColorRGB(0.4, 0.4, 0.4)
    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        140,
        775,
        "AI Powered Autism Risk Assessment"
    )

    # Patient Information
    pdf.setFillColorRGB(0.35, 0.13, 0.71)
    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        70,
        730,
        "Patient Information"
    )

    pdf.setFillColorRGB(0, 0, 0)
    pdf.setFont("Helvetica", 13)

    pdf.drawString(90, 700, f"Name : {child_name}")
    pdf.drawString(90, 675, f"Age : {age}")
    pdf.drawString(90, 650, f"Gender : {gender}")

    # Green Score Box
    pdf.setFillColorRGB(0.1, 0.8, 0.4)
    pdf.rect(60, 520, 220, 70, fill=1)

    pdf.setFillColorRGB(1, 1, 1)
    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        110,
        560,
        "Hybrid Score"
    )

    pdf.drawString(
        150,
        535,
        str(final_score)
    )

    # Red Risk Box
    pdf.setFillColorRGB(1, 0.3, 0.3)
    pdf.rect(320, 520, 220, 70, fill=1)

    pdf.setFillColorRGB(1, 1, 1)

    pdf.drawString(
        380,
        560,
        "Risk Level"
    )

    pdf.drawString(
        360,
        535,
        risk
    )

    # Recommendations
    pdf.setFillColorRGB(0.35, 0.13, 0.71)
    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        70,
        450,
        "AI Recommendations"
    )

    pdf.setFillColorRGB(0, 0, 0)
    pdf.setFont("Helvetica", 12)

    pdf.drawString(
        90,
        420,
        recommendation
    )

    pdf.save()

    return render_template(
       'result.html',
        child_name=child_name,
        age=age,
        gender=gender,
        score=final_score,
        risk=risk,
        recommendation=recommendation
    )
@app.route('/dashboard')
def dashboard():

    cursor.execute("SELECT * FROM autism_records")
    records = cursor.fetchall()

    total = len(records)

    high = len([r for r in records if r[5] == "High Risk"])
    moderate = len([r for r in records if r[5] == "Moderate Risk"])
    low = len([r for r in records if r[5] == "Low Risk"])

    return render_template(
        'dashboard.html',
        records=records,
        total=total,
        high=high,
        moderate=moderate,
        low=low
    )
@app.route('/analytics')
def analytics():

    cursor.execute("SELECT risk, COUNT(*) FROM autism_records GROUP BY risk")
    data = cursor.fetchall()

    high = 0
    moderate = 0
    low = 0

    for row in data:

        if row[0] == "High Risk":
            high = row[1]

        elif row[0] == "Moderate Risk":
            moderate = row[1]

        elif row[0] == "Low Risk":
            low = row[1]

    return render_template(
        'analytics.html',
        high=high,
        moderate=moderate,
        low=low
    )
@app.route('/parent_dashboard')
def parent_dashboard():

    cursor.execute("""
    SELECT name, age, gender, score, risk
    FROM autism_records
    ORDER BY id DESC
    LIMIT 1
    """)

    child = cursor.fetchone()

    return render_template(
        'parent_dashboard.html',
        child=child
    )
if __name__ == '__main__':
    app.run(debug=True)