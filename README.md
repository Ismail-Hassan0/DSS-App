📊 Decision Support System (DSS) — Nexora Team Edition

Python Streamlit Pandas Plotly

An interactive, end-to-end Decision Support System (DSS) built with Python & Streamlit that transforms complex business dilemmas into clear, mathematically justified, and visually explained strategic decisions.

The bakery case is only an example: you can enter your own alternatives, criteria, weights, costs and probabilities and apply both techniques to your own decision.

🔗 Live demo: https://dss-app-56appaoxv5ix3ct2ouqhjuz.streamlit.app/

🎯 Business Case Study: Bakery Chain Expansion

A small bakery chain owner (Golden Wheat Bakeries) needs to expand the business and faces three strategic alternatives:

Open a New Branch
Launch Online Delivery Service
Do Nothing (Status Quo)

Because each option carries vastly different upfront investments, operational risks, launch timelines, and expected financial payoffs, intuition alone isn't enough—requiring a structured analytical approach.

🧠 Methodology & Why Two Techniques?

Our Decision Support Systems coursework covered six core decision-making methodologies:

Decision Matrix (Weighted Scoring Model)
Decision Analysis under Uncertainty & Risk (Payoff Table: Maximax, Maximin, Minimax Regret, EMV)
Decision Tree (Expected Monetary Value & Roll-Back)
AHP (Analytical Hierarchy Process)
TOPSIS
Monte Carlo Simulation
Why We Selected Decision Matrix + Decision Tree

Real-world business expansion involves both qualitative/multi-criteria trade-offs and financial uncertainty. Combining these two complementary techniques provides a 360-degree evaluation:

Technique	Decision Environment	How It Works	Formula
1. Decision Matrix	Certainty (Clear criteria & weights)	Assigns weights to business criteria, scores each alternative, and selects the highest weighted sum.	$$\text{Total Score} = \sum (w_j \times s_{ij})$$
2. Decision Tree	Risk (Known probabilities)	Models chance events with probabilities, rolls back Expected Value (EV), and subtracts initial cost.	$$\text{Net Gain} = \sum (p_k \times \text{Payoff}_k) - \text{Cost}$$

Robust Decision Principle: When both independent techniques converge on the exact same alternative, the decision is considered robust. In our bakery expansion case study, both models independently recommended: Open a New Branch.

✨ Key Application Features
🔐 Authentication & Guest Mode: Secure company account creation and sign-in (PBKDF2-HMAC-SHA256 hashed storage) alongside a one-click Continue as Guest option.
🧭 Four-Step Guided Workflow:
Module A — Problem Definition: Define company context, business problem, decision goals, or load the pre-built Bakery Case Study in one click.
Module B — Interactive Data Input: Live editable tables (st.data_editor) to add/remove criteria, alternatives, costs, and chance outcomes—plus 10+ built-in presets (lecture exercises & tie-breaking demos).
Module C — Technique Execution & Visualization: Instant recalculation upon editing any weight, score, or probability; step-by-step mathematical breakdowns; stacked bar charts; and interactive visual Decision Trees.
Module D — Results & Final Recommendation: Automated cross-technique agreement check, plain-English explanations of why the winning option won, side-by-side rankings, and Excel report export (.xlsx).
⚖️ Smart Tie-Breaking Engine: Customizable tie-resolution rules for both techniques (e.g., heaviest criterion first, lowest risk/standard deviation, highest worst-case net gain, or lowest cost).
🖼️ Application Screenshots
1. Login & Workspace Entry

Login Screen

2. Module A — Problem Definition & Overview

Problem Definition

3. Module B — Interactive Data Input & Tie-Break Rules

Data Input Tables

4. Module C — Decision Matrix & Decision Tree Visualizations
Decision Matrix Breakdown	Interactive Decision Tree
Decision Matrix	Decision Tree
5. Module D — Final Recommendation & Excel Export

Final Results

🗂️ Project Architecture
text
├── app.py               # Main Streamlit UI (Modules A–D, custom CSS theme, Plotly charts)
├── dss_core.py          # Core analytical & validation engine (Matrix, Tree, Tie-Breaker, Explanations)
├── presets.py           # Case study dataset, lecture exercises, and tie-breaking demo presets
├── auth.py              # User authentication & PBKDF2 password hashing module
├── ui_kit.py            # Custom SVG illustrations, icons, and visual badges
├── test_core.py         # Automated unit & regression tests verifying calculations against lecture solutions
├── test_auth.py         # Automated tests for authentication & security validation
├── requirements.txt     # Python dependencies
├── flowchart.drawio     # Application flowchart
├── screenshots/         # README screenshots
└── assets/              # Application favicon and static assets
🚀 Getting Started
1. Clone the Repository
bash
git clone https://github.com/Ismail-Hassan0/Decision_Support_System-App.git
cd Decision_Support_System-App
2. Install Dependencies
bash
pip install -r requirements.txt
3. Run the Application
bash
streamlit run app.py
4. Run Automated Verification Tests

Verify that the calculation engine reproduces all known lecture solutions and passes regression checks:

bash
python test_core.py
python test_auth.py
👥 Team

Developed by Nexora Team for the Decision Support Systems course (2026–2027):

Shahd Mohamed Mohamed Awad
Omar Talal Qubaisi Darwish
Ismail Samir Elsayed Hassan
