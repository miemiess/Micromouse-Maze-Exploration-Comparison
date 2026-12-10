"""English display strings for rules, algorithms, and formal plans in the desktop app.

Keeping these translations inside tools/MazesTest/ preserves backward compatibility with
the frozen basic layer, core API, and existing src/ tests while presenting a fully English UI.
Unknown user-added rules, algorithms, or plans fall back gracefully to their own attributes.
"""

from dataclasses import fields

from core.rules import DIMENSIONS, Ruleset

BASIC_TITLE = "Basic Rules"
BASIC_DESCRIPTION = "Step cost 1, turns counted only (no cost); ideal sensing; ends upon reaching goal"

DIMENSION_TITLES: dict[str, str] = {
    "cost": "Cost Model",
    "observation": "Observation",
    "contact": "Collision",
    "flow": "Competition Flow",
}

LAYER_TEXT: dict[str, dict] = {
    "turn_cost": {
        "title": "Turn Cost",
        "summary": "Step cost 1 plus λ per 90° turn; straighter paths are cheaper",
        "formula": "Cost = steps + λ × 90° turns",
        "param_labels": {"weight": ("λ", "")},
    },
    "motion_time": {
        "title": "Motion Time",
        "summary": "Estimates time from acceleration, deceleration, and turning; long straights are faster, turns require stopping",
        "formula": "Cost = Σ straight run time (trapezoidal profile) + Σ turn time",
        "param_labels": {
            "cell": ("Cell", " m"),
            "v_max": ("Max speed", " m/s"),
            "accel": ("Accel", " m/s²"),
            "turn90": ("90° turn", " s"),
            "turn180": ("180° turn", " s"),
        },
    },
    "noisy_sensor": {
        "title": "Noisy Sensor",
        "summary": "Internal wall readings randomly flip (miss or false positive) by directional accuracy; wall contact feedback is reliable",
        "formula": "",
        "param_labels": {
            "p_front": ("Front", ""),
            "p_side": ("Side", ""),
            "p_back": ("Back", ""),
        },
    },
    "collision": {
        "title": "Continue on Collision",
        "summary": "Wall hits do not immediately fail: turn in place without moving, reliable contact feedback; stops at collision limit",
        "formula": "",
        "param_labels": {"limit": ("Collision limit", "")},
    },
    "two_phase": {
        "title": "Two-Phase Run",
        "summary": "Can continue exploring after reaching the goal; sprint uses only confirmed open paths; score = sprint cost + explore cost / divisor",
        "formula": "",
        "param_labels": {"explore_divisor": ("Explore divisor", "")},
    },
}

ALGORITHM_DOCS: dict[str, str] = {
    "astar": "Shortest path on a known map using A* (Manhattan distance heuristic).",
    "belief_astar": "Log-odds belief fusion for noisy wall readings with optimistic rule-cost replanning.",
    "belief_astar_naive": "Ablation: belief replanning trusting only the latest reading (no evidence accumulation).",
    "belief_astar_soft": "Improvement: fallback planning penalizes uncertain edges by belief instead of ignoring all readings (post-hoc).",
    "bfs": "Shortest path on a known map using Breadth-First Search (BFS).",
    "bounded_explore_e0": "Continues exploring after reaching the goal until sprint cost is provably optimal (ε = 0).",
    "bounded_explore_e10": "Stops exploring once sprint cost is provably within 1.1× of optimal (ε = 0.1).",
    "bounded_explore_e25": "Stops exploring once sprint cost is provably within 1.25× of optimal (ε = 0.25).",
    "dfs": "Depth-First Search exploration with physical backtracking.",
    "dstar_lite": "Incrementally repairs unit-step distances on new walls and moves along the current shortest path.",
    "flood_fill": "Flood-Fill exploration optimistically assuming unknown edges are open.",
    "frontier": "Finds the nearest unvisited cell along confirmed open paths to gradually expand the explored area.",
    "greedy_dfs": "Goal-directed DFS with physical backtracking.",
    "prior_astar": "Prior-enhanced Repeated A* (full): post-rule wall inference + wall-density adaptive unknown-edge penalty.",
    "prior_astar_fixed": "Ablation: replaces adaptive penalty with the best fixed δ on the dev set to test adaptivity.",
    "prior_astar_no_penalty": "Ablation: removes the unknown-edge penalty (δ = 0), keeping only the post rule.",
    "prior_astar_no_post": "Ablation: removes the post rule, keeping only the adaptive unknown-edge penalty.",
    "random_walk": "Uniform random walk (lower-bound baseline).",
    "repeated_astar": "Repeated A* exploration replanning on demand on an optimistic map.",
    "rule_optimal": "Minimum-cost path under the active rule on a known map (extended-rule optimal reference).",
    "turn_aware_astar": "Plans by the active rule cost on an optimistic map, replanning when the remaining path is blocked.",
    "turn_aware_astar_w2": "Weighted (w = 2) rule-cost replanning on an optimistic map.",
    "wall_follower_left": "Left-hand wall follower: keeps the left side along a wall.",
    "wall_follower_right": "Right-hand wall follower: keeps the right side along a wall.",
}

