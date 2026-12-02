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

STUDENTS_CSV = f"{DATA_DIR}/students_dirty.csv"
SALES_CSV = f"{DATA_DIR}/sales_dirty.csv"
DEPARTMENTS_CSV = f"{DATA_DIR}/departments.csv"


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
    print(f"\n--- {title} snapshot ---")
    print("Shape   :", df.shape)
    print("Columns :", list(df.columns))
    print(df.dtypes)
    print(df.head())


def check_columns(df, required, name="DataFrame"):
    """Return True if all required columns are present."""
    missing = [c for c in required if c not in df.columns]
    if missing:
        print(f"[{name}] Missing columns:", missing)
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
    print("\n*** Quick Checks: Sets & Dicts ***")
    records = df.to_dict("records")
    print("Subjects:", SUBJECTS)
    print("Depts:", unique_values(records, "department"))
    print("Cities:", unique_values(records, "city"))
    print("Dept counts:", count_frequency([r["department"] for r in records]))

    cse = {r["name"] for r in records if r["department"] == "CSE"}
    good_att = {r["name"] for r in records if r["attendance_pct"] > ATTENDANCE_LIMIT}
    print("CSE + good attendance:", sorted(cse & good_att))
    print("CSE or good attendance count:", len(cse | good_att))
    print("CSE with lower attendance:", sorted(cse - good_att))

    for r in records:
        r["total"] = sum(r[s] for s in SUBJECTS)
    top3 = sorted(records, key=lambda r: r["total"], reverse=True)[:3]
    print("Top 3 totals:", [(r["name"], r["total"]) for r in top3])


def missing_report(df):
    """Missing values per column (only the columns that have some)."""
    m = df.isna().sum()
    return m[m > 0]


def clean_data(df, id_col, numeric_cols, text_cols, num_strategy=NUM_STRATEGY,
               text_strategy=TEXT_STRATEGY, valid_ranges=None, upper_cols=()):
    """
    Clean a COPY of df (original is not changed).
    Returns the clean DataFrame and a dictionary with the cleaning log.
    """
    log = {
        "rows_before": len(df),
        "invalid_flagged": 0,
        "missing_before": {},
        "duplicates_removed": 0,
        "conflicts": [],
        "filled_numeric": 0,
        "filled_text": 0,
        "num_strategy": num_strategy,
        "rows_after": len(df),
    }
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
    print("--- Cleanup Log ---")
    print(f"Start rows     : {log['rows_before']}")
    print(f"Dupes dropped  : {log['duplicates_removed']}")
    print(f"Out-of-range   : {log['invalid_flagged']}")
    print(f"Blanks before  : {miss}")
    print(f"Num filled     : {log['filled_numeric']} ({log['num_strategy']})")
    print(f"Text filled    : {log['filled_text']}")
    print(f"End rows       : {log['rows_after']}")
    print("-----------------")


def assign_grades(df):
    """Add total, average, percentage, grade, result and rank columns."""
    df = df.copy()
    subs = list(SUBJECTS)
    df["total"] = df[subs].sum(axis=1)
    df["average"] = df[subs].mean(axis=1).round(2)
    df["percentage"] = (df["total"] / (100 * len(subs)) * 100).round(2)
    df["grade"] = pd.cut(
        df["percentage"], bins=list(GRADE_BINS), labels=GRADE_LABELS, right=False
    )
    df["result"] = df[subs].min(axis=1).apply(lambda m: "Pass" if m >= PASS_MARK else "Fail")
    df["rank"] = df["total"].rank(ascending=False, method="min").astype(int)
    return df


def filter_data(df, condition, label, cols=None):
    """Apply a condition, print count and table. Works for students and sales."""
    result = df[condition]
    print(f"\nQuery: {label}")
    print("Rows matched:", len(result))
    if result.empty:
        print("No matching records")
    else:
        print((result[cols] if cols else result).to_string(index=False))
    return result


