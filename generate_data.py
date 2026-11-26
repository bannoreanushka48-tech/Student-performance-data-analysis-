"""Generate a synthetic student dataset (students.csv) with some missing values."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 120

first = ["Aarav", "Diya", "Rohan", "Isha", "Kabir", "Meera", "Arjun", "Sneha", "Vivaan", "Anaya",
         "Aditya", "Priya", "Karan", "Riya", "Neil", "Tara", "Dev", "Nisha", "Yash", "Pooja"]
last = ["Sharma", "Patil", "Mehta", "Kulkarni", "Singh", "Iyer", "Joshi", "Desai", "Nair", "Verma"]

names = [f"{rng.choice(first)} {rng.choice(last)}" for _ in range(N)]
df = pd.DataFrame({
    "student_id": [f"S{1000 + i}" for i in range(N)],
    "name": names,
    "gender": rng.choice(["Male", "Female"], N),
    "class_section": rng.choice(["A", "B", "C"], N),
})

# Study habits drive scores a little so insights are meaningful
study_hours = np.clip(rng.normal(3, 1.2, N), 0, 8).round(1)
attendance = np.clip(rng.normal(85, 10, N), 40, 100).round(1)
base = 35 + study_hours * 6 + (attendance - 70) * 0.3

for subject, offset in [("math", -3), ("science", 0), ("english", 4), ("history", 2), ("computer", 5)]:
    df[subject] = np.clip(base + offset + rng.normal(0, 8, N), 0, 100).round(1)

df["study_hours"] = study_hours
df["attendance_pct"] = attendance

# Inject missing values (~4%) into numeric columns
for col in ["math", "science", "english", "history", "computer", "study_hours", "attendance_pct"]:
    idx = rng.choice(N, size=rng.integers(3, 7), replace=False)
    df.loc[idx, col] = np.nan

df.to_csv("students.csv", index=False)
print(f"Wrote students.csv with {len(df)} rows")
