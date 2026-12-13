"""
dss_core.py  -  the "brain" of the DSS (no UI code here).

Two techniques from the course (Lecture 4):
  1) Decision Matrix (Weighted Scoring Model)  -> decision under CERTAINTY
        Weighted score of an alternative = sum( weight_j x score_ij )
        Highest total wins.
  2) Decision Tree (Expected Monetary Value)   -> decision under RISK
        EV(option)       = sum( probability_k x payoff_k )
        Net gain(option) = EV - cost
        Highest net gain wins ("Do nothing" is always an option, net gain = 0).

Everything is written with plain Python/pandas so that it can be explained
line by line in front of the doctor.
"""
from __future__ import annotations

import html

import numpy as np
import pandas as pd

PROB_TOL = 1e-6  # tolerance when checking that probabilities add up to 1


# ----------------------------------------------------------------------------
# 1) DECISION MATRIX
# ----------------------------------------------------------------------------
def validate_matrix(weights: pd.Series, scores: pd.DataFrame, max_score: float):
    """Return a list of error messages (empty list = input is valid)."""
    errors = []
    if len(scores) < 2:
        errors.append("Add at least 2 alternatives.")
    if len(weights) < 1:
        errors.append("Add at least 1 criterion.")
    if weights.isna().any() or scores.isna().any().any():
        errors.append("There are empty cells - fill every weight and score.")
        return errors
    if (weights < 0).any():
        errors.append("Weights cannot be negative.")
    if weights.sum() <= 0:
        errors.append("The sum of weights must be greater than 0.")
    if ((scores < 0) | (scores > max_score)).any().any():
        errors.append(f"Scores must be between 0 and {max_score:g}.")
    if scores.index.duplicated().any():
        errors.append("Alternative names must be unique.")
    return errors


TIE_TOL = 1e-9
AUTO = "__auto__"
NONE = "__none__"


def _top_tied(values: pd.Series) -> list:
    """Names whose value equals the best value (within tolerance)."""
    best = values.max()
    return list(values[(values - best).abs() <= TIE_TOL].index)


def _tie_break(tied, table, sequence, label=lambda c: c):
    """
    Narrow `tied` step by step. `sequence` = [(column, ascending, text), ...].
    Returns (remaining names, log lines, rule_text_that_resolved_it_or_None).
    """
    log, rule = [], None
    for col, asc, text in sequence:
        vals = table.loc[tied, col]
        best = vals.min() if asc else vals.max()
        keep = list(vals[(vals - best).abs() <= TIE_TOL].index)
        log.append(
            f"{text}: "
            + ", ".join(f"{n} = {vals[n]:g}" for n in tied)
            + (f"  \u2192  {', '.join(keep)}" if len(keep) < len(tied) else "  \u2192  still tied")
        )
        tied = keep
        if len(tied) == 1:
            rule = text
            break
    return tied, log, rule


def decision_matrix(
    weights: pd.Series,
    scores: pd.DataFrame,
    tie_rule: str = AUTO,
    max_score: float | None = None,
) -> dict:
    """
    weights  : Series    index = criteria names, values = weights
    scores   : DataFrame index = alternatives,   columns = criteria names
    tie_rule : AUTO  -> if totals tie, compare scores on the heaviest criterion first, then the next ...
               NONE  -> do not break ties (the tie is only reported)
               "<criterion name>" -> compare that criterion first (higher score wins), then fall back to AUTO order
    max_score: optional scale ceiling for max_possible; falls back to max entered score if None.
    """
    weights = weights.astype(float)
    scores = scores[weights.index].astype(float)

    weighted = scores.mul(weights, axis=1)          # weight x score, cell by cell
    total = weighted.sum(axis=1).round(9)           # sum over criteria, normalized for float noise

    by_weight = list(weights.sort_values(ascending=False, kind="stable").index)
    if tie_rule in weights.index:
        seq_names = [tie_rule] + [c for c in by_weight if c != tie_rule]
    else:
        seq_names = by_weight
    sequence = [(c, False, f"criterion '{c}' (higher score wins)") for c in seq_names]

    tied = _top_tied(total)
    tie = {"tied": tied if len(tied) > 1 else [], "resolved": True, "rule": None, "log": [], "remaining": []}
    if len(tied) > 1:
        if tie_rule == NONE:
            tie.update(resolved=False, remaining=tied, log=["Tie-break is switched off - the tie is only reported."])
        else:
            rem, log, rule = _tie_break(tied, scores, sequence)
            tie.update(resolved=len(rem) == 1, rule=rule, log=log, remaining=rem if len(rem) > 1 else [])

    # deterministic ranking: total desc, then the tie-break criteria desc
    cols = {"__total": total}
    tbl = pd.DataFrame(cols).join(scores[seq_names] if tie_rule != NONE else scores[[]])
    ranking = tbl.sort_values(
        by=["__total"] + (seq_names if tie_rule != NONE else []),
        ascending=False,
        kind="stable",
    )["__total"].rename("total")

    steps = {}
    for alt in scores.index:
        parts = [f"{scores.loc[alt, c]:g}\u00d7{weights[c]:g}" for c in weights.index]
        steps[alt] = " + ".join(parts) + f" = {total[alt]:g}"

    scale_top = float(max_score) if max_score is not None else float(scores.to_numpy().max())
    max_possible = float(weights.sum() * scale_top)

    return {
        "weighted": weighted,
        "total": total,
        "ranking": ranking,
        "winner": ranking.index[0],
        "steps": steps,
        "max_possible": max_possible,
        "tie": tie,
    }


