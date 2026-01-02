import pandas as pd
import numpy as np
import random

# Generate 1000 Students
num_students = 1000

data = {
    'Student_ID': np.arange(1001, 1001 + num_students),
    'Study_Hours': [random.uniform(1, 10) for _ in range(num_students)],
    'Attendance_Pct': [random.randint(40, 100) for _ in range(num_students)],
    'Prev_Marks': [random.randint(30, 99) for _ in range(num_students)],
    'Sleep_Hours': [random.uniform(4, 9) for _ in range(num_students)],  # NEW FIELD
    'Assignments_Done': [random.randint(0, 10) for _ in range(num_students)]
}

df = pd.DataFrame(data)

# Logic for Final Grade
df['Final_Grade'] = (
    (df['Study_Hours'] * 2.0) +
    (df['Attendance_Pct'] * 0.2) +
    (df['Prev_Marks'] * 0.4) +
    (df['Sleep_Hours'] * 1.5) +   # Sleep helps grades!
    (df['Assignments_Done'] * 1.0)
) + np.random.normal(0, 2, num_students)

df['Final_Grade'] = df['Final_Grade'].clip(0, 100)

# Logic for Risk (If Grade < 40)
df['Dropout_Risk'] = np.where(df['Final_Grade'] < 40, 1, 0)

df.to_csv('student_data.csv', index=False)
print("✅ New Dataset with Sleep Hours Created!")