"""
Runs lab2 test cases and writes tests/test_log.md
Run from project folder: python tests/run_tests.py
"""
import io
import os
import sys
import tempfile
from contextlib import redirect_stdout
from datetime import date
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main as m

results = []


def record(tc, module, inp, expected, func):
    try:
        ok, actual = func()
    except Exception as e:
        ok, actual = False, f"Error: {e}"
    results.append((tc, module, inp, expected, actual, "Pass" if ok else "Fail"))


def sample_df():
    """Load students_dirty.csv if present, otherwise build a test DataFrame."""
    if os.path.exists(m.STUDENTS_CSV):
        return pd.read_csv(m.STUDENTS_CSV)
    rows = [
        (101, "Asha Rao", "CSE", "F", 92, 88, 79, 95.0, "Pune"),
        (102, "Ravi Kumar", "ECE", "M", 67, 72, None, 81.5, "Delhi"),
        (103, "Meena Iyer", "CSE", "F", 45, 52, 58, 60.0, "Chennai"),
        (101, "Asha Rao", "CSE", "F", 92, 88, 79, 95.0, "Pune"),
        (104, "Sameer Khan", "MECH", "M", None, 66, 70, 74.0, "Delhi"),
        (105, "Priya Nair", "ECE", "F", 78, 81, 85, 90.0, "Kochi"),
        (106, "Arjun Mehta", "MECH", "M", 55, 49, 61, 70.0, "Mumbai"),
        (107, "Kiran Das", "CSE", "M", 88, 91, 85, 88.0, "Kolkata"),
        (108, "Sana Shaikh", "ECE", "F", 34, 40, 52, 68.0, "Pune"),
        (109, "Rohit Verma", "MECH", "M", 72, 65, 68, 85.0, "Delhi"),
        (110, "Neha Singh", "CSE", "F", 85, 90, 82, 79.5, None),
        (111, "Vikram Joshi", "ECE", "M", 105, 70, 66, 77.0, "Pune"),
        (112, "Divya Rao", "cse", "F", 76, 80, 74, 92.0, "Chennai"),
        (113, "Imran Ali", "MECH", "M", 60, 58, 63, 72.0, "Mumbai"),
        (114, "Tara Menon", "ECE", "F", 69, 74, 71, 83.0, " Kochi "),
        (115, "Karan Patel", "CSE", "M", 81, 79, 88, 94.0, "Pune"),
        (116, "Lata Pillai", "MECH", "F", 40, 38, 45, 65.0, "Chennai"),
        (117, "Manoj Reddy", "ECE", "M", 90, 85, 92, 96.0, "Delhi"),
        (118, "Isha Kapoor", "CSE", "F", 73, 77, 80, 89.0, "Delhi"),
        (119, "Nikhil Roy", "MECH", "M", 62, 70, 59, 81.0, "Kolkata"),
        (115, "Karan Patel", "CSE", "M", 55, 79, 88, 94.0, "Pune"),
    ]
    cols = [
        "student_id",
        "name",
        "department",
        "gender",
        "maths",
        "science",
        "english",
        "attendance_pct",
        "city",
    ]
    return pd.DataFrame(rows, columns=cols)


STUD_NUM = list(m.SUBJECTS) + ["attendance_pct"]
STUD_TXT = ["name", "department", "gender", "city"]


def run_clean(df, strategy="median"):
    return m.clean_data(
        df,
        "student_id",
        STUD_NUM,
        STUD_TXT,
        num_strategy=strategy,
        valid_ranges={c: (0, 100) for c in m.SUBJECTS},
        upper_cols=["department"],
    )


def graded(df):
    c, _ = run_clean(df)
    return m.assign_grades(c)


def tc01():
    buf = io.StringIO()
    df = m.load_csv(m.STUDENTS_CSV)
    with redirect_stdout(buf):
        if df is not None:
            m.show_overview(df, "Students")
    return df is not None and "Shape" in buf.getvalue(), f"shape {df.shape if df is not None else None}"


def tc02():
    buf = io.StringIO()
    with redirect_stdout(buf):
        df = m.load_csv("data/wrong_path.csv")
    return df is None and "File not found" in buf.getvalue(), buf.getvalue().strip()


