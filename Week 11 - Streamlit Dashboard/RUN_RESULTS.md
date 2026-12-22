# Week 11 run results

Checks were run from the `CST1510_CW2` project folder with the local `.venv` on 22 December 2026.

## Lab notebook

`LAB/W11_Lab.ipynb` was executed with the project Python kernel. Its three code cells completed and their useful outputs are saved in the notebook:

- Project folder check: passed.
- Week 10 user code check: passed.
- Database check: passed; 500 records were loaded from `DATA/raw.csv` into the local `DATA/app.db`.
- The practice app and session state files were saved under the ignored `practice/` folder as the lab describes.

## Topic walkthroughs

The topic notebooks contain Streamlit examples for reading. They explicitly direct students to run the matching `examples/` Python files with `streamlit run`, because notebook execution does not provide Streamlit's page context. I briefly checked this in Topic 1: Jupyter showed Streamlit's bare-mode warning rather than a page, so I cleared that temporary output and left the walkthrough cells in the lecturer's intended form.

All nine runnable Streamlit apps in Topics 1–4 rendered through Streamlit's app runner without app exceptions:

- Topic 1: `01_your_first_app.py`, `02_widgets_and_reruns.py`
- Topic 2: `01_displaying_data.py`, `02_input_widgets_and_filtering.py`, `03_more_widgets_and_charts.py`
- Topic 3: `01_forms_and_session_state.py`, `02_protecting_a_page.py`
- Topic 4: `01_layout_and_caching.py`, `03_multipage_app/app.py`

The plain Python deployment and secrets example also ran and printed its intended deployment guidance. The first Streamlit example is currently running at `http://localhost:8501/` and its rendered output is visible in the browser.

## Project checks

- `python -m unittest discover -s tests -v`: **17 tests passed**.
- The main Streamlit app and the Data, Dashboard and Manage pages rendered without app exceptions in the earlier AppTest run.

App runner checks confirm rendering and absence of app exceptions. They do not replace manually trying every form and control in a browser.
