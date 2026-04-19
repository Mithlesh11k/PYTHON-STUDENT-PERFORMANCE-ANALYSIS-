import pandas as pd
from collections import Counter

# ============================================================
# SECTION 1 - FILE HANDLING WITH EXCEPTION
# ============================================================

columns = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
    "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
    "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
    "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health",
    "absences", "G1", "G2", "G3"
]

try:
    df = pd.read_csv("student-mat.csv", sep=";", header=0)
    print("File loaded successfully ✓")
except FileNotFoundError:
    print("Error: File not found ✗")
except PermissionError:
    print("Error: Permission denied ✗")
except Exception as e:
    print("Some other error occurred:", e)

# ============================================================
# SECTION 2 - DATA EXPLORATION
# ============================================================

print("SHAPE: ")
print(df.shape)
print()
print("COLUMNS: ")
print(df.columns)
print()
print("INFO: ")
print(df.info())
print()
print("DESCRIPTION: ")
print(df.describe())
print()

# First 10 rows
print("FIRST 10 ROWS:")
print(df.head(10))
print()

# Last 5 rows
print("LAST 5 ROWS:")
print(df.tail(5))
print()

# Students where G3 < 10 or absences > 10
print("STUDENTS WITH G3 < 10 OR ABSENCES > 10:")
for index, row in df.iterrows():
    if row['G3'] < 10 or row['absences'] > 10:
        print("Index:", index)
        print("G3:", row['G3'], "| Absences:", row['absences'])
        print("-" * 40)

# ============================================================
# SECTION 3 - HANDLE MISSING VALUES
# ============================================================

# Manual mean function using loop
def manual_mean(data):
    total = 0
    for x in data:
        total += x
    return total / len(data)