def filtering_demo(df, sales):
    print("\n*** Filtering Rows ***")
    scols = ["student_id", "name", "department", "maths", "attendance_pct"]
    filter_data(df, df["maths"] > 80, "maths > 80", scols)
    filter_data(
        df,
        (df["department"] == "CSE") & (df["attendance_pct"] >= 75),
        "CSE and attendance >= 75",
        scols,
    )
    filter_data(
        df,
        (df["department"] == "ECE") | (df["maths"] > 85),
        "ECE or maths > 85",
        scols,
    )
    filter_data(df, df["department"].isin(["CSE", "ECE"]), "dept in [CSE, ECE]", scols)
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
    print("\n*** Sorting Order ***")
    cols = ["name", "department", "total", "rank"]
    print(f"Top {n} totals:")
    print(sort_data(df, "total", False).head(n)[cols].to_string(index=False))
    print(f"\nLowest {n} totals:")
    print(sort_data(df, "total", True).head(n)[cols].to_string(index=False))
    print("\nSorted by dept then total:")
    print(
        sort_data(df, ["department", "total"], [True, False])[
            ["department", "name", "total"]
        ].to_string(index=False)
    )


def group_summary(df, by):
    """Group the student data and show several statistics with agg()."""
    return (
        df.groupby(by)
        .agg(
            students=("student_id", "count"),
            avg_total=("total", "mean"),
            min_total=("total", "min"),
            max_total=("total", "max"),
            avg_pct=("percentage", "mean"),
        )
        .round(2)
    )


def grouping_demo(df, sales):
    print("\n*** Group Stats ***")
    print("Per dept:\n", group_summary(df, "department"))
    print("\nPer gender:\n", group_summary(df, "gender"))
    print("\nPer city:\n", group_summary(df, "city"))
    print("\nPer dept & gender:\n", group_summary(df, ["department", "gender"]))

    sales = sales.copy()
    sales["revenue"] = sales["quantity"] * sales["unit_price"]
    print("\nSales by region, category, product:")
    sales_group = (
        sales.groupby(["region", "category", "product"])
        .agg(
            total_revenue=("revenue", "sum"),
            avg_quantity=("quantity", "mean"),
            orders=("order_id", "count"),
        )
        .round(2)
    )
    print(sales_group)
    print("\nRevenue pivot (region vs category):")
    print(
        sales.pivot_table(
            values="revenue", index="region", columns="category", aggfunc="sum", fill_value=0
        )
    )
    return sales_group


def frequency_demo(df):
    print("\n*** Counts & Shares ***")
    for col in ["department", "gender", "city"]:
        counts = df[col].value_counts()
        pct = (df[col].value_counts(normalize=True) * 100).round(1)
        print(f"\n{col}:")
        print(pd.DataFrame({"Count": counts, "Percent": pct}))
        print("Top:", counts.idxmax(), "| Low:", counts.idxmin())

    print("\nDept vs gender table:")
    print(pd.crosstab(df["department"], df["gender"]))

    g = df["grade"].value_counts().reindex(GRADE_LABELS)
    print("\nGrades:")
    print(pd.DataFrame({"Count": g, "Percent": (g / len(df) * 100).round(1)}))
    print("Most common grade:", g.idxmax())


def pandas_extras(df, dept_df):
    print("\n*** Series, Merge & Info ***")
    s = pd.Series(df["total"].values, index=df["name"], name="total")
    print("Totals series (top 5):\n", s.head())
    print("Best score:", s.idxmax(), "-", s.max())

    remark = {
        "A+": "Outstanding",
        "A": "Excellent",
        "B": "Very Good",
        "C": "Good",
        "D": "Average",
        "E": "Poor",
        "F": "Fail",
    }
    df = df.copy()
    df["remark"] = df["grade"].astype(str).map(remark)

    dept_df = dept_df.copy()
    dept_df["department"] = dept_df["department"].astype("string").str.strip().str.upper()

    merged = df.merge(dept_df, on="department", how="left")
    print("\nMerged with dept info:")
    print(merged[["name", "department", "HOD", "building"]].head().to_string(index=False))

    small = merged[["student_id", "name", "percentage", "grade", "remark"]]
    small = small.rename(columns={"percentage": "pct"})
    print("\nSelected cols:\n", small.head().to_string(index=False))

    print("\ndf.info():")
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
    print("\n*** Array Math (NumPy) ***")
    marks = df[list(SUBJECTS)].to_numpy()
    print(f"shape: {marks.shape}, dtype: {marks.dtype}, ndim: {marks.ndim}, size: {marks.size}")

    for name, value in numpy_statistics(marks).items():
        print(f"{name:22}:", np.round(value, 2))

    print("Subject mean:", dict(zip(SUBJECTS, marks.mean(axis=0).round(2))))
    print("First 5 totals:", marks.sum(axis=1)[:5])
    print("First 5 avgs:", marks.mean(axis=1)[:5].round(2))
    print("Below pass mark:", marks[marks < PASS_MARK])

    lo, hi = marks.min(axis=0), marks.max(axis=0)
    scaled = np.divide(marks - lo, hi - lo, out=np.zeros_like(marks, dtype=float), where=(hi - lo) != 0)
    print("Scaled (first 3):\n", scaled[:3].round(2))

    status = np.where(marks.min(axis=1) >= PASS_MARK, "Pass", "Fail")
    print("Any-subject fail count:", int((status == "Fail").sum()))

    order = np.argsort(-marks.sum(axis=1))
    print("Top 3 names:", df["name"].to_numpy()[order[:3]])

    curved = np.clip(marks + 5, 0, 100)
    print("Max after +5 grace:", curved.max())


