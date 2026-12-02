# Test Log

| TC | Date | Module | Input used | Expected | Actual | Pass/Fail | Notes / Bug fixed |
|---|---|---|---|---|---|---|---|
| TC-01 | 2026-12-02 | Loading | Valid CSV | DF loaded; shape shown | shape (21, 9) | Pass | |
| TC-02 | 2026-12-02 | Loading | Wrong path | Error msg, no crash | File not found: data/wrong_path.csv | Pass | |
| TC-03 | 2026-12-02 | Loading | Empty file | 'File is empty' msg | File is empty: data/empty.csv | Pass | |
| TC-04 | 2026-12-02 | Cleaning | 20 rows, 2 exact dupes | 18 rows left | 20 -> 18 rows | Pass | |
| TC-05 | 2026-12-02 | Cleaning | 3 missing marks, median | No NaN left | leftover NaN: 0, filled: 5, med: 72.0 | Pass | |
| TC-06 | 2026-12-02 | Cleaning | Mark = 105 | Flagged, set to NaN | flagged: 1, max maths: 67.0 | Pass | |
| TC-07 | 2026-12-02 | Collections | Repeated depts list | Unique set | {'CSE', 'MECH', 'ECE'} | Pass | |
| TC-08 | 2026-12-02 | Collections | Dept counts | Matches manual count | {'CSE': 3, 'ECE': 2, 'MECH': 1} | Pass | |
| TC-09 | 2026-12-02 | Filtering | maths > 80 | Only maths > 80 | 5 rows, min=81.0 | Pass | |
| TC-10 | 2026-12-02 | Filtering | No match filter | 'No matching records' | got No matching records | Pass | |
| TC-11 | 2026-12-02 | Sorting | Total desc | Highest total first | top total=267.0 | Pass | |
| TC-12 | 2026-12-02 | Sorting | Multi-col sort | Ordered inside dept | dept asc, total desc per dept | Pass | |
| TC-13 | 2026-12-02 | Grouping | Group by dept | Counts match rows | sum=19 vs rows=19 | Pass | |
| TC-14 | 2026-12-02 | Frequency | Normalized value_counts | Sums to 100% | pct sum=100.00 | Pass | |
| TC-15 | 2026-12-02 | NumPy | 2x3 marks array | Sums 210/250, means 85/77.5/67.5 | sums [210, 250], means [85.0, 77.5, 67.5] | Pass | |
| TC-16 | 2026-12-02 | NumPy | Mask marks < 35 | Only failing scores | below 35: [30, 34] | Pass | |
| TC-17 | 2026-12-02 | NumPy | np.clip(marks + 5, 0, 100) | Capped at 100 | max after clip: 100 | Pass | |
| TC-18 | 2026-12-02 | Pandas | pd.cut grades | 90->A+, 35->E, 34->F | 90->A+, 35->E, 34->F | Pass | |
| TC-19 | 2026-12-02 | Reporting | Empty df | 'No data available' | No data available | Pass | |
| TC-20 | 2026-12-02 | Reporting | Full run | Report files created | main ran, txt reports present | Pass | |
| TC-21 | 2026-12-02 | Edge case | Single row | Report works on 1 row | 1 row report ok | Pass | |
| TC-22 | 2026-12-02 | Edge case | 5 identical rows | Deduplicated to 1 row | 5 -> 1 row | Pass | |
| TC-23 | 2026-12-02 | Cleaning | Conflicting ID 115 | 115 in conflicts | conflicts: [115] | Pass | |

**Total: 23 test cases, 23 passed, 0 failed.**