# ----------------------------------------------------------------------------
# 2) DECISION TREE (Expected Monetary Value, roll-back)
# ----------------------------------------------------------------------------
def validate_tree(options: pd.DataFrame, outcomes: pd.DataFrame):
    """options: [Option, Cost]    outcomes: [Option, Outcome, Probability, Payoff]"""
    errors = []
    if len(options) < 1:
        errors.append("Add at least one option.")
        return errors
    if options["Option"].duplicated().any():
        errors.append("Option names must be unique.")
    if options[["Option", "Cost"]].isna().any().any():
        errors.append("Every option needs a name and a cost.")
        return errors
    if outcomes[["Option", "Probability", "Payoff"]].isna().any().any():
        errors.append("There are empty cells in the outcomes table.")
        return errors
    if ((outcomes["Probability"] < 0) | (outcomes["Probability"] > 1)).any():
        errors.append("Each probability must be between 0 and 1.")
    for opt in options["Option"]:
        sub = outcomes[outcomes["Option"] == opt]
        prob_sum = float(sub["Probability"].sum()) if len(sub) else 0.0
        if len(sub) and abs(prob_sum - 1) > PROB_TOL:
            errors.append(
                f"Probabilities of '{opt}' add up to {prob_sum:.4g} - they must add up to 1 (100%)."
            )
    unknown = set(outcomes["Option"]) - set(options["Option"])
    if unknown:
        errors.append(f"Outcomes refer to unknown option(s): {', '.join(map(str, unknown))}.")
    return errors


TREE_TIE_RULES = {   # label -> (column, ascending, description)
    "Lowest risk (std. deviation)": ("Risk", True, "lowest risk (std. deviation of payoff)"),
    "Highest worst-case net gain": ("Worst-case net", False, "highest worst-case net gain"),
    "Highest best-case net gain": ("Best-case net", False, "highest best-case net gain"),
    "Lowest cost": ("Cost", True, "lowest cost"),
    "Highest EV": ("EV", False, "highest expected value (EV)"),
}
TREE_AUTO_ORDER = ["Lowest risk (std. deviation)", "Highest worst-case net gain", "Lowest cost"]


