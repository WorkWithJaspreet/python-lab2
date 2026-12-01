import os
from datetime import date

import numpy as np
import pandas as pd

PASS_MARK = 35
ATTENDANCE_LIMIT = 75
NUM_STRATEGY = "median"
TEXT_STRATEGY = "Unknown"

SUBJECTS = ("maths", "science", "english")
GRADE_BINS = (0, 35, 50, 60, 70, 80, 90, 101)
GRADE_LABELS = ["F", "E", "D", "C", "B", "A", "A+"]

DATA_DIR = "data"
OUT_DIR = "output"

def sample_students():
    """Student records as a list of dicts."""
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
    cols = ["student_id", "name", "department", "gender", "maths", "science",
            "english", "attendance_pct", "city"]
    return [dict(zip(cols, r)) for r in rows]

def sample_sales():
    """Sales records as a list of dicts."""
    rows = [
        (5001, "Laptop", "Electronics", "North", 3, 45000.0, "2026-03-14"),
        (5002, "Phone", "Electronics", "South", 5, 20000.0, "2026-03-20"),
        (5003, "Desk", "Furniture", "East", 2, 8000.0, "2026-04-02"),
        (5004, "Chair", "Furniture", "West", 6, 3500.0, "2026-04-11"),
        (5005, "Stapler", "Stationery", "North", 10, 142.0, "2026-04-15"),
        (5006, "Laptop", "Electronics", "West", 2, 45000.0, "2026-05-03"),
        (5007, "Notebook", "Stationery", "South", 40, 60.0, "2026-05-09"),
        (5008, "Phone", "Electronics", "East", 4, 20000.0, "2026-05-21"),
        (5009, "Desk", "Furniture", "North", 1, 8000.0, "2026-06-01"),
        (5009, "Desk", "Furniture", "North", 1, 8000.0, "2026-06-01"),
        (5010, "Laptop", "Electronics", "South", 3, 45000.0, "2026-06-12"),
        (5011, "Chair", "Furniture", "East", None, 3500.0, "2026-06-18"),
        (5012, "Notebook", "Stationery", "West", 25, 60.0, "2026-07-04"),
        (5013, "Phone", "Electronics", "North", -2, 20000.0, "2026-07-09"),
        (5014, "Stapler", "Stationery", "East", 8, 142.0, "2026-07-15"),
        (5015, "Laptop", "Electronics", "North", 4, 45000.0, "2026-08-02"),
    ]
    cols = ["order_id", "product", "category", "region", "quantity",
            "unit_price", "order_date"]
    return [dict(zip(cols, r)) for r in rows]

def sample_departments():
    """Department info table (used for merge)."""
    return [
        {"department": "CSE", "HOD": "Dr. Sharma", "building": "Block A"},
        {"department": "ECE", "HOD": "Dr. Gupta", "building": "Block B"},
        {"department": "MECH", "HOD": "Dr. Bose", "building": "Block C"},
    ]

def load_csv(path):
    """Read a csv file into a DataFrame, show a message if something is wrong."""
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        print(f"File not found: {path}")
        return None
    except pd.errors.EmptyDataError:
        print(f"File is empty: {path}")
        return None
    return df

def show_overview(df, title):
    """Shape, columns, dtypes and first 5 rows."""
    print(f"\n--- {title} overview ---")
    print("Shape   :", df.shape)
    print("Columns :", list(df.columns))
    print(df.dtypes)
    print(df.head())

def check_columns(df, required):
    """Return True if all required columns are present."""
    missing = [c for c in required if c not in df.columns]
    if missing:
        print("Missing required columns:", missing)
        return False
    return True

def count_frequency(items):
    """Count how many times each item appears (returns a dict)."""
    freq = {}
    for item in items:
        freq[item] = freq.get(item, 0) + 1
    return freq

def unique_values(records, key):
    """Unique values of a key, as a set."""
    return {r[key] for r in records}