PLAN_TITLES: dict[str, str] = {
    "basic": "All formal experiments under Basic Rules.",
    "ext_turn": "X1: Turn-cost λ levels and Motion Time model on test set (3 timing repeats, median).",
    "ext_noise": "X2: Three sensor-noise accuracy levels + ideal baseline on noise subset (5 seeds).",
    "ext_two_phase": "X3: Two-phase competition on test set (seed 0, cost & score comparison).",
}


def dimension_title(dimension: str) -> str:
    """Display title for a rule dimension."""
    return DIMENSION_TITLES.get(dimension, DIMENSIONS.get(dimension, dimension))


def layer_title(layer_or_cls) -> str:
    """Display title for a rule layer or layer class."""
    entry = LAYER_TEXT.get(layer_or_cls.key)
    return entry["title"] if entry else layer_or_cls.title


def layer_summary(layer_or_cls) -> str:
    """Short English description for a rule layer or layer class."""
    entry = LAYER_TEXT.get(layer_or_cls.key)
    return entry["summary"] if entry else layer_or_cls.summary


def layer_formula(layer_or_cls) -> str:
    """Cost formula text for a cost layer (empty string if none)."""
    entry = LAYER_TEXT.get(layer_or_cls.key)
    if entry is not None:
        return entry.get("formula", "")
    return getattr(layer_or_cls, "formula", "")


def layer_param_label(layer_or_cls, field_name: str) -> tuple[str, str]:
    """Return (display_name, unit_suffix) for a layer parameter."""
    entry = LAYER_TEXT.get(layer_or_cls.key)
    if entry and field_name in entry.get("param_labels", {}):
        return entry["param_labels"][field_name]
    return layer_or_cls.param_labels.get(field_name, (field_name, ""))


def layer_param_text(layer, *, full: bool = False) -> str:
    """Format a layer's parameter values in English."""
    parts = []
    for f in fields(layer):
        if not full and layer.label_params is not None and f.name not in layer.label_params:
            continue
        name, unit = layer_param_label(layer, f.name)
        value = getattr(layer, f.name)
        parts.append(f"{name} = Unlimited" if value == float("inf") else f"{name} = {value:g}{unit}")
    return ", ".join(parts)


def layer_label(layer) -> str:
    """Short chip label for a rule layer, e.g. 'Turn Cost (λ = 1)'."""
    text = layer_param_text(layer)
    return f"{layer_title(layer)} ({text})" if text else layer_title(layer)


def rule_title(rule: Ruleset) -> str:
    """Full display title for a ruleset, e.g. 'Basic Rules + Turn Cost (λ = 1)'."""
    return " + ".join([BASIC_TITLE, *(layer_label(layer) for layer in rule.layers)])


def algorithm_doc(info) -> str:
    """English one-line description for an algorithm."""
    return ALGORITHM_DOCS.get(info.name, info.doc)


def plan_title(name: str, build_fn) -> str:
    """English summary for a registered formal experiment plan."""
    if name in PLAN_TITLES:
        return PLAN_TITLES[name]
    return (build_fn.__doc__ or name).strip().splitlines()[0]