def decision_tree(options: pd.DataFrame, outcomes: pd.DataFrame, tie_rule: str = AUTO) -> dict:
    """
    Roll-back (fold-back) calculation, right -> left:
        chance node  : EV  = sum(p x payoff)
        decision node: pick the option with the highest net gain (EV - cost)
    An option without outcomes (e.g. "Do nothing") has EV = 0.
    tie_rule : AUTO -> risk, then worst case, then cost | NONE -> only report | one key of TREE_TIE_RULES
    """
    rows, steps = [], {}
    for _, o in options.iterrows():
        name, cost = o["Option"], float(o["Cost"])
        sub = outcomes[outcomes["Option"] == name]
        ev = float((sub["Probability"] * sub["Payoff"]).sum()) if len(sub) else 0.0
        net = round(ev - cost, 9)
        risk = float(np.sqrt((sub["Probability"] * (sub["Payoff"] - ev) ** 2).sum())) if len(sub) else 0.0
        active = sub[sub["Probability"] > 0] if len(sub) else sub
        if len(active):
            worst = float(active["Payoff"].min() - cost)
            best = float(active["Payoff"].max() - cost)
        else:
            worst = -cost
            best = -cost
        rows.append({
            "Option": name,
            "Cost": cost,
            "EV": ev,
            "Net gain": net,
            "Risk": risk,
            "Worst-case net": worst,
            "Best-case net": best,
        })
        if len(sub):
            ev_txt = " + ".join(f"({r.Probability:g} \u00d7 {r.Payoff:,.0f})" for r in sub.itertuples())
            steps[name] = (
                f"EV = {ev_txt} = {ev:,.0f}\n"
                f"Net gain = EV \u2212 Cost = {ev:,.0f} \u2212 {cost:,.0f} = {net:,.0f}"
            )
        else:
            steps[name] = f"No chance events. Net gain = 0 \u2212 {cost:,.0f} = {net:,.0f}"

    table = pd.DataFrame(rows).set_index("Option")

    if tie_rule in TREE_TIE_RULES:
        order = [tie_rule] + [k for k in TREE_AUTO_ORDER if k != tie_rule]
    else:
        order = TREE_AUTO_ORDER
    seq = [(TREE_TIE_RULES[k][0], TREE_TIE_RULES[k][1], TREE_TIE_RULES[k][2]) for k in order]

    tied = _top_tied(table["Net gain"])
    tie = {"tied": tied if len(tied) > 1 else [], "resolved": True, "rule": None, "log": [], "remaining": []}
    if len(tied) > 1:
        if tie_rule == NONE:
            tie.update(resolved=False, remaining=tied, log=["Tie-break is switched off - the tie is only reported."])
        else:
            rem, log, rule = _tie_break(tied, table, seq)
            tie.update(resolved=len(rem) == 1, rule=rule, log=log, remaining=rem if len(rem) > 1 else [])

    if tie_rule == NONE:
        ranking = table["Net gain"].sort_values(ascending=False, kind="stable")
    else:
        by = ["Net gain"] + [c for c, _, _ in seq]
        asc = [False] + [a for _, a, _ in seq]
        ranking = table.sort_values(by=by, ascending=asc, kind="stable")["Net gain"]
    return {
        "table": table,
        "ranking": ranking,
        "winner": ranking.index[0],
        "steps": steps,
        "do_nothing_beats_all": bool(ranking.iloc[0] <= 0),
        "tie": tie,
    }


# ----------------------------------------------------------------------------
# Helper: write the "why" in plain English
# ----------------------------------------------------------------------------
def explain_matrix(res: dict, weights: pd.Series) -> str:
    w = res["winner"]
    tot = res["total"]
    rank = res["ranking"]
    w_esc = html.escape(str(w))
    txt = f"**{w_esc}** has the highest weighted score ({tot[w]:g} points)."
    if len(rank) > 1:
        runner = rank.index[1]
        gap = tot[w] - tot[runner]
        diff = (res["weighted"].loc[w] - res["weighted"].loc[runner])
        best_c = diff.idxmax()
        txt += (
            f" It leads the runner-up **{html.escape(str(runner))}** by {gap:g} points; "
            f"its biggest advantage is on **{html.escape(str(best_c))}** (+{diff[best_c]:g} weighted points)."
        )
    if res["tie"]["tied"]:
        t = res["tie"]
        tied_str = ", ".join(html.escape(str(x)) for x in t["tied"])
        rule_str = html.escape(str(t["rule"]))
        txt += (
            f" Totals tied between {tied_str}; resolved by {rule_str}."
            if t["resolved"]
            else f" Totals tied between {tied_str} and the tie could not be resolved."
        )
    heavy = weights.idxmax()
    txt += f" The most important criterion is **{html.escape(str(heavy))}** (weight {weights[heavy]:g})."
    return txt


def explain_tree(res: dict, currency: str = "") -> str:
    w, rank = res["winner"], res["ranking"]
    w_esc = html.escape(str(w))
    cur_esc = html.escape(str(currency))
    if res["do_nothing_beats_all"] and rank.iloc[0] <= 0:
        return (
            f"No option has a positive net gain, so the safest choice is **{w_esc}** "
            f"(net gain {cur_esc}{rank.iloc[0]:,.0f})."
        )
    txt = f"**{w_esc}** has the highest expected net gain: {cur_esc}{rank.iloc[0]:,.0f}."
    t = res["tie"]
    if t["tied"]:
        tied_str = ", ".join(html.escape(str(x)) for x in t["tied"])
        rule_str = html.escape(str(t["rule"]))
        txt += (
            f" Net gains tied between {tied_str}; resolved by {rule_str}."
            if t["resolved"]
            else f" Net gains tied between {tied_str} and the tie could not be resolved."
        )
    if len(rank) > 1:
        runner = rank.index[1]
        txt += (
            f" The runner-up is **{html.escape(str(runner))}** with {cur_esc}{rank.iloc[1]:,.0f} "
            f"(difference {cur_esc}{rank.iloc[0] - rank.iloc[1]:,.0f})."
        )
    return txt