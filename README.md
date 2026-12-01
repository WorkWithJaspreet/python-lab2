# Student & Business Data Processing and Reporting System

A console-based Python project that loads student and sales data, cleans it, analyses it with
Python collections, NumPy and Pandas, and prints three reports.

## Requirements
- Python 3.8 or higher
- numpy and pandas

```
pip install numpy pandas
```

## How to run
```
python main.py              # runs the full pipeline and saves reports in output/
python tests/run_tests.py   # runs the test cases and writes tests/test_log.md
```
`main.py` creates the sample csv files in `data/` by itself, so no extra setup is needed.

## Folder structure
```
main.py                 all code (sections: loading, collections, cleaning, pandas, numpy, reports)
data/                   students_dirty/clean.csv, sales_dirty/clean.csv, departments.csv,
                        empty.csv, single_row.csv, identical_rows.csv
output/                 student_report.txt, sales_report.txt, quality_report.txt,
                        csv tables, full_run_output.txt (captured output of a full run)
tests/                  run_tests.py and test_log.md
```

## Features
- Load data from CSV or from a list of dictionaries, with messages for missing/empty files
- Lists, tuples, sets and dictionaries (unique values, frequency count, set operations, sorting with lambda)
- Cleaning: duplicates, same-ID conflicts, missing values (mean / median / zero), invalid marks, text clean-up
- Filtering, sorting, top/bottom N, ranking, groupby with agg, pivot table, crosstab, grade bands with pd.cut
- NumPy: mean, median, std, variance, percentiles, axis=0/1, masking, normalisation, np.where, argsort, np.clip
- Reports: student performance, sales, data quality (printed and saved as .txt), some tables saved as .csv

## Settings
At the top of `main.py`: `PASS_MARK`, `ATTENDANCE_LIMIT`, `NUM_STRATEGY`, `TEXT_STRATEGY`.

## Notes
- The original csv files are never changed, cleaning works on a copy.
- Grade bands: F below 35, E 35-49, D 50-59, C 60-69, B 70-79, A 80-89, A+ 90 and above.
- A student fails if any one subject is below the pass mark (35).