def collections_demo(df):
    print("\n=== COLLECTIONS ===")
    records = df.to_dict("records")
    print("Subjects (tuple):", SUBJECTS)
    print("Unique departments:", unique_values(records, "department"))
    print("Unique cities:", unique_values(records, "city"))
    print("Department counts:", count_frequency([r["department"] for r in records]))

    cse = {r["name"] for r in records if r["department"] == "CSE"}
    good_att = {r["name"] for r in records if r["attendance_pct"] > ATTENDANCE_LIMIT}
    print("CSE and attendance > 75 (intersection):", sorted(cse & good_att))
    print("CSE or attendance > 75 (union):", len(cse | good_att), "students")
    print("CSE but attendance not > 75 (difference):", sorted(cse - good_att))

    for r in records:
        r["total"] = sum(r[s] for s in SUBJECTS)
    top3 = sorted(records, key=lambda r: r["total"], reverse=True)[:3]
    print("Top 3 by total:", [(r["name"], r["total"]) for r in top3])

def missing_report(df):
    """Missing values per column (only the columns that have some)."""
    m = df.isna().sum()
    return m[m > 0]

def clean_data(df, id_col, numeric_cols, text_cols, num_strategy=NUM_STRATEGY,
               text_strategy=TEXT_STRATEGY, valid_ranges=None, upper_cols=()):
    """
    Clean a COPY of df (original is not changed).
    Returns the clean DataFrame and a dictionary with the cleaning log.
    valid_ranges example: {"maths": (0, 100)}
    """
    log = {"rows_before": len(df), "invalid_flagged": 0, "missing_before": {},
           "duplicates_removed": 0, "conflicts": [], "filled_numeric": 0,
           "filled_text": 0, "num_strategy": num_strategy, "rows_after": len(df)}
    if df.empty:
        return df.copy(), log

    df = df.copy()

    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    for c in text_cols:
        df[c] = df[c].astype("string").str.strip().str.title()
    for c in upper_cols:
        df[c] = df[c].str.upper()

    log["missing_before"] = missing_report(df).to_dict()

    for c, (low, high) in (valid_ranges or {}).items():
        bad = (df[c] < low) | (df[c] > high)
        log["invalid_flagged"] += int(bad.sum())
        df.loc[bad, c] = np.nan

    n = len(df)
    df = df.drop_duplicates(keep="first")
    same_id = df[df.duplicated(subset=id_col, keep=False)]
    log["conflicts"] = sorted(same_id[id_col].unique().tolist())
    df = df.drop_duplicates(subset=id_col, keep="first")
    log["duplicates_removed"] = n - len(df)

    log["filled_numeric"] = int(df[numeric_cols].isna().sum().sum())
    for c in numeric_cols:
        if num_strategy == "mean":
            df[c] = df[c].fillna(df[c].mean())
        elif num_strategy == "median":
            df[c] = df[c].fillna(df[c].median())
        else:
            df[c] = df[c].fillna(0)

    log["filled_text"] = int(df[text_cols].isna().sum().sum())
    if text_strategy == "drop":
        df = df.dropna(subset=text_cols)
    else:
        df[text_cols] = df[text_cols].fillna("Unknown")

    log["rows_after"] = len(df)
    return df.reset_index(drop=True), log

def print_cleaning_summary(log):
    miss = ", ".join(f"{k}={v}" for k, v in log["missing_before"].items()) or "none"
    print("----------- CLEANING SUMMARY -----------")
    print(f"Rows before cleaning   : {log['rows_before']}")
    print(f"Duplicate rows removed : {log['duplicates_removed']}")
    print(f"Invalid values flagged : {log['invalid_flagged']}")
    print(f"Missing values (before): {miss}")
    print(f"Missing numeric filled : {log['filled_numeric']} (strategy: {log['num_strategy']})")
    print(f"Missing text filled    : {log['filled_text']}")
    print(f"Rows after cleaning    : {log['rows_after']}")
    print("----------------------------------------")

def assign_grades(df):
    """Add total, average, percentage, grade, result and rank columns."""
    df = df.copy()
    subs = list(SUBJECTS)
    df["total"] = df[subs].sum(axis=1)
    df["average"] = df[subs].mean(axis=1).round(2)
    df["percentage"] = (df["total"] / (100 * len(subs)) * 100).round(2)
    df["grade"] = pd.cut(df["percentage"], bins=list(GRADE_BINS),
                         labels=GRADE_LABELS, right=False)
    df["result"] = df[subs].min(axis=1).apply(lambda m: "Pass" if m >= PASS_MARK else "Fail")
    df["rank"] = df["total"].rank(ascending=False, method="min").astype(int)
    return df

