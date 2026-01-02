import pandas as pd
import pickle
from sklearn.linear_model import LinearRegression, LogisticRegression

# 1. Load Data
try:
    df = pd.read_csv('student_data.csv')
except FileNotFoundError:
    print("❌ Error: Run generate_data.py first!")
    exit()

# We now have 5 Inputs
X = df[['Study_Hours', 'Attendance_Pct', 'Prev_Marks', 'Sleep_Hours', 'Assignments_Done']]
y_grade = df['Final_Grade']
y_risk = df['Dropout_Risk']

# 2. Train Models
reg_model = LinearRegression()
reg_model.fit(X, y_grade)

class_model = LogisticRegression()
class_model.fit(X, y_risk)

# 3. Save Models
pickle.dump(reg_model, open('grade_model.pkl', 'wb'))
pickle.dump(class_model, open('risk_model.pkl', 'wb'))

print("✅ AI Retrained with Sleep Hours Support!")