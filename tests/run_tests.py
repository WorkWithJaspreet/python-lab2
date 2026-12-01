"""
Runs the 20 test cases from the requirements document and writes tests/test_log.md
Run from the project folder:  python tests/run_tests.py
"""
import io
import os
import sys
from contextlib import redirect_stdout
from datetime import date

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main as m

results = []


def record(tc, module, inp, expected, func):
    """Run func() -> (passed, actual_text). Never crash the test run."""
    try:
        ok, actual = func()
    except Exception as e:
        ok, actual = False, f"Exception: {e}"
    results.append((tc, module, inp, expected, actual, "Pass" if ok else "Fail"))


def sample_df():
    return pd.DataFrame(m.sample_students())


STUD_NUM = list(m.SUBJECTS) + ["attendance_pct"]
STUD_TXT = ["name", "department", "gender", "city"]


def run_clean(df, strategy="median"):
    return m.clean_data(df, "student_id", STUD_NUM, STUD_TXT, num_strategy=strategy,
                        valid_ranges={c: (0, 100) for c in m.SUBJECTS}, upper_cols=["department"])


def graded(df):
    c, _ = run_clean(df)
    return m.assign_grades(c)


def tc01():
    buf = io.StringIO()
    df = m.load_csv("data/students_dirty.csv")
    with redirect_stdout(buf):
        m.show_overview(df, "Students")
    return df is not None and "Shape" in buf.getvalue(), f"loaded shape {df.shape}"


def tc02():
    buf = io.StringIO()
    with redirect_stdout(buf):
        df = m.load_csv("data/wrong_path.csv")
    return df is None and "File not found" in buf.getvalue(), buf.getvalue().strip()


def tc03():
    buf = io.StringIO()
    with redirect_stdout(buf):
        df = m.load_csv("data/empty.csv")
    return df is None and "File is empty" in buf.getvalue(), buf.getvalue().strip()


def tc04():
    base = sample_df().drop_duplicates(subset="student_id").iloc[:18].copy()
    df = pd.concat([base, base.iloc[[0, 1]]])
    c, log = run_clean(df)
    return len(df) == 20 and len(c) == 18, f"{len(df)} rows -> {len(c)} rows"


def tc05():
    df = sample_df().iloc[:10].drop_duplicates().copy()
    df.loc[df.index[0:3], "maths"] = np.nan
    med = df["maths"].median()
    c, log = run_clean(df)
    ok = c["maths"].isna().sum() == 0 and log["filled_numeric"] >= 3
    return ok, f"NaN left: {c['maths'].isna().sum()}, filled: {log['filled_numeric']}, median used: {med}"


def tc06():
    df = sample_df().iloc[:5].copy()
    df.loc[df.index[0], "maths"] = 105
    c, log = run_clean(df)
    return log["invalid_flagged"] == 1 and c["maths"].max() <= 100, \
        f"flagged: {log['invalid_flagged']}, max maths after: {c['maths'].max()}"


def tc07():
    recs = [{"department": d} for d in ["CSE", "ECE", "CSE", "MECH", "ECE", "CSE"]]
    s = m.unique_values(recs, "department")
    return s == {"CSE", "ECE", "MECH"}, str(s)


def tc08():
    depts = ["CSE", "ECE", "CSE", "MECH", "ECE", "CSE"]
    d = m.count_frequency(depts)
    return d == {"CSE": 3, "ECE": 2, "MECH": 1}, str(d)


def tc09():
    df = graded(sample_df())
    buf = io.StringIO()
    with redirect_stdout(buf):
        r = m.filter_data(df, df["maths"] > 80, "maths > 80")
    return bool((r["maths"] > 80).all()) and len(r) > 0, f"{len(r)} rows, min maths = {r['maths'].min()}"


def tc10():
    df = graded(sample_df())
    buf = io.StringIO()
    with redirect_stdout(buf):
        m.filter_data(df, df["maths"] > 200, "maths > 200")
    return "No matching records" in buf.getvalue(), "printed: No matching records"


def tc11():
    df = graded(sample_df())
    s = m.sort_data(df, "total", False)
    return s.iloc[0]["total"] == df["total"].max(), f"first row total = {s.iloc[0]['total']}"


def tc12():
    df = graded(sample_df())
    s = m.sort_data(df, ["department", "total"], [True, False])
    ok = all(g["total"].is_monotonic_decreasing for _, g in s.groupby("department"))
    ok = ok and s["department"].is_monotonic_increasing
    return ok, "departments A-Z, totals high to low inside each"


def tc13():
    df = graded(sample_df())
    g = m.group_summary(df, "department")
    return g["students"].sum() == len(df), f"group counts sum = {g['students'].sum()}, rows = {len(df)}"


def tc14():
    df = graded(sample_df())
    p = df["department"].value_counts(normalize=True) * 100
    return abs(p.sum() - 100) < 1e-9, f"sum of percentages = {p.sum():.2f}"


def tc15():
    marks = np.array([[80, 70, 60], [90, 85, 75]])
    rs, cm = marks.sum(axis=1), marks.mean(axis=0)
    ok = list(rs) == [210, 250] and list(cm) == [85.0, 77.5, 67.5]
    return ok, f"row sums {rs.tolist()}, column means {cm.tolist()}"


