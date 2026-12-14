# Week 10: Move to a database

**This week your project gains:** a SQLite database (`DATA/app.db`) for users and API data, and the code moves into a package called `app_model`.

The project files are at the root of the repository:

```
CST1510_CW2/
  fetch_data.py
  load_data.py
  app_model/  __init__.py  db.py  schema.py  users.py  records.py
  DATA/       raw.csv  app.db (on your computer only)
```

`auth.py` from Week 9 is replaced by `app_model/users.py`. The two hash functions are copied across unchanged. Run `python load_data.py` from the repository root to fill the database.

---

## Workshop

| Topic |
|---|
| `01 - Connecting and Creating Tables/` (`connect`, `CREATE TABLE`, types) |
| `02 - Inserting and Querying/` (`INSERT`, `SELECT`, `WHERE`, injection, `COUNT` and `GROUP BY`) |
| `03 - Updating, Deleting and the Safe Pattern/` (`UPDATE`, `DELETE`, `with`) |
| `04 - Migrating Real Data In/` (CSV files into tables with pandas, `rowid`, `read_sql`) |
| `05 - Splitting Code into a Package/` (modules, `__init__.py`, imports; needed for the `app_model` package) |

## Lab

Do `LAB/W10_SQL_Basics.ipynb` first (plain SQL, no Python). Then `LAB/W10_Lab.ipynb`. Run `python load_data.py` from the repository root before Step 7.

| Part | |
|---|---|
| Steps 1 to 3 | `sqlite3` in Python, `?` placeholders, functions that take `conn` |
| Step 4 | pandas: `to_sql` and `read_sql` |
| Step 5 | build the `app_model` package: `db.py`, `schema.py`, `users.py`, `records.py` |
| Steps 6 to 8 | `load_data.py`, check everything, keep the database private, commit |

## Folder

| | |
|---|---|
| Repository root | the Week 10 project files and `app_model` package |
| `LAB/` | the step-by-step notebooks |
| `0x - topic folders` | walkthrough notebooks |
