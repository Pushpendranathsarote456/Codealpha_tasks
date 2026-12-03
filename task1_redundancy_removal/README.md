# Task 1: Data Redundancy Removal System

Checks every incoming record against the existing database and only adds data that is unique and verified.

## How it works
1. **Validate:** rejects records with a missing name, invalid email, or phone without 10 digits.
2. **Normalize:** lowercases text, strips symbols, and keeps the last 10 digits of phones, so differently formatted copies of the same record look identical.
3. **Exact check:** a SHA-256 fingerprint with a UNIQUE database constraint blocks identical records.
4. **Similarity check:** fuzzy name matching (rapidfuzz) plus email and phone comparison.
5. **Classify:**
   - **redundant:** same person, blocked
   - **false positive:** looks similar but is a different person, added
   - **unique:** nothing similar, added
   - **invalid:** failed validation, rejected
6. **Log:** every decision and its reason is saved in a `review_log` table.

## Efficiency
- Indexes on email and phone
- Only possible matches are fetched from the database, not the whole table

## Files
- `db.py`: database tables
- `cleaning.py`: validation and normalization
- `deduplicator.py`: duplicate detection and classification
- `main.py`: loads a CSV file and prints a summary report
- `test_dedup.py`: 8 unit tests
- `sample_data.csv`: sample input (20 rows)

## Run
    pip install rapidfuzz
    python main.py
    python test_dedup.py

## Sample result (20 rows)
| Status | Count |
|---|---|
| unique | 10 |
| false positive | 2 |
| redundant | 5 |
| invalid | 3 |

Running the same file twice adds nothing new: the database stays at 12 rows.

## Task requirements covered
- Identifies and classifies data as redundant or false positive
- Validation mechanism checks new data against existing data
- Prevents duplicate data from entering the database
- Appends only unique, verified entries
- Improves accuracy and efficiency by avoiding redundancy