def student_report(df):
    """Student performance report as text."""
    if df.empty:
        return "No data available"
    line = "-" * 56
    out = [line, f"CLASS RESULTS ({date.today()})", line]
    out.append(f"Students checked : {len(df)}")
    out.append(f"Class average    : {df['percentage'].mean():.2f}%")
    hi = df.loc[df["percentage"].idxmax()]
    lo = df.loc[df["percentage"].idxmin()]
    out.append(
        f"High / Low       : {hi['percentage']:.2f}% ({hi['name']}) / "
        f"{lo['percentage']:.2f}% ({lo['name']})"
    )
    passed = int((df["result"] == "Pass").sum())
    out.append(f"Pass / Fail      : {passed} / {len(df) - passed}")

    out.append("\n[By Department]")
    dept = (
        df.groupby("department")
        .agg(Students=("student_id", "count"), Avg_Pct=("percentage", "mean"))
        .round(2)
    )
    best_rows = df.loc[df.groupby("department")["percentage"].idxmax()]
    dept["Top_Scorer"] = best_rows.set_index("department")["name"]
    out.append(dept.to_string())

    out.append("\n[Top 5]")
    for i, (_, r) in enumerate(df.nlargest(5, "percentage").iterrows(), 1):
        out.append(f"{i}. {r['name']:<15}{r['percentage']:>7.2f}%  {r['grade']}")
    out.append("\n[Bottom 5]")
    for i, (_, r) in enumerate(df.nsmallest(5, "percentage").iterrows(), 1):
        out.append(f"{i}. {r['name']:<15}{r['percentage']:>7.2f}%  {r['grade']}")

    out.append("\n[Grade Split]")
    g = df["grade"].value_counts().reindex(GRADE_LABELS)
    out.append(pd.DataFrame({"Count": g, "Percent": (g / len(df) * 100).round(2)}).to_string())

    out.append(f"\n[Attendance Below {ATTENDANCE_LIMIT}%]")
    low = df[df["attendance_pct"] < ATTENDANCE_LIMIT]
    if low.empty:
        out.append("No matching records")
    for _, r in low.iterrows():
        out.append(f"{r['name']:<15}{r['attendance_pct']:>6.1f}%  {r['city']}")

    out.append("\n[Takeaways]")
    out.append(f"* Highest dept avg: {dept['Avg_Pct'].idxmax()} ({dept['Avg_Pct'].max():.2f}%).")
    out.append(f"* Failed at least 1 subject: {(len(df) - passed) / len(df) * 100:.2f}%.")
    low_avg = low["percentage"].mean()
    ok_avg = df[df["attendance_pct"] >= ATTENDANCE_LIMIT]["percentage"].mean()
    if not (np.isnan(low_avg) or np.isnan(ok_avg)):
        out.append(f"* Below {ATTENDANCE_LIMIT}% attendance is {ok_avg - low_avg:.2f} pts lower on avg.")
    out.append(line)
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
    line = "-" * 56
    out = [
        line,
        f"SALES DIGEST ({date.today()})",
        line,
        f"Orders      : {len(df)}",
        f"Revenue     : {df['revenue'].sum():,.2f}",
        f"Avg order   : {df['revenue'].mean():,.2f}",
        "\n[Region]",
        df.groupby("region")["revenue"].sum().sort_values(ascending=False).round(2).to_string(),
        "\n[Category]",
        df.groupby("category")["revenue"].sum().sort_values(ascending=False).round(2).to_string(),
        "\n[By Month]",
        monthly.round(2).to_string(),
        f"\nTop item    : {by_product.idxmax()} ({by_product.max():,.2f})",
        f"Lowest item : {by_product.idxmin()} ({by_product.min():,.2f})",
        f"Peak month  : {monthly.idxmax()}",
        line,
    ]
    return "\n".join(out)


