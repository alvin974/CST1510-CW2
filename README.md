# CST1510_CW2 – Week 8

Week 8 project files. `fetch_data.py` downloads USGS earthquake data and saves the cleaned data to `DATA/raw.csv`.

Run from this folder with `python fetch_data.py` (or `python3 fetch_data.py` on macOS). Install dependencies with `python -m pip install requests pandas`.
## Week 10 – Move the project to SQLite

The project now stores users and fetched records in SQLite. Run `python load_data.py` from this folder to create and fill `DATA/app.db`. The database and `DATA/users.txt` are local files and are excluded by `.gitignore`.

The completed Week 10 walkthroughs, lab, examples, and instructor demo are in `Week 10 - SQL, Properly/`.