def filter_data(df, condition, label, cols=None):
    """Apply a condition, print count and table. Works for students and sales."""
    result = df[condition]
    print(f"\nFilter: {label}")
    print("Matching records:", len(result))
    if result.empty:
        print("No matching records")
    else:
        print((result[cols] if cols else result).to_string(index=False))
    return result

def filtering_demo(df, sales):
    print("\n=== FILTERING ===")
    scols = ["student_id", "name", "department", "maths", "attendance_pct"]
    filter_data(df, df["maths"] > 80, "maths > 80", scols)
    filter_data(df, (df["department"] == "CSE") & (df["attendance_pct"] >= 75),
                "department == CSE AND attendance_pct >= 75", scols)
    filter_data(df, (df["department"] == "ECE") | (df["maths"] > 85),
                "department == ECE OR maths > 85", scols)
    filter_data(df, df["department"].isin(["CSE", "ECE"]),
                "department in [CSE, ECE]", scols)
    filter_data(df, df["maths"] > 200, "maths > 200", scols)

    sales = sales.copy()
    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    filter_data(sales, sales["region"] == "North", "region == North")
    filter_data(sales, sales["category"] == "Furniture", "category == Furniture")
    filter_data(sales, sales["revenue"] > 100000, "revenue > 100000")

def sort_data(df, columns, ascending):
    """Sort by one or more columns."""
    return df.sort_values(columns, ascending=ascending)

def sorting_demo(df, n=5):
    print("\n=== SORTING ===")
    cols = ["name", "department", "total", "rank"]
    print(f"Top {n} by total:")
    print(sort_data(df, "total", False).head(n)[cols].to_string(index=False))
    print(f"\nBottom {n} by total:")
    print(sort_data(df, "total", True).head(n)[cols].to_string(index=False))
    print("\nDepartment (A-Z) then total (high to low):")
    print(sort_data(df, ["department", "total"], [True, False])[["department", "name", "total"]].to_string(index=False))

def group_summary(df, by):
    """Group the student data and show several statistics with agg()."""
    return df.groupby(by).agg(
        students=("student_id", "count"),
        avg_total=("total", "mean"),
        min_total=("total", "min"),
        max_total=("total", "max"),
        avg_pct=("percentage", "mean"),
    ).round(2)

def grouping_demo(df, sales):
    print("\n=== GROUPING ===")
    print("By department:\n", group_summary(df, "department"))
    print("\nBy gender:\n", group_summary(df, "gender"))
    print("\nBy city:\n", group_summary(df, "city"))
    print("\nBy department and gender:\n", group_summary(df, ["department", "gender"]))

    sales = sales.copy()
    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    print("\nSales grouped by region, category and product:")
    sales_group = sales.groupby(["region", "category", "product"]).agg(
        total_revenue=("revenue", "sum"),
        avg_quantity=("quantity", "mean"),
        orders=("order_id", "count"),
    ).round(2)
    print(sales_group)
    print("\nPivot table (revenue, region x category):")
    print(sales.pivot_table(values="revenue", index="region", columns="category",
                            aggfunc="sum", fill_value=0))
    return sales_group

def frequency_demo(df):
    print("\n=== FREQUENCY ANALYSIS ===")
    for col in ["department", "gender", "city"]:
        counts = df[col].value_counts()
        pct = (df[col].value_counts(normalize=True) * 100).round(1)
        print(f"\n{col}:")
        print(pd.DataFrame({"Count": counts, "Percent": pct}))
        print("Most frequent:", counts.idxmax(), "| Least frequent:", counts.idxmin())

    print("\nCross-tab department vs gender:")
    print(pd.crosstab(df["department"], df["gender"]))

    g = df["grade"].value_counts().reindex(GRADE_LABELS)
    print("\nGrade distribution:")
    print(pd.DataFrame({"Count": g, "Percent": (g / len(df) * 100).round(1)}))
    print("Most common grade:", g.idxmax())

