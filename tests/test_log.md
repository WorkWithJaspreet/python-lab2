# Test Log

| TC | Date | Module | Input used | Expected | Actual | Pass/Fail | Notes / Bug fixed |
|---|---|---|---|---|---|---|---|
| TC-01 | 2026-11-28 | Loading | Valid CSV | DataFrame loaded; shape displayed | loaded shape (21, 9) | Pass | |
| TC-02 | 2026-11-28 | Loading | Wrong path | Error message, no crash | File not found: data/wrong_path.csv | Pass | |
| TC-03 | 2026-11-28 | Loading | Empty file | 'File is empty' message | File is empty: data/empty.csv | Pass | |
| TC-04 | 2026-11-28 | Cleaning | 20 rows with 2 exact duplicates | 18 rows remain | 20 rows -> 18 rows | Pass | |
| TC-05 | 2026-11-28 | Cleaning | 3 missing marks, strategy = median | No NaN remain | NaN left: 0, filled: 5, median used: 72.0 | Pass | |
| TC-06 | 2026-11-28 | Cleaning | Mark = 105 | Flagged invalid, treated as missing | flagged: 1, max maths after: 67.0 | Pass | |
| TC-07 | 2026-11-28 | Collections | Departments list with repeats | Set has unique values only | {'MECH', 'CSE', 'ECE'} | Pass | |
| TC-08 | 2026-11-28 | Collections | Frequency of departments | Counts equal manual counts | {'CSE': 3, 'ECE': 2, 'MECH': 1} | Pass | |
| TC-09 | 2026-11-28 | Filtering | maths > 80 | Only rows with maths above 80 | 5 rows, min maths = 81.0 | Pass | |
| TC-10 | 2026-11-28 | Filtering | Condition matches nothing | 'No matching records' | printed: No matching records | Pass | |
| TC-11 | 2026-11-28 | Sorting | Total descending | First row has highest total | first row total = 267.0 | Pass | |
| TC-12 | 2026-11-28 | Sorting | Multi-column sort | Correct order within each department | departments A-Z, totals high to low inside each | Pass | |
| TC-13 | 2026-11-28 | Grouping | Group by department | Counts add up to total rows | group counts sum = 19, rows = 19 | Pass | |
| TC-14 | 2026-11-28 | Frequency | value_counts(normalize=True) | Percentages sum to 100% | sum of percentages = 100.00 | Pass | |
| TC-15 | 2026-11-28 | NumPy | [[80,70,60],[90,85,75]] | Row sums 210, 250; col means 85, 77.5, 67.5 | row sums [210, 250], column means [85.0, 77.5, 67.5] | Pass | |
| TC-16 | 2026-11-28 | NumPy | Boolean mask marks < 35 | Only failing scores | failing scores: [30, 34] | Pass | |
| TC-17 | 2026-11-28 | NumPy | np.clip(marks + 5, 0, 100) | No value above 100 | max after grace marks = 100 | Pass | |
| TC-18 | 2026-11-28 | Pandas | Grade via pd.cut | 90 -> A+, 35 -> E, 34 -> F | 90 -> A+, 35 -> E, 34 -> F | Pass | |
| TC-19 | 2026-11-28 | Reporting | Empty DataFrame | 'No data available' | No data available | Pass | |
| TC-20 | 2026-11-28 | Reporting | Full run | All reports generated without errors | main() finished, 3 report files created | Pass | |
| TC-21 | 2026-11-28 | Edge case | Single-row dataset | No division / statistics error | single row: report generated, no error | Pass | |
| TC-22 | 2026-11-28 | Edge case | All-identical rows | Only one row remains | 5 identical rows -> 1 row | Pass | |
| TC-23 | 2026-11-28 | Cleaning | Same ID, different marks | Conflict listed in quality report | conflicting ids: [115] | Pass | |

**Total: 23 test cases, 23 passed, 0 failed.**