def tc03():
    buf = io.StringIO()
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        with redirect_stdout(buf):
            df = m.load_csv(tmp_path)
    finally:
        os.remove(tmp_path)
    return df is None and "File is empty" in buf.getvalue(), buf.getvalue().strip()


def tc04():
    base = sample_df().drop_duplicates(subset="student_id").iloc[:18].copy()
    df = pd.concat([base, base.iloc[[0, 1]]])
    c, _ = run_clean(df)
    return len(df) == 20 and len(c) == 18, f"{len(df)} -> {len(c)} rows"


def tc05():
    df = sample_df().iloc[:10].drop_duplicates().copy()
    df.loc[df.index[0:3], "maths"] = np.nan
    med = df["maths"].median()
    c, log = run_clean(df)
    ok = c["maths"].isna().sum() == 0 and log["filled_numeric"] >= 3
    return ok, f"leftover NaN: {c['maths'].isna().sum()}, filled: {log['filled_numeric']}, med: {med}"


def tc06():
    df = sample_df().iloc[:5].copy()
    df.loc[df.index[0], "maths"] = 105
    c, log = run_clean(df)
    return log["invalid_flagged"] == 1 and c["maths"].max() <= 100, (
        f"flagged: {log['invalid_flagged']}, max maths: {c['maths'].max()}"
    )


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
    return bool((r["maths"] > 80).all()) and len(r) > 0, f"{len(r)} rows, min={r['maths'].min()}"


def tc10():
    df = graded(sample_df())
    buf = io.StringIO()
    with redirect_stdout(buf):
        m.filter_data(df, df["maths"] > 200, "maths > 200")
    return "No matching records" in buf.getvalue(), "got No matching records"


def tc11():
    df = graded(sample_df())
    s = m.sort_data(df, "total", False)
    return s.iloc[0]["total"] == df["total"].max(), f"top total={s.iloc[0]['total']}"


def tc12():
    df = graded(sample_df())
    s = m.sort_data(df, ["department", "total"], [True, False])
    ok = all(g["total"].is_monotonic_decreasing for _, g in s.groupby("department"))
    ok = ok and s["department"].is_monotonic_increasing
    return ok, "dept asc, total desc per dept"


def tc13():
    df = graded(sample_df())
    g = m.group_summary(df, "department")
    return g["students"].sum() == len(df), f"sum={g['students'].sum()} vs rows={len(df)}"


def tc14():
    df = graded(sample_df())
    p = df["department"].value_counts(normalize=True) * 100
    return abs(p.sum() - 100) < 1e-9, f"pct sum={p.sum():.2f}"


def tc15():
    marks = np.array([[80, 70, 60], [90, 85, 75]])
    rs, cm = marks.sum(axis=1), marks.mean(axis=0)
    ok = list(rs) == [210, 250] and list(cm) == [85.0, 77.5, 67.5]
    return ok, f"sums {rs.tolist()}, means {cm.tolist()}"


def tc16():
    marks = np.array([[80, 30, 60], [34, 85, 75]])
    f = marks[marks < 35]
    return list(f) == [30, 34], f"below 35: {f.tolist()}"


def tc17():
    marks = np.array([[98, 70, 100], [90, 85, 96]])
    c = np.clip(marks + 5, 0, 100)
    return c.max() <= 100, f"max after clip: {c.max()}"


def tc18():
    out = []
    for mark in (90, 35, 34):
        d = pd.DataFrame({"maths": [mark], "science": [mark], "english": [mark]})
        out.append(str(m.assign_grades(d)["grade"].iloc[0]))
    return out == ["A+", "E", "F"], f"90->{out[0]}, 35->{out[1]}, 34->{out[2]}"


def tc19():
    return m.student_report(pd.DataFrame()) == "No data available", m.student_report(pd.DataFrame())


def tc20():
    buf = io.StringIO()
    with redirect_stdout(buf):
        m.main()
    ok = all(
        os.path.exists(f"output/{f}.txt") for f in ("student_report", "sales_report", "quality_report")
    )
    return ok, "main ran, txt reports present"


