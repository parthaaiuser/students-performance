from flask import Flask, render_template, request, redirect, session, url_for
import pickle
import numpy as np
import pandas as pd
from datetime import datetime
import os
import csv

app = Flask(__name__)
app.secret_key = 'super_secret_key'

# Load Model
grade_model = None
if os.path.exists('grade_model.pkl'):
    grade_model = pickle.load(open('grade_model.pkl', 'rb'))

# --- 1. NEW LOGIN CREDENTIALS ---
users = {
    'principal@school.com': {'pass': 'admin123', 'role': 'principal', 'name': 'Principal Skinner'},
    'teacher@school.com': {'pass': 'teach123', 'role': 'teacher', 'name': 'Mrs. Krabappel'},
    'student@school.com': {'pass': 'stud123', 'role': 'student', 'name': 'Bart Simpson'}
}


@app.route('/')
def login_page():
    return render_template('login.html', error=None)


@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    if email in users and users[email]['pass'] == password:
        session['user_name'] = users[email]['name']
        session['user_role'] = users[email]['role']
        # Clear history on new login
        session.pop('history', None)
        return redirect(url_for('dashboard'))

    return render_template('login.html', error="Invalid credentials")


@app.route('/dashboard')
def dashboard():
    if 'user_role' not in session: return redirect(url_for('login_page'))

    role = session['user_role']
    stats = {}

    # PRINCIPAL: Load School Stats
    if role == 'principal':
        if os.path.exists('student_data.csv'):
            df = pd.read_csv('student_data.csv')
            stats = {
                'total': len(df),
                'avg_grade': round(df['Final_Grade'].mean(), 1),
                'at_risk': int(df['Dropout_Risk'].sum())
            }

    return render_template('dashboard.html',
                           role=role,
                           name=session['user_name'],
                           stats=stats,
                           history=session.get('history', []),
                           prediction=session.get('last_prediction', None),
                           success_msg=session.get('success_msg', None))


# --- STUDENT FEATURE: Predict Performance ---
@app.route('/predict', methods=['POST'])
def predict():
    if not grade_model: return "Error: Model not loaded."

    # Get Inputs
    inputs = {
        'study': float(request.form['study']),
        'attendance': float(request.form['attendance']),
        'prev_marks': float(request.form['prev_marks']),
        'sleep': float(request.form['sleep']),
        'assignments': float(request.form['assignments'])
    }

    # Predict
    features = np.array([[
        inputs['study'], inputs['attendance'], inputs['prev_marks'], inputs['sleep'], inputs['assignments']
    ]])
    grade = round(grade_model.predict(features)[0], 2)

    # Risk Logic (3 Levels)
    if grade >= 80:
        risk_label = "Low Risk"
        risk_color = "text-green-700 bg-green-100 border border-green-200"
    elif grade >= 60:
        risk_label = "Medium Risk"
        risk_color = "text-yellow-700 bg-yellow-100 border border-yellow-200"
    else:
        risk_label = "High Risk"
        risk_color = "text-red-700 bg-red-100 border border-red-200"

    # Save result to session for display
    session['last_prediction'] = {
        'grade': grade,
        'risk': risk_label,
        'risk_color': risk_color
    }
    # Clear any old success messages
    session['success_msg'] = None

    return redirect(url_for('dashboard'))


# --- TEACHER FEATURE: Update Dataset ---
@app.route('/add_data', methods=['POST'])
def add_data():
    if session['user_role'] != 'teacher': return redirect(url_for('dashboard'))

    # Get Data from Form
    new_row = [
        1000 + pd.read_csv('student_data.csv').shape[0],  # Generate ID
        float(request.form['study']),
        float(request.form['attendance']),
        float(request.form['prev_marks']),
        float(request.form['assignments']),  # csv order might differ, mapping below
        float(request.form['sleep'])
    ]

    # Calculate Grade & Risk for the CSV (Simple Logic)
    final_grade = (new_row[1] * 2.0 + new_row[2] * 0.2 + new_row[3] * 0.4 + new_row[5] * 1.5 + new_row[4] * 1.0)
    final_grade = min(100, final_grade)
    dropout_risk = 1 if final_grade < 40 else 0

    # Append to CSV
    with open('student_data.csv', 'a', newline='') as file:
        writer = csv.writer(file)
        # Order: ID, Study, Att, Prev, Assignments, Final, Risk, Sleep (Match your csv header)
        # Assuming header: Student_ID, Study_Hours, Attendance_Pct, Prev_Marks, Assignments_Done, Final_Grade, Dropout_Risk, Sleep_Hours
        # Re-ordering to match standard structure:
        writer.writerow([
            new_row[0], new_row[1], new_row[2], new_row[3], new_row[5], new_row[4], final_grade, dropout_risk
        ])

    session['success_msg'] = "✅ Student Record Added to Database Successfully!"
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))


if __name__ == "__main__":
    app.run(debug=True)