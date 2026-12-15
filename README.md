# jrba-programmer-URK23CS1129

## Vaigai Parcel Service (VPS)

Python command-line application for Vaigai Parcel Service (Tiruchirappalli hub) covering core algorithms, OOP parcel and hub modeling, messy CSV booking validation, JSON reporting, and shortest van-route planning across central Tamil Nadu.

## Setup and How to Run

1. Create and activate the virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Run the benchmark (Task 1):

   ```powershell
   python bench.py
   ```

4. Run the test suite:

   ```powershell
   python -m pytest -v
   ```

## CLI Commands (`vps.py`)

Run all commands from the repository root folder:

| Command | What it does | Exit codes |
| --- | --- | --- |
| `python vps.py summary <bookings.csv>` | Validates bookings from CSV and prints valid count, rejected count, total charge, and service breakdown (A–Z). | `0` on success; `1` if file is missing. |
| `python vps.py export <bookings.csv> <output.json>` | Writes `valid_count`, `rejected`, `total_charge`, and `parcels` to JSON (creating missing parent folders). | `0` on success; `1` if file is missing. |
| `python vps.py route <from> <to> [--roads <file>]` | Finds the shortest route using Dijkstra's algorithm (`data/roads.csv` by default) or reports no route. | `0` if route found or unreachable; `1` on unknown town or missing roads file. |
