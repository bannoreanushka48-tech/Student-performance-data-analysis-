# Student Academic Performance Analyzer

A Python application that loads student marks from a CSV file and uses **NumPy**, **Pandas** and **Matplotlib** to compute averages, assign grades, detect missing values, draw charts and summarize findings.

## Features
- Load any student CSV (default: `students.csv`)
- Detect and report missing values, then fill them with column medians
- Per-student average, total, grade (F to A+) and class rank
- Insights: strongest/weakest subject, pass rate, top 5 students, at-risk students, section and gender comparison, correlation of study hours and attendance with performance
- Charts saved to `output/`:
  - Average score by subject
  - Grade distribution
  - Histogram of student averages
  - Study hours vs average (with trend line)
  - Missing values by column

## Project structure
```
generate_data.py   # creates a synthetic students.csv (with missing values)
analyze.py         # main analysis script
requirements.txt
output/            # generated charts, summary.txt, students_with_grades.csv
```

## How to run
```bash
pip install -r requirements.txt
python generate_data.py      # optional: skip if you have your own CSV
python analyze.py            # or: python analyze.py your_data.csv
```

Works in VS Code or Google Colab (upload the files, then run `!python analyze.py`).

## CSV format
Required columns: `math, science, english, history, computer`.
Optional: `student_id, name, gender, class_section, study_hours, attendance_pct`.
To use different subjects, edit the `SUBJECTS` list at the top of `analyze.py`.

## Grading scale (based on average)
| Average | Grade |
|---------|-------|
| 90+ | A+ |
| 80-89 | A |
| 70-79 | B+ |
| 60-69 | B |
| 50-59 | C |
| 40-49 | D |
| < 40 | F |