def tc21():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as tmp:
        sample_df().head(1).to_csv(tmp.name, index=False)
        tmp_path = tmp.name
    try:
        df = m.load_csv(tmp_path)
    finally:
        os.remove(tmp_path)
    c = graded(df)
    r = m.student_report(c)
    return len(c) == 1 and "CLASS RESULTS" in r, "1 row report ok"


def tc22():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as tmp:
        pd.concat([sample_df().head(1)] * 5).to_csv(tmp.name, index=False)
        tmp_path = tmp.name
    try:
        df = m.load_csv(tmp_path)
    finally:
        os.remove(tmp_path)
    c, _ = run_clean(df)
    return len(df) == 5 and len(c) == 1, f"{len(df)} -> {len(c)} row"


def tc23():
    s = sample_df()
    c, log = run_clean(s)
    return 115 in log["conflicts"], f"conflicts: {log['conflicts']}"


cases = [
    ("TC-01", "Loading", "Valid CSV", "DF loaded; shape shown", tc01),
    ("TC-02", "Loading", "Wrong path", "Error msg, no crash", tc02),
    ("TC-03", "Loading", "Empty file", "'File is empty' msg", tc03),
    ("TC-04", "Cleaning", "20 rows, 2 exact dupes", "18 rows left", tc04),
    ("TC-05", "Cleaning", "3 missing marks, median", "No NaN left", tc05),
    ("TC-06", "Cleaning", "Mark = 105", "Flagged, set to NaN", tc06),
    ("TC-07", "Collections", "Repeated depts list", "Unique set", tc07),
    ("TC-08", "Collections", "Dept counts", "Matches manual count", tc08),
    ("TC-09", "Filtering", "maths > 80", "Only maths > 80", tc09),
    ("TC-10", "Filtering", "No match filter", "'No matching records'", tc10),
    ("TC-11", "Sorting", "Total desc", "Highest total first", tc11),
    ("TC-12", "Sorting", "Multi-col sort", "Ordered inside dept", tc12),
    ("TC-13", "Grouping", "Group by dept", "Counts match rows", tc13),
    ("TC-14", "Frequency", "Normalized value_counts", "Sums to 100%", tc14),
    ("TC-15", "NumPy", "2x3 marks array", "Sums 210/250, means 85/77.5/67.5", tc15),
    ("TC-16", "NumPy", "Mask marks < 35", "Only failing scores", tc16),
    ("TC-17", "NumPy", "np.clip(marks + 5, 0, 100)", "Capped at 100", tc17),
    ("TC-18", "Pandas", "pd.cut grades", "90->A+, 35->E, 34->F", tc18),
    ("TC-19", "Reporting", "Empty df", "'No data available'", tc19),
    ("TC-20", "Reporting", "Full run", "Report files created", tc20),
    ("TC-21", "Edge case", "Single row", "Report works on 1 row", tc21),
    ("TC-22", "Edge case", "5 identical rows", "Deduplicated to 1 row", tc22),
    ("TC-23", "Cleaning", "Conflicting ID 115", "115 in conflicts", tc23),
]

for tc, module, inp, exp, fn in cases:
    record(tc, module, inp, exp, fn)

today = date.today().isoformat()
lines = [
    "# Test Log",
    "",
    "| TC | Date | Module | Input used | Expected | Actual | Pass/Fail | Notes / Bug fixed |",
    "|---|---|---|---|---|---|---|---|",
]
for tc, module, inp, exp, act, res in results:
    act_clean = str(act).replace("\n", " ").replace("|", "/")
    lines.append(f"| {tc} | {today} | {module} | {inp} | {exp} | {act_clean} | {res} | |")
passed = sum(1 for r in results if r[5] == "Pass")
lines += ["", f"**Total: {len(results)} test cases, {passed} passed, {len(results) - passed} failed.**"]
os.makedirs("tests", exist_ok=True)
with open("tests/test_log.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

for r in results:
    print(r[0], r[5], "::", r[4])
print(f"\n{passed}/{len(results)} passed")