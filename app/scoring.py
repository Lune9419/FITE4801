"""
scoring.py - turns questionnaire answers into a risk-aversion parameter (lambda).

Utility (same as the optimiser): U = mu - (lambda / 2) * sigma^2   (returns in decimals)

Pipeline
    scenario games    -> lambda_scen  (median of per-game lambdas, derived from certainty equivalents)
    attitude answers  -> attitude score (0-100) -> lambda_att
    capacity answers  -> capacity score (0-1)   -> lambda floor
    lambda_behav = W_SCEN * lambda_scen + W_ATT * lambda_att
    lambda       = max(lambda_behav, lambda_floor)    # capacity can only make you MORE cautious

Higher lambda = more risk-averse. The option lists below are the single source of
truth: app.py imports them and scoring uses each answer's POSITION in its list.
"""
import re
from statistics import median

# ---------------------------------------------------------------------------
# Option lists
# ---------------------------------------------------------------------------
# Capacity: first option = most capacity to bear risk, last = least.
CAP_OPTIONS = {
    "cap_1": ["More than 25 years", "10 to 25 years", "Less than 10 years"],
    "cap_2": ["Very stable (e.g. permanent salaried job)", "Somewhat variable", "Unstable or irregular"],
    "cap_3": ["12 months or more", "3 to 12 months", "Less than 3 months"],
    "cap_4": ["None", "1 or 2", "3 or more"],
    "cap_5": ["Substantial (property, investments, pension)", "Some", "MPF will be my main source"],
}

LIKERT = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]

# Risk-averse statements: agreeing means LOWER risk appetite, so they are reverse-coded.
ATT_REVERSED = {"att_2", "att_4", "att_6"}
# att_7 measures understanding, not appetite: collected, but not scored as risk attitude.
ATT_KNOWLEDGE = {"att_7"}
ATT_KEYS = ["att_1", "att_2", "att_3", "att_4", "att_5", "att_6", "att_7", "att_8"]

# Scenario games: 50/50 gamble (up, down) in %, option = "switch to the sure return at X%".
GAMES = {"scen_1": (22, -2), "scen_2": (25, -5), "scen_3": (28, -8)}
_CE = {
    "scen_1": ["10.0", "9.3", "8.6", "7.1", "5.7", "3.5"],
    "scen_2": ["10.0", "8.9", "7.8", "5.5", "3.3", "-0.1"],
    "scen_3": ["10.0", "8.4", "6.8", "3.5", "0.3", "-4.6"],
}
SCEN_OPTIONS = {k: [f"Only if the guaranteed return is at least {x}%" for x in v] for k, v in _CE.items()}

PREF_ESG = ["Yes, favour them", "No preference"]
PREF_FEES = ["Very much, favour lower fees", "Somewhat"]

# ---------------------------------------------------------------------------
# Parameters (assumptions: document and justify in the report)
# ---------------------------------------------------------------------------
LAMBDA_MAX = 9.0                  # most risk-averse lambda the games can express (see note below)
W_SCEN, W_ATT = 0.7, 0.3
GROWTH_MAX, BALANCED_MAX = 2.5, 6.0   # PLACEHOLDER cut-offs: calibrate against optimiser runs
SCEN_INCONSISTENCY = 3.0          # max-min lambda across the 3 games that triggers a warning
# NOTE: the games imply lambda in {0, 1, 2, 4, 6, 9}. If the optimiser only reaches
# cautious portfolios at much larger lambda, either add answer options with a bigger
# premium (e.g. lambda 15, 30) or rescale lambda before passing it to the optimiser.

STEP_KEYS = {
    1: list(CAP_OPTIONS),
    2: ATT_KEYS,
    3: list(SCEN_OPTIONS),
    4: ["pref_esg", "pref_fees"],
}
ALL_KEYS = [k for ks in STEP_KEYS.values() for k in ks]


# ---------------------------------------------------------------------------
# Completeness helpers
# ---------------------------------------------------------------------------
def step_complete(answers: dict, step: int) -> bool:
    return all(answers.get(k) is not None for k in STEP_KEYS.get(step, []))


def furthest_step(answers: dict) -> int:
    """Highest step the user may open: the first incomplete step, or 5 (results) if all done."""
    for s in (1, 2, 3, 4):
        if not step_complete(answers, s):
            return s
    return 5


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def game_lambda(key: str, answer: str) -> float:
    """lambda = 2 * (mu - CE) / sigma^2 for a 50/50 gamble; CE = the sure return chosen."""
    up, down = GAMES[key]
    mu = (up + down) / 2 / 100
    sigma = (up - down) / 2 / 100
    ce = float(re.search(r"(-?\d+(?:\.\d+)?)%", answer).group(1)) / 100
    return max(0.0, 2 * (mu - ce) / sigma ** 2)


def scenario_lambdas(answers: dict) -> list:
    return [game_lambda(k, answers[k]) for k in SCEN_OPTIONS]


def capacity_score(answers: dict) -> float:
    """0 (little capacity) .. 1 (high capacity)."""
    pts = []
    for key, opts in CAP_OPTIONS.items():
        idx = opts.index(answers[key])
        pts.append((len(opts) - 1 - idx) / (len(opts) - 1))
    return sum(pts) / len(pts)


def capacity_lambda_floor(cap: float) -> float:
    return LAMBDA_MAX * (1 - cap)


def attitude_score(answers: dict) -> float:
    """0 (risk-averse) .. 100 (risk-seeking), from the 7 attitude items."""
    vals = []
    for key in ATT_KEYS:
        if key in ATT_KNOWLEDGE:
            continue
        v = LIKERT.index(answers[key]) + 1
        if key in ATT_REVERSED:
            v = 6 - v
        vals.append(v)
    return (sum(vals) / len(vals) - 1) / 4 * 100


def attitude_lambda(att: float) -> float:
    return LAMBDA_MAX * (1 - att / 100)


def profile_label(lam: float) -> str:
    if lam <= GROWTH_MAX:
        return "Growth"
    if lam <= BALANCED_MAX:
        return "Balanced"
    return "Conservative"


def compute_profile(answers: dict) -> dict:
    """Requires every question in ALL_KEYS to be answered."""
    cap = capacity_score(answers)
    floor = capacity_lambda_floor(cap)
    att = attitude_score(answers)
    lam_att = attitude_lambda(att)
    scen = scenario_lambdas(answers)
    lam_scen = median(scen)
    lam_behav = W_SCEN * lam_scen + W_ATT * lam_att
    lam = max(lam_behav, floor)
    return {
        "lam": lam,
        "lam_scen": lam_scen,
        "lam_scen_each": scen,
        "lam_att": lam_att,
        "lam_behav": lam_behav,
        "att_score": att,
        "cap_score": cap,
        "lam_floor": floor,
        "capacity_binding": floor > lam_behav,
        "scenario_inconsistent": (max(scen) - min(scen)) > SCEN_INCONSISTENCY,
        "profile": profile_label(lam),
        "esg": answers["pref_esg"] == PREF_ESG[0],
        "low_fees": answers["pref_fees"] == PREF_FEES[0],
    }