def pandas_extras(df, dept_df):
    print("\n=== PANDAS SERIES / DATAFRAME ===")
    s = pd.Series(df["total"].values, index=df["name"], name="total")
    print("Series of totals (first 5):\n", s.head())
    print("Highest total:", s.idxmax(), "-", s.max())

    remark = {"A+": "Outstanding", "A": "Excellent", "B": "Very Good",
              "C": "Good", "D": "Average", "E": "Poor", "F": "Fail"}
    df = df.copy()
    df["remark"] = df["grade"].astype(str).map(remark)

    merged = df.merge(dept_df, on="department", how="left")
    print("\nAfter merge with department info:")
    print(merged[["name", "department", "HOD", "building"]].head().to_string(index=False))

    small = merged[["student_id", "name", "percentage", "grade", "remark"]]
    small = small.rename(columns={"percentage": "pct"})
    print("\nRenamed / selected columns:\n", small.head().to_string(index=False))

    print("\ninfo():")
    df.info()
    print("\ntail():\n", df[["name", "department", "total"]].tail().to_string(index=False))
    print("\ndescribe():\n", df[list(SUBJECTS) + ["attendance_pct"]].describe().round(2))

def numpy_statistics(array):
    """Basic statistics, one value per column."""
    return {
        "mean": array.mean(axis=0),
        "median": np.median(array, axis=0),
        "std": array.std(axis=0),
        "variance": array.var(axis=0),
        "min": array.min(axis=0),
        "max": array.max(axis=0),
        "percentiles 25/50/75": np.percentile(array, [25, 50, 75]),
    }

def numpy_demo(df):
    print("\n=== NUMPY ===")
    marks = df[list(SUBJECTS)].to_numpy()
    print(f"shape: {marks.shape}, dtype: {marks.dtype}, ndim: {marks.ndim}, size: {marks.size}")

    for name, value in numpy_statistics(marks).items():
        print(f"{name:22}:", np.round(value, 2))

    print("Subject averages (axis=0):", dict(zip(SUBJECTS, marks.mean(axis=0).round(2))))
    print("Student totals, first 5 (axis=1):", marks.sum(axis=1)[:5])
    print("Student averages, first 5 (axis=1):", marks.mean(axis=1)[:5].round(2))

    print("Failing scores:", marks[marks < PASS_MARK])

    lo, hi = marks.min(axis=0), marks.max(axis=0)
    scaled = (marks - lo) / (hi - lo)
    print("Normalised, first 3 rows:\n", scaled[:3].round(2))

    status = np.where(marks.min(axis=1) >= PASS_MARK, "Pass", "Fail")
    print("Students failing at least one subject:", int((status == "Fail").sum()))

    order = np.argsort(-marks.sum(axis=1))
    print("Top 3 (argsort):", df["name"].to_numpy()[order[:3]])

    curved = np.clip(marks + 5, 0, 100)
    print("Highest mark after +5 grace:", curved.max())

