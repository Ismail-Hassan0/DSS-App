"""Run:  python test_core.py   -> checks the code against the lecture's solved examples."""
import ast
from pathlib import Path

import numpy as np
import pandas as pd

from dss_core import NONE, decision_matrix, decision_tree, explain_matrix, validate_matrix, validate_tree
from presets import MATRIX_PRESETS, TREE_PRESETS, matrix_frames, tree_frames


def _load_sync_scores():
    """Extract sync_scores from app.py without executing Streamlit UI code."""
    src = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "sync_scores":
            mod = ast.Module(body=[node], type_ignores=[])
            ns = {"pd": pd, "np": np}
            exec(compile(mod, filename="app.py", mode="exec"), ns)
            return ns["sync_scores"]
    raise RuntimeError("sync_scores not found in app.py")


def run():
    ok = True
    print("=== DECISION MATRIX ===")
    for name, p in MATRIX_PRESETS.items():
        crit, sc = matrix_frames(name)
        w = pd.Series(crit["Weight"].values, index=crit["Criterion"])
        s = sc.set_index("Alternative")
        assert not validate_matrix(w, s, 5), name
        res = decision_matrix(w, s, max_score=5)
        good = all(abs(res["total"][a] - v) < 1e-9 for a, v in p["expected"].items())
        ok &= good
        print(f"{'PASS' if good else 'FAIL'}  {name:48s} winner = {res['winner']:<24s} totals = {res['total'].to_dict()}")

    print("\n=== DECISION TREE ===")
    for name, p in TREE_PRESETS.items():
        opts, outs = tree_frames(name)
        assert not validate_tree(opts, outs), name
        res = decision_tree(opts, outs)
        good = all(abs(res["table"]["Net gain"][o] - v) < 1e-6 for o, v in p["expected"].items())
        ok &= good
        print(f"{'PASS' if good else 'FAIL'}  {name:48s} winner = {res['winner']:<24s} net = {res['table']['Net gain'].to_dict()}")

    # validation checks
    opts, outs = tree_frames("Case study - Bakery expansion (team problem)")
    outs.loc[0, "Probability"] = 0.5   # now 0.5 + 0.3 != 1
    bad = validate_tree(opts, outs)
    print("\nValidation catches bad probabilities:", bool(bad), "->", bad)
    ok &= bool(bad)

    # ---- tie-break tests
    print("\n=== TIE-BREAK ===")
    w = pd.Series({"A": 5, "B": 3, "C": 2})
    sc = pd.DataFrame({"A": [4, 2], "B": [2, 4], "C": [3, 5]}, index=["x", "y"])      # both total 32
    r_auto = decision_matrix(w, sc)                  # heaviest criterion A first -> x (4 > 2)
    r_b = decision_matrix(w, sc, "B")                # criterion B first -> y (4 > 2)
    r_none = decision_matrix(w, sc, NONE)
    t1 = (r_auto["winner"] == "x" and r_b["winner"] == "y" and not r_none["tie"]["resolved"] and r_auto["tie"]["tied"] == ["x", "y"])
    print("PASS" if t1 else "FAIL", " matrix tie: auto->x, by 'B'->y, none->unresolved")
    opts = pd.DataFrame({"Option": ["Risky", "Safe"], "Cost": [100.0, 50.0]})
    outs = pd.DataFrame([("Risky", "H", 0.5, 300.0), ("Risky", "L", 0.5, 100.0), ("Safe", "Sure", 1.0, 150.0)],
                        columns=["Option", "Outcome", "Probability", "Payoff"])        # both net gain = 100
    a, b, c = decision_tree(opts, outs), decision_tree(opts, outs, "Highest best-case net gain"), decision_tree(opts, outs, NONE)
    t2 = (a["winner"] == "Safe" and b["winner"] == "Risky" and not c["tie"]["resolved"])
    print("PASS" if t2 else "FAIL", " tree tie: auto(lowest risk)->Safe, best-case->Risky, none->unresolved")
    ok &= bool(t1 and t2)

    # ---- bug-fix regression tests
    print("\n=== BUG-FIX TESTS ===")
    # 1 & 2: float rounding before ranking/winner + max_score parameter
    w_f = pd.Series({"A": 0.1, "B": 0.1})
    sc_f = pd.DataFrame({"A": [2, 5], "B": [4, 1]}, index=["x", "y"], dtype=float)
    assert decision_matrix(w_f, sc_f)["winner"] == "y"
    assert decision_matrix(w_f, sc_f, max_score=10)["max_possible"] == 2.0

    # 7: criterion named "none" does not disable tie-break
    w_n = pd.Series({"none": 5.0, "other": 1.0})
    sc_n = pd.DataFrame({"none": [2.0, 5.0], "other": [5.0, 1.0]}, index=["alt1", "alt2"])
    r_n = decision_matrix(w_n, sc_n, "none")
    assert r_n["tie"]["resolved"] and r_n["winner"] == "alt2"

    # 8: validate_tree message for 0.999 does not round to 1.00
    o_p = pd.DataFrame({"Option": ["Opt1"], "Cost": [10.0]})
    u_p = pd.DataFrame([
        ("Opt1", "a", 0.333, 100.0),
        ("Opt1", "b", 0.333, 100.0),
        ("Opt1", "c", 0.333, 100.0),
    ], columns=["Option", "Outcome", "Probability", "Payoff"])
    errs_p = validate_tree(o_p, u_p)
    assert errs_p and "0.999" in errs_p[0] and "1.00" not in errs_p[0]

    # 9: explain_matrix escapes HTML in alternative/criterion names
    w_h = pd.Series({"A & B": 2.0})
    sc_h = pd.DataFrame({"A & B": [4.0, 2.0]}, index=["<b>X</b>", "Y"])
    res_h = decision_matrix(w_h, sc_h)
    exp_h = explain_matrix(res_h, w_h)
    assert "&lt;b&gt;X&lt;/b&gt;" in exp_h and "A &amp; B" in exp_h

    # 10: p=0 outcome excluded from worst/best case
    o_z = pd.DataFrame({"Option": ["OptA", "OptB"], "Cost": [1.0, 1.0]})
    u_z = pd.DataFrame([
        ("OptA", "Sure", 1.0, 101.0),      # net = 100, worst = 100
        ("OptA", "Impossible", 0.0, -500.0),
        ("OptB", "Win", 0.5, 201.0),       # net = 100, worst = -1
        ("OptB", "Lose", 0.5, 0.0),
    ], columns=["Option", "Outcome", "Probability", "Payoff"])
    r_z = decision_tree(o_z, u_z, "Highest worst-case net gain")
    assert r_z["table"].loc["OptA", "Worst-case net"] == 100.0
    assert r_z["winner"] == "OptA"

    # 5: sync_scores delete middle column, rename, add
    sync_scores = _load_sync_scores()
    live_df = pd.DataFrame({
        "Alternative": ["Alt1", "Alt2"],
        "C1": [1.0, 2.0],
        "C2": [3.0, 4.0],
        "C3": [5.0, 6.0],
        "C4": [7.0, 8.0],
    })
    # delete C2 in the middle
    deleted_mid = sync_scores(live_df, ["C1", "C3", "C4"])
    assert list(deleted_mid["C3"]) == [5.0, 6.0]
    assert list(deleted_mid["C4"]) == [7.0, 8.0]
    # rename C3 -> C3_new (same length)
    renamed = sync_scores(live_df, ["C1", "C2", "C3_new", "C4"])
    assert list(renamed["C3_new"]) == [5.0, 6.0]
    # add new criterion C5 -> default NaN
    added = sync_scores(live_df, ["C1", "C2", "C3", "C4", "C5"])
    assert added["C5"].isna().all()

    print("PASS  all bug-fix regression tests")

    print("\nALL TESTS PASSED" if ok else "\nSOME TESTS FAILED")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    run()