"""
presets.py - ready-made problems. No real data: every number comes from the
lecture examples (with their known answers) or from the team's case study.
"""
import pandas as pd

CASE_NAME = "Golden Wheat Bakeries"

# ---------------------------------------------------------------- MATRIX
# Each preset: weights (criterion -> weight), alternatives, scores, expected totals.
MATRIX_PRESETS = {
    "Case study - Bakery expansion (team problem)": {
        "weights": {"Profit potential": 5, "Investment cost": 2, "Risk": 3, "Time to launch": 1, "Brand presence": 4},
        "scores": {  # alternative: [scores in the same order as weights]
            "Open a new branch": [5, 2, 3, 2, 5],
            "Launch online delivery": [4, 4, 3, 4, 3],
            "Do nothing": [1, 5, 5, 5, 1],
        },
        "expected": {"Open a new branch": 60, "Launch online delivery": 53, "Do nothing": 39},
    },
    "Tie demo - two options tie (32 vs 32)": {
        "weights": {"Quality": 5, "Cost": 3, "Speed": 2},
        "scores": {"Option A": [4, 2, 3], "Option B": [2, 4, 5], "Option C": [3, 3, 2]},
        "expected": {"Option A": 32, "Option B": 32, "Option C": 28},
    },
    "Lecture Ex.1 - Laptop selection": {
        "weights": {"Price": 5, "Battery life": 4, "Performance": 3},
        "scores": {"Laptop 1": [4, 5, 5], "Laptop 2": [2, 2, 4], "Laptop 3": [3, 2, 4], "Laptop 4": [5, 4, 3]},
        "expected": {"Laptop 1": 55, "Laptop 2": 30, "Laptop 3": 35, "Laptop 4": 50},
    },
    "Lecture Ex.2 - Khalil Pharmacy vendors": {
        "weights": {"Quality": 5, "Cost": 4, "Payment options": 3, "Reliability": 2, "Location": 1},
        "scores": {
            "Vendor 1": [1, 5, 5, 2, 1], "Vendor 2": [4, 1, 2, 3, 3],
            "Vendor 3": [3, 4, 1, 4, 2], "Vendor 4": [5, 3, 1, 4, 4],
        },
        "expected": {"Vendor 1": 45, "Vendor 2": 39, "Vendor 3": 44, "Vendor 4": 52},
    },
    "Lecture Ex.3 - Uber car-leasing partner": {
        "weights": {"Down payment": 3, "Monthly installment": 4, "Insurance fee": 2, "Contract flexibility": 5},
        "scores": {
            "Partner A": [2, 1, 2, 1], "Partner B": [1, 2, 1, 2],
            "Partner C": [3, 2, 2, 3], "Partner D": [4, 1, 1, 4],
        },
        "expected": {"Partner A": 19, "Partner B": 23, "Partner C": 36, "Partner D": 38},
    },
    "Lecture Ex.4 - Uber driver hub location": {
        "weights": {"Near hot zones": 5, "Parking": 4, "Rent": 3, "Access": 2},
        "scores": {
            "Smouha": [5, 4, 2, 4], "Sidi Gaber": [4, 3, 3, 5],
            "Moharram Bek": [3, 5, 4, 3], "Mansheya": [2, 1, 3, 4],
        },
        "expected": {"Smouha": 55, "Sidi Gaber": 51, "Moharram Bek": 53, "Mansheya": 31},
    },
}

# ---------------------------------------------------------------- TREE
# options: name -> cost ; outcomes: list of (option, outcome label, probability, payoff)
TREE_PRESETS = {
    "Case study - Bakery expansion (team problem)": {
        "currency": "\u00a3",
        "options": {"Open a new branch": 400000, "Launch online delivery": 250000, "Do nothing": 0},
        "outcomes": [
            ("Open a new branch", "High sales", 0.7, 950000),
            ("Open a new branch", "Low sales", 0.3, 500000),
            ("Launch online delivery", "High sales", 0.5, 800000),
            ("Launch online delivery", "Low sales", 0.5, 400000),
        ],
        "expected": {"Open a new branch": 415000, "Launch online delivery": 350000, "Do nothing": 0},
    },
    "Tie demo - equal net gain, different risk": {
        "currency": "\u00a3",
        "options": {"Risky project": 100, "Safe project": 50, "Do nothing": 0},
        "outcomes": [
            ("Risky project", "High", 0.5, 300),
            ("Risky project", "Low", 0.5, 100),
            ("Safe project", "Sure result", 1.0, 150),
        ],
        "expected": {"Risky project": 100, "Safe project": 100, "Do nothing": 0},
    },
    "Lecture Ex.2 - Loyalty card vs price cut": {
        "currency": "\u00a3",
        "options": {"Launch loyalty card": 500000, "Cut prices": 300000, "Do nothing": 0},
        "outcomes": [
            ("Launch loyalty card", "High", 0.6, 1000000),
            ("Launch loyalty card", "Low", 0.4, 750000),
            ("Cut prices", "High", 0.8, 800000),
            ("Cut prices", "Low", 0.2, 500000),
        ],
        "expected": {"Launch loyalty card": 400000, "Cut prices": 440000, "Do nothing": 0},
    },
    "Lecture Ex.3 - Uber enters Tanta": {
        "currency": "EGP ",
        "options": {"Launch UberX": 2000000, "Launch Uber Moto": 500000, "Don't launch": 0},
        "outcomes": [
            ("Launch UberX", "High demand", 0.6, 4000000),
            ("Launch UberX", "Low demand", 0.4, 1000000),
            ("Launch Uber Moto", "High demand", 0.6, 1600000),
            ("Launch Uber Moto", "Low demand", 0.4, 900000),
        ],
        "expected": {"Launch UberX": 800000, "Launch Uber Moto": 820000, "Don't launch": 0},
    },
}


# ---------------------------------------------------------------- converters
def matrix_frames(name: str):
    """-> (criteria_df[Criterion, Weight], scores_df[Alternative + one col per criterion])"""
    p = MATRIX_PRESETS[name]
    crit = pd.DataFrame({"Criterion": list(p["weights"]), "Weight": [float(v) for v in p["weights"].values()]})
    scores = pd.DataFrame(
        [[alt] + [float(x) for x in vals] for alt, vals in p["scores"].items()],
        columns=["Alternative"] + list(p["weights"]),
    )
    return crit, scores


def tree_frames(name: str):
    """-> (options_df[Option, Cost], outcomes_df[Option, Outcome, Probability, Payoff])"""
    p = TREE_PRESETS[name]
    opts = pd.DataFrame({"Option": list(p["options"]), "Cost": [float(v) for v in p["options"].values()]})
    outs = pd.DataFrame(p["outcomes"], columns=["Option", "Outcome", "Probability", "Payoff"]).astype(
        {"Probability": float, "Payoff": float}
    )
    return opts, outs
