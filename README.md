# DSS Project - Decision Matrix + Decision Tree

## Run
```
pip install -r requirements.txt
streamlit run app.py
```
## Verify the code against the lecture
```
python test_core.py
```
## Files
- `dss_core.py`  calculation engine (Decision Matrix + Decision Tree) - no UI
- `presets.py`   case study + lecture examples with their known answers
- `app.py`       Streamlit interface (modules A-D from the project PDF)
- `test_core.py` proves the code reproduces the lecture numbers

## Tie-break (new)
If two alternatives tie on the final result, tab B lets you choose the rule:
- Decision Matrix: Auto (heaviest criterion first), Off (only report), or "By criterion: X" (higher score on X wins).
- Decision Tree: Auto (lowest risk -> worst case -> cost), Off, or one of: lowest risk, highest worst/best-case net gain, lowest cost, highest EV.
Try the "Tie demo" examples in tab B.

## Nexora Team edition (UI + start-up changes)
- **Login first**: sign in / create a company account with an email, or "Continue as guest". Accounts are stored hashed in `users.json` (created on first sign-up; on hosts with an ephemeral disk such as Streamlit Cloud it resets on redeploy). `python test_auth.py` checks it.
- **Empty by default**: the problem and all tables start blank so the user enters their own problem. Every ready example is still there: tab A "Load the case study", and tab B "Load an example" (lecture exercises, tie demos, case study).
- **Team name is fixed**: Nexora Team.
- New look (peach style) with hand-drawn style icons: `ui_kit.py`; account logic: `auth.py`; icon: `assets/favicon.png`.