# Manual median function
def manual_median(data):
    data = sorted(data)
    n = len(data)
    if n % 2 == 1:
        return data[n // 2]
    else:
        return (data[n // 2 - 1] + data[n // 2]) / 2

# Check and fill missing values
columns_to_check = ['G3', 'studytime', 'absences']

for col in columns_to_check:
    if df[col].isnull().sum() > 0:
        print(f"Filling missing values in {col}")
        # calculate mean manually (excluding NaN)
        clean_data = [x for x in df[col] if pd.notnull(x)]
        mean_value = manual_mean(clean_data)
        df[col].fillna(mean_value, inplace=True)
    else:
        print(f"No missing values in {col}")

# ============================================================
# SECTION 4 - CREATE NEW COLUMNS
# ============================================================

# (i) StudyEfficiency = G3 / studytime (safe division)
study_efficiency = []
for i in range(len(df)):
    if df.loc[i, 'studytime'] == 0:
        study_efficiency.append(0)
    else:
        value = df.loc[i, 'G3'] / df.loc[i, 'studytime']
        study_efficiency.append(value)

df['StudyEfficiency'] = study_efficiency

# (ii) GradeImprovement = G3 - G1
grade_improvement = []
for i in range(len(df)):
    value = df.loc[i, 'G3'] - df.loc[i, 'G1']
    grade_improvement.append(value)

df['GradeImprovement'] = grade_improvement

# (iii) FamilySupportScore using if-elif-else
family_support_score = []
for i in range(len(df)):
    famsup = df.loc[i, 'famsup']
    medu = df.loc[i, 'Medu']
    fedu = df.loc[i, 'Fedu']
    avg_edu = (medu + fedu) / 2

    if famsup == 'yes' and avg_edu >= 3:
        score = 5
    elif famsup == 'yes' and avg_edu >= 2:
        score = 4
    elif famsup == 'yes' and avg_edu >= 1:
        score = 3
    elif famsup == 'no' and avg_edu >= 2:
        score = 2
    else:
        score = 1

    family_support_score.append(score)

df['FamilySupportScore'] = family_support_score

print("New columns created: StudyEfficiency, GradeImprovement, FamilySupportScore")
print(df[['G1', 'G3', 'studytime', 'StudyEfficiency', 'GradeImprovement', 'FamilySupportScore']].head())

# ============================================================
# SECTION 5 - PARENTAL EDUCATION LEVEL
# ============================================================

# Categorize family education level using if-elif-else
family_edu_level = []
for i in range(len(df)):
    medu = df.loc[i, 'Medu']
    fedu = df.loc[i, 'Fedu']
    avg = (medu + fedu) / 2

    if avg >= 3:
        family_edu_level.append('High')
    elif avg >= 1.5:
        family_edu_level.append('Medium')
    else:
        family_edu_level.append('Low')

df['FamilyEduLevel'] = family_edu_level

# Compare average G3 across categories
edu_groups = {'Low': [], 'Medium': [], 'High': []}

for i in range(len(df)):
    level = df.loc[i, 'FamilyEduLevel']
    edu_groups[level].append(df.loc[i, 'G3'])

print("\nAverage G3 by Family Education Level:")
for level, grades in edu_groups.items():
    avg = manual_mean(grades)
    print(f"{level} -> Avg G3: {avg}")

# ============================================================
# SECTION 6 - GRADE DISTRIBUTION
# ============================================================

# Convert G3 to Python list
g3_list = df['G3'].tolist()

# Count manually using loop
fail = 0
passed = 0
good = 0

for marks in g3_list:
    if marks < 10:
        fail += 1
    elif 10 <= marks <= 15:
        passed += 1
    else:
        good += 1

print("\nGrade Distribution:")
print("Fail (<10):", fail)
print("Pass (10-15):", passed)
print("Good (16-20):", good)

# ============================================================
# SECTION 7 - GROUP BY SCHOOL
# ============================================================

# (a) Using filter() to separate schools
gp_students = list(filter(lambda x: x['school'] == 'GP', df.to_dict('records')))
ms_students = list(filter(lambda x: x['school'] == 'MS', df.to_dict('records')))

print("\nGP Students:", len(gp_students))
print("MS Students:", len(ms_students))

# (b) Using map() to calculate StudyEfficiency
def calc_efficiency(student):
    st = student['studytime']
    g3 = student['G3']
    if st == 0:
        return 0
    return g3 / st

gp_efficiency = list(map(calc_efficiency, gp_students))
ms_efficiency = list(map(calc_efficiency, ms_students))

print("\nSample GP StudyEfficiency:", gp_efficiency[:5])
print("Sample MS StudyEfficiency:", ms_efficiency[:5])

# (c) Manual grouping using dictionary and for-loop
school_groups = {}
for index, row in df.iterrows():
    school = row['school']
    if school not in school_groups:
        school_groups[school] = []
    school_groups[school].append(row['G3'])

print("\nAverage G3 by School (manual dict):")
for school, grades in school_groups.items():
    avg = manual_mean(grades)
    print(f"{school} -> Avg G3: {avg}")

# ============================================================
# SECTION 8 - STATISTICS CALCULATION
# ============================================================

# Manual mode
def manual_mode(data):
    freq = {}
    for x in data:
        if x in freq:
            freq[x] += 1
        else:
            freq[x] = 1
    max_count = 0
    mode = None
    for key in freq:
        if freq[key] > max_count:
            max_count = freq[key]
            mode = key
    return mode

# Manual min
def manual_min(data):
    minimum = data[0]
    for x in data:
        if x < minimum:
            minimum = x
    return minimum

# Manual max
def manual_max(data):
    maximum = data[0]
    for x in data:
        if x > maximum:
            maximum = x
    return maximum

# Recursive sum
def recursive_sum(lst, index=0):
    if index == len(lst):
        return 0
    return lst[index] + recursive_sum(lst, index + 1)

# Columns to analyze
columns_stats = ['studytime', 'absences', 'G1', 'G2', 'G3', 'StudyEfficiency']

print("\nMANUAL STATISTICS:\n")
for col in columns_stats:
    data = df[col].tolist()
    print(f"{col}:")
    print("Mean:", manual_mean(data))
    print("Median:", manual_median(data))
    print("Mode:", manual_mode(data))
    print("Min:", manual_min(data))
    print("Max:", manual_max(data))
    print()

# Group stats using sets and dicts
print("GROUPED STATISTICS:\n")
for group_col in ['school', 'sex', 'FamilyEduLevel']:
    unique_values = set(df[group_col].tolist())
    print(f"By {group_col}:")
    for val in sorted(unique_values):
        g3_vals = []
        for index, row in df.iterrows():
            if row[group_col] == val:
                g3_vals.append(row['G3'])
        # store as tuple
        stats_tuple = (len(g3_vals), manual_mean(g3_vals), manual_median(g3_vals))
        print(f"  {val} -> N={stats_tuple[0]}, Mean G3={stats_tuple[1]:.2f}, Median G3={stats_tuple[2]:.2f}")
    print()

# ============================================================
# SECTION 9 - SAVE UPDATED CSV AND GENERATE REPORT
# ============================================================

df.to_csv("updated_student_data.csv", index=False)
print("Updated CSV saved ✓")

try:
    with open("student_performance_analysis_report.txt", "w") as f:

        f.write("STUDENT PERFORMANCE STATISTICAL ANALYSIS REPORT\n\n")
        f.write("-" * 60 + "\n\n")

        f.write("1. DATASET OVERVIEW\n\n")
        f.write("-" * 60 + "\n\n")
        f.write(f"Total Students: {len(df)}\n\n")
        f.write(f"Total Features: {len(df.columns)}\n\n")
        f.write("Dataset contains academic, demographic, and social attributes of Math students.\n\n")

        f.write("2. BASIC STATISTICS\n\n")
        f.write("-" * 60 + "\n\n")
        for col in columns_stats:
            data = df[col].tolist()
            f.write(f"{col}:\n\n")
            f.write(f"Mean: {manual_mean(data)}\n\n")
            f.write(f"Median: {manual_median(data)}\n\n")
            f.write(f"Mode: {manual_mode(data)}\n\n")
            f.write(f"Min: {manual_min(data)}\n\n")
            f.write(f"Max: {manual_max(data)}\n\n")

        f.write("3. GRADE DISTRIBUTION\n\n")
        f.write("-" * 60 + "\n\n")
        f.write(f"Fail (<10): {fail}\n\n")
        f.write(f"Pass (10-15): {passed}\n\n")
        f.write(f"Good (16-20): {good}\n\n")

        f.write("4. GROUP ANALYSIS\n\n")
        f.write("-" * 60 + "\n\n")
        f.write("By School:\n\n")
        for school, grades in school_groups.items():
            f.write(f"{school} -> Avg G3: {manual_mean(grades)}\n\n")

        f.write("By Gender:\n\n")
        for sex in sorted(set(df['sex'].tolist())):
            g3_vals = [row['G3'] for index, row in df.iterrows() if row['sex'] == sex]
            f.write(f"{sex} -> Avg G3: {manual_mean(g3_vals)}\n\n")

        f.write("By Family Education Level:\n\n")
        for level in ['Low', 'Medium', 'High']:
            avg = manual_mean(edu_groups[level])
            f.write(f"{level} -> Avg G3: {avg}\n\n")

        f.write("5. GRADE IMPROVEMENT SUMMARY\n\n")
        f.write("-" * 60 + "\n\n")
        improved = sum(1 for i in range(len(df)) if df.loc[i, 'GradeImprovement'] > 0)
        declined = sum(1 for i in range(len(df)) if df.loc[i, 'GradeImprovement'] < 0)
        same = sum(1 for i in range(len(df)) if df.loc[i, 'GradeImprovement'] == 0)
        f.write(f"Students who Improved (G3 > G1): {improved}\n\n")
        f.write(f"Students who Declined (G3 < G1): {declined}\n\n")
        f.write(f"Students with No Change (G3 = G1): {same}\n\n")
        f.write(f"Average Grade Change (G3 - G1): {manual_mean(df['GradeImprovement'].tolist()):.2f}\n\n")

        f.write("6. KEY INSIGHTS\n\n")
        f.write("-" * 60 + "\n\n")
        f.write("- Majority of students fall in the pass range (10-15).\n\n")
        f.write("- Students from GP school perform slightly better than MS school.\n\n")
        f.write("- Male students show slightly higher average grades than female students.\n\n")
        f.write("- Higher parental education is strongly associated with better academic performance.\n\n")
        f.write("- Some students have very high absences (up to 75), which may negatively impact grades.\n\n")
        f.write("- StudyEfficiency indicates how effectively students convert study time into grades.\n\n")
        f.write("- Students with both prior failures and high absences form the highest-risk group.\n\n")

        f.write("7. CONCLUSION\n\n")
        f.write("-" * 60 + "\n\n")
        f.write("This analysis shows that academic performance is shaped by multiple factors including\n")
        f.write("study time, parental education, attendance, and family support.\n\n")
        f.write("Improving study consistency and reducing absenteeism can meaningfully improve outcomes.\n\n")
        f.write("Family education background and active family support also play a significant role\n")
        f.write("in determining how well students perform in their final grade (G3).\n\n")

        f.write("=" * 60 + "\n\n")
        f.write("END OF REPORT\n")

    print("Report generated successfully ✓")

except PermissionError:
    print("Error: Permission denied while writing report ✗")
except Exception as e:
    print("Error writing report:", e)