def tc16():
    marks = np.array([[80, 30, 60], [34, 85, 75]])
    f = marks[marks < 35]
    return list(f) == [30, 34], f"failing scores: {f.tolist()}"


def tc17():
    marks = np.array([[98, 70, 100], [90, 85, 96]])
    c = np.clip(marks + 5, 0, 100)
    return c.max() <= 100, f"max after grace marks = {c.max()}"


def tc18():
    out = []
    for mark in (90, 35, 34):
        d = pd.DataFrame({"maths": [mark], "science": [mark], "english": [mark]})
        out.append(str(m.assign_grades(d)["grade"].iloc[0]))
    return out == ["A+", "E", "F"], f"90 -> {out[0]}, 35 -> {out[1]}, 34 -> {out[2]}"


def tc19():
    return m.student_report(pd.DataFrame()) == "No data available", m.student_report(pd.DataFrame())


def tc20():
    buf = io.StringIO()
    with redirect_stdout(buf):
        m.main()
    ok = all(os.path.exists(f"output/{f}.txt") for f in ("student_report", "sales_report", "quality_report"))
    return ok, "main() finished, 3 report files created"


def tc21():
    df = m.load_csv("data/single_row.csv")
    c = graded(df)
    r = m.student_report(c)
    return len(c) == 1 and "STUDENT PERFORMANCE REPORT" in r, "single row: report generated, no error"


def tc22():
    df = m.load_csv("data/identical_rows.csv")
    c, log = run_clean(df)
    return len(df) == 5 and len(c) == 1, f"{len(df)} identical rows -> {len(c)} row"


def tc23():
    s = sample_df()
    c, log = run_clean(s)
    return 115 in log["conflicts"], f"conflicting ids: {log['conflicts']}"


cases = [
    ("TC-01", "Loading", "Valid CSV", "DataFrame loaded; shape displayed", tc01),
    ("TC-02", "Loading", "Wrong path", "Error message, no crash", tc02),
    ("TC-03", "Loading", "Empty file", "'File is empty' message", tc03),
    ("TC-04", "Cleaning", "20 rows with 2 exact duplicates", "18 rows remain", tc04),
    ("TC-05", "Cleaning", "3 missing marks, strategy = median", "No NaN remain", tc05),
    ("TC-06", "Cleaning", "Mark = 105", "Flagged invalid, treated as missing", tc06),
    ("TC-07", "Collections", "Departments list with repeats", "Set has unique values only", tc07),
    ("TC-08", "Collections", "Frequency of departments", "Counts equal manual counts", tc08),
    ("TC-09", "Filtering", "maths > 80", "Only rows with maths above 80", tc09),
    ("TC-10", "Filtering", "Condition matches nothing", "'No matching records'", tc10),
    ("TC-11", "Sorting", "Total descending", "First row has highest total", tc11),
    ("TC-12", "Sorting", "Multi-column sort", "Correct order within each department", tc12),
    ("TC-13", "Grouping", "Group by department", "Counts add up to total rows", tc13),
    ("TC-14", "Frequency", "value_counts(normalize=True)", "Percentages sum to 100%", tc14),
    ("TC-15", "NumPy", "[[80,70,60],[90,85,75]]", "Row sums 210, 250; col means 85, 77.5, 67.5", tc15),
    ("TC-16", "NumPy", "Boolean mask marks < 35", "Only failing scores", tc16),
    ("TC-17", "NumPy", "np.clip(marks + 5, 0, 100)", "No value above 100", tc17),
    ("TC-18", "Pandas", "Grade via pd.cut", "90 -> A+, 35 -> E, 34 -> F", tc18),
    ("TC-19", "Reporting", "Empty DataFrame", "'No data available'", tc19),
    ("TC-20", "Reporting", "Full run", "All reports generated without errors", tc20),
    ("TC-21", "Edge case", "Single-row dataset", "No division / statistics error", tc21),
    ("TC-22", "Edge case", "All-identical rows", "Only one row remains", tc22),
    ("TC-23", "Cleaning", "Same ID, different marks", "Conflict listed in quality report", tc23),
]

for tc, module, inp, exp, f in cases:
    record(tc, module, inp, exp, f)

today = date.today().isoformat()
lines = ["# Test Log", "",
         "| TC | Date | Module | Input used | Expected | Actual | Pass/Fail | Notes / Bug fixed |",
         "|---|---|---|---|---|---|---|---|"]
for tc, module, inp, exp, act, res in results:
    lines.append(f"| {tc} | {today} | {module} | {inp} | {exp} | {act} | {res} | |")
passed = sum(1 for r in results if r[5] == "Pass")
lines += ["", f"**Total: {len(results)} test cases, {passed} passed, {len(results) - passed} failed.**"]
open("tests/test_log.md", "w", encoding="utf-8").write("\n".join(lines))

for r in results:
    print(r[0], r[5], "-", r[4])
print(f"\n{passed}/{len(results)} passed")