def student_report(df):
    """Student performance report as text."""
    if df.empty:
        return "No data available"
    bar = "=" * 60
    out = [bar, f"STUDENT PERFORMANCE REPORT ({date.today()})", bar]
    out.append(f"Total students analysed : {len(df)}")
    out.append(f"Overall average         : {df['percentage'].mean():.2f}%")
    hi = df.loc[df["percentage"].idxmax()]
    lo = df.loc[df["percentage"].idxmin()]
    out.append(f"Highest / Lowest        : {hi['percentage']:.2f}% ({hi['name']}) / "
               f"{lo['percentage']:.2f}% ({lo['name']})")
    passed = int((df["result"] == "Pass").sum())
    out.append(f"Pass / Fail             : {passed} / {len(df) - passed}")

    out.append("\n-- DEPARTMENT SUMMARY --")
    dept = df.groupby("department").agg(Students=("student_id", "count"),
                                        Avg_Pct=("percentage", "mean")).round(2)
    best_rows = df.loc[df.groupby("department")["percentage"].idxmax()]
    dept["Top_Scorer"] = best_rows.set_index("department")["name"]
    out.append(dept.to_string())

    out.append("\n-- TOP 5 STUDENTS --")
    for i, (_, r) in enumerate(df.nlargest(5, "percentage").iterrows(), 1):
        out.append(f"{i}. {r['name']:<15}{r['percentage']:>7.2f}%  {r['grade']}")
    out.append("\n-- BOTTOM 5 STUDENTS --")
    for i, (_, r) in enumerate(df.nsmallest(5, "percentage").iterrows(), 1):
        out.append(f"{i}. {r['name']:<15}{r['percentage']:>7.2f}%  {r['grade']}")

    out.append("\n-- GRADE DISTRIBUTION --")
    g = df["grade"].value_counts().reindex(GRADE_LABELS)
    out.append(pd.DataFrame({"Count": g, "Percent": (g / len(df) * 100).round(2)}).to_string())

    out.append(f"\n-- ATTENDANCE CONCERNS (< {ATTENDANCE_LIMIT}%) --")
    low = df[df["attendance_pct"] < ATTENDANCE_LIMIT]
    if low.empty:
        out.append("No matching records")
    for _, r in low.iterrows():
        out.append(f"{r['name']:<15}{r['attendance_pct']:>6.1f}%  {r['city']}")

    out.append("\n-- INSIGHTS --")
    out.append(f"* {dept['Avg_Pct'].idxmax()} has the highest department average "
               f"({dept['Avg_Pct'].max():.2f}%).")
    out.append(f"* {(len(df) - passed) / len(df) * 100:.2f}% of students failed at least one subject.")
    low_avg = low["percentage"].mean()
    ok_avg = df[df["attendance_pct"] >= ATTENDANCE_LIMIT]["percentage"].mean()
    if not (np.isnan(low_avg) or np.isnan(ok_avg)):
        out.append(f"* Students below {ATTENDANCE_LIMIT}% attendance score "
                   f"{ok_avg - low_avg:.2f} percentage points lower on average.")
    out.append(bar)
    return "\n".join(out)

def sales_report(df):
    """Business sales report as text."""
    if df.empty:
        return "No data available"
    df = df.copy()
    df["revenue"] = df["quantity"] * df["unit_price"]
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["month"] = df["order_date"].dt.strftime("%Y-%m")

    by_product = df.groupby("product")["revenue"].sum()
    monthly = df.groupby("month")["revenue"].sum()
    bar = "=" * 60
    out = [bar, f"SALES SUMMARY REPORT ({date.today()})", bar,
           f"Total orders        : {len(df)}",
           f"Total revenue       : {df['revenue'].sum():,.2f}",
           f"Average order value : {df['revenue'].mean():,.2f}",
           "\n-- Revenue by Region --",
           df.groupby("region")["revenue"].sum().sort_values(ascending=False).round(2).to_string(),
           "\n-- Revenue by Category --",
           df.groupby("category")["revenue"].sum().sort_values(ascending=False).round(2).to_string(),
           "\n-- Monthly Trend --",
           monthly.round(2).to_string(),
           f"\nBest product  : {by_product.idxmax()} ({by_product.max():,.2f})",
           f"Worst product : {by_product.idxmin()} ({by_product.min():,.2f})",
           f"Best month    : {monthly.idxmax()}", bar]
    return "\n".join(out)

def quality_report(name, log):
    """Data quality report as text."""
    miss = ", ".join(f"{k}={v}" for k, v in log["missing_before"].items()) or "none"
    conflicts = ", ".join(str(i) for i in log["conflicts"]) or "none"
    return "\n".join([
        "=" * 60, f"DATA QUALITY REPORT - {name}", "=" * 60,
        f"Rows before / after     : {log['rows_before']} / {log['rows_after']}",
        f"Missing values          : {miss}",
        f"Duplicate rows removed  : {log['duplicates_removed']}",
        f"Invalid values          : {log['invalid_flagged']} (treated as missing)",
        f"Same ID, different data : {conflicts} (first row kept)",
        f"Fixes applied           : numeric filled with {log['num_strategy']} "
        f"({log['filled_numeric']}), text filled with 'Unknown' ({log['filled_text']})",
        "=" * 60])