def quality_report(name, log):
    """Data quality report as text."""
    miss = ", ".join(f"{k}={v}" for k, v in log["missing_before"].items()) or "none"
    conflicts = ", ".join(str(i) for i in log["conflicts"]) or "none"
    return "\n".join(
        [
            "-" * 56,
            f"DATA AUDIT - {name}",
            "-" * 56,
            f"Rows (in -> out) : {log['rows_before']} -> {log['rows_after']}",
            f"Missing before   : {miss}",
            f"Dupes removed    : {log['duplicates_removed']}",
            f"Invalid -> NaN   : {log['invalid_flagged']}",
            f"ID conflicts     : {conflicts} (kept first)",
            f"Imputed          : num={log['num_strategy']} ({log['filled_numeric']}), "
            f"text='Unknown' ({log['filled_text']})",
            "-" * 56,
        ]
    )


def save_text(name, text):
    """Save a report to output/<name>.txt"""
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(f"{OUT_DIR}/{name}.txt", "w", encoding="utf-8") as f:
        f.write(text)


def save_tables(students, sales, sales_group):
    """Save cleaned datasets and report tables as csv files."""
    os.makedirs(OUT_DIR, exist_ok=True)
    students.to_csv(f"{OUT_DIR}/students_clean.csv", index=False)
    sales.to_csv(f"{OUT_DIR}/sales_clean.csv", index=False)
    group_summary(students, "department").to_csv(f"{OUT_DIR}/department_summary.csv")
    students.nlargest(5, "percentage")[["name", "department", "percentage", "grade"]].to_csv(
        f"{OUT_DIR}/top5_students.csv", index=False
    )
    sales_group.to_csv(f"{OUT_DIR}/sales_by_region_category_product.csv")


def main():
    students = load_csv(STUDENTS_CSV)
    sales = load_csv(SALES_CSV)
    depts = load_csv(DEPARTMENTS_CSV)
    load_csv(f"{DATA_DIR}/no_such_file.csv")

    if students is None or sales is None or depts is None:
        print("Ensure required CSV files exist in the 'data/' directory before running.")
        return

    req_students = ["student_id", "name", "department", "gender", "attendance_pct", "city"] + list(SUBJECTS)
    req_sales = ["order_id", "product", "category", "region", "quantity", "unit_price", "order_date"]
    req_depts = ["department", "HOD", "building"]

    if not (
        check_columns(students, req_students, "Students")
        and check_columns(sales, req_sales, "Sales")
        and check_columns(depts, req_depts, "Departments")
    ):
        return

    show_overview(students, "Students")
    show_overview(sales, "Sales")
    print("\nMissing before cleaning (students):")
    print(missing_report(students))

    s_clean, s_log = clean_data(
        students,
        "student_id",
        list(SUBJECTS) + ["attendance_pct"],
        ["name", "department", "gender", "city"],
        valid_ranges={c: (0, 100) for c in SUBJECTS},
        upper_cols=["department"],
    )
    print_cleaning_summary(s_log)

    sales_clean, sales_log = clean_data(
        sales,
        "order_id",
        ["quantity", "unit_price"],
        ["product", "category", "region"],
        valid_ranges={"quantity": (0, 10**6)},
    )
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
    save_tables(s_clean, sales_clean, sales_group)
    print("\nDone—reports & CSVs written to 'output'.")


if __name__ == "__main__":
    main()