def save_text(name, text):
    """Save a report to output/<name>.txt"""
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(f"{OUT_DIR}/{name}.txt", "w", encoding="utf-8") as f:
        f.write(text)

def save_tables(students, sales_group):
    """Save some report tables as csv files."""
    os.makedirs(OUT_DIR, exist_ok=True)
    group_summary(students, "department").to_csv(f"{OUT_DIR}/department_summary.csv")
    students.nlargest(5, "percentage")[["name", "department", "percentage", "grade"]] \
        .to_csv(f"{OUT_DIR}/top5_students.csv", index=False)
    sales_group.to_csv(f"{OUT_DIR}/sales_by_region_category_product.csv")

def create_data_files():
    """Create the sample csv files (dirty, clean, and edge-case versions)."""
    os.makedirs(DATA_DIR, exist_ok=True)
    s = pd.DataFrame(sample_students())
    sa = pd.DataFrame(sample_sales())
    s.to_csv(f"{DATA_DIR}/students_dirty.csv", index=False)
    sa.to_csv(f"{DATA_DIR}/sales_dirty.csv", index=False)
    pd.DataFrame(sample_departments()).to_csv(f"{DATA_DIR}/departments.csv", index=False)

    s_c, _ = clean_data(s, "student_id", list(SUBJECTS) + ["attendance_pct"],
                        ["name", "department", "gender", "city"],
                        valid_ranges={c: (0, 100) for c in SUBJECTS}, upper_cols=["department"])
    sa_c, _ = clean_data(sa, "order_id", ["quantity", "unit_price"],
                         ["product", "category", "region"], valid_ranges={"quantity": (0, 10**6)})
    s_c.to_csv(f"{DATA_DIR}/students_clean.csv", index=False)
    sa_c.to_csv(f"{DATA_DIR}/sales_clean.csv", index=False)

    open(f"{DATA_DIR}/empty.csv", "w").close()
    s.head(1).to_csv(f"{DATA_DIR}/single_row.csv", index=False)
    pd.concat([s.head(1)] * 5).to_csv(f"{DATA_DIR}/identical_rows.csv", index=False)

def main():
    create_data_files()

    students = load_csv(f"{DATA_DIR}/students_dirty.csv")
    sales = load_csv(f"{DATA_DIR}/sales_dirty.csv")
    depts = load_csv(f"{DATA_DIR}/departments.csv")
    load_csv(f"{DATA_DIR}/no_such_file.csv")
    if students is None or sales is None or depts is None:
        return
    if not check_columns(students, ["student_id", "name", "department"] + list(SUBJECTS)):
        return

    show_overview(students, "Students")
    show_overview(sales, "Sales")
    print("\nMissing values before cleaning (students):")
    print(missing_report(students))

    s_clean, s_log = clean_data(
        students, "student_id", list(SUBJECTS) + ["attendance_pct"],
        ["name", "department", "gender", "city"],
        valid_ranges={c: (0, 100) for c in SUBJECTS}, upper_cols=["department"])
    print_cleaning_summary(s_log)

    sales_clean, sales_log = clean_data(
        sales, "order_id", ["quantity", "unit_price"],
        ["product", "category", "region"], valid_ranges={"quantity": (0, 10**6)})
    print_cleaning_summary(sales_log)

    s_clean = assign_grades(s_clean)

    collections_demo(s_clean)
    filtering_demo(s_clean, sales_clean)
    sorting_demo(s_clean)
    sales_group = grouping_demo(s_clean, sales_clean)
    frequency_demo(s_clean)
    pandas_extras(s_clean, depts)
    numpy_demo(s_clean)

    r1 = student_report(s_clean)
    r2 = sales_report(sales_clean)
    r3 = quality_report("Students", s_log) + "\n\n" + quality_report("Sales", sales_log)
    print("\n" + r1 + "\n\n" + r2 + "\n\n" + r3)

    save_text("student_report", r1)
    save_text("sales_report", r2)
    save_text("quality_report", r3)
    save_tables(s_clean, sales_group)
    print("\nReports and tables saved in the 'output' folder.")

main()