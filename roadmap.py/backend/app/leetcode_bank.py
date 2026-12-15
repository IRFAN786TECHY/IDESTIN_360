"""Domain-specific, day-wise LeetCode challenge selector with difficulty progression."""

from __future__ import annotations

from functools import lru_cache
import hashlib
import re
from typing import Dict, List, Optional, Tuple

from .leetcode_catalog_dsa import DSA_PROBLEMS
from .leetcode_catalog_sql_core import CORE_ALGO_PROBLEMS, SQL_PROBLEMS

ALL_LEETCODE_PROBLEMS: List[dict] = SQL_PROBLEMS + CORE_ALGO_PROBLEMS + DSA_PROBLEMS
PROBLEMS_BY_NUMBER: Dict[int, dict] = {p["number"]: p for p in ALL_LEETCODE_PROBLEMS}

# Domain-specific tag affinity profiles across all 23 domains.
# primary (+45), secondary (+18), deprioritized (-25), anchors {day: [nums]} or topic affinities.
DOMAIN_PROFILES: Dict[str, dict] = {
    "Python Developer": {
        "primary": ("arrays", "strings", "hashing", "stack", "queue", "recursion", "sorting", "binary_search"),
        "secondary": ("sliding_window", "two_pointers", "trees", "design", "heap"),
        "deprioritize": ("sql",),
        "day1": (1, 1480, 1920),
    },
    "Data Analyst": {
        "primary": ("sql", "arrays", "hashing"),
        "secondary": ("sorting", "sliding_window", "math_matrix", "strings"),
        "deprioritize": ("linked_list", "trie", "recursion", "bit"),
        "day1": (175, 584, 183),
    },
    "AI Engineer": {
        "primary": ("arrays", "math_matrix", "hashing", "graphs", "dp", "trie", "sliding_window"),
        "secondary": ("heap", "design", "strings", "binary_search"),
        "deprioritize": ("linked_list", "sql"),
        "day1": (1, 1672, 867),
    },
    "Machine Learning Engineer": {
        "primary": ("math_matrix", "binary_search", "dp", "arrays", "sorting", "heap"),
        "secondary": ("graphs", "hashing", "greedy", "sliding_window"),
        "deprioritize": ("linked_list", "sql"),
        "day1": (867, 1572, 69),
    },
    "Data Engineer": {
        "primary": ("sql", "hashing", "sorting", "intervals", "heap"),
        "secondary": ("strings", "graphs", "sliding_window", "arrays"),
        "deprioritize": ("recursion",),
        "day1": (175, 181, 182),
    },
    "Data Scientist": {
        "primary": ("sql", "math_matrix", "binary_search", "arrays", "hashing"),
        "secondary": ("dp", "sliding_window", "heap", "sorting"),
        "deprioritize": ("linked_list", "trie"),
        "day1": (175, 1480, 1672),
    },
    "Software Engineer": {
        "primary": ("arrays", "strings", "hashing", "sliding_window", "two_pointers", "stack", "trees", "graphs", "dp"),
        "secondary": ("binary_search", "linked_list", "heap", "design", "intervals"),
        "deprioritize": ("sql",),
        "day1": (1, 1480, 1920),
    },
    "Full Stack Developer": {
        "primary": ("strings", "arrays", "hashing", "design", "sql", "trees"),
        "secondary": ("sliding_window", "stack", "queue", "graphs", "intervals"),
        "deprioritize": ("bit",),
        "day1": (1, 20, 175),
    },
    "Frontend Developer": {
        "primary": ("strings", "trees", "recursion", "design", "stack", "queue"),
        "secondary": ("arrays", "sliding_window", "two_pointers", "hashing"),
        "deprioritize": ("sql", "bit"),
        "day1": (344, 125, 242),
    },
    "Java Developer": {
        "primary": ("arrays", "hashing", "trees", "linked_list", "design", "graphs", "heap"),
        "secondary": ("dp", "stack", "binary_search"),
        "deprioritize": ("sql",),
        "day1": (1, 217, 26),
    },
    "Backend Developer": {
        "primary": ("hashing", "design", "sql", "intervals", "graphs", "heap"),
        "secondary": ("arrays", "queue", "trees", "binary_search", "stack"),
        "deprioritize": (),
        "day1": (1, 175, 933),
    },
    "Cloud Engineer": {
        "primary": ("intervals", "graphs", "heap", "design", "hashing"),
        "secondary": ("queue", "binary_search", "arrays", "sql", "strings"),
        "deprioritize": ("linked_list",),
        "day1": (933, 217, 704),
    },
    "DevOps Engineer": {
        "primary": ("strings", "intervals", "graphs", "heap", "queue", "design"),
        "secondary": ("hashing", "stack", "binary_search", "arrays"),
        "deprioritize": ("linked_list", "sql"),
        "day1": (71, 20, 933),
    },
    "Site Reliability Engineer": {
        "primary": ("heap", "sliding_window", "intervals", "graphs", "design", "queue"),
        "secondary": ("binary_search", "hashing", "strings", "arrays"),
        "deprioritize": ("linked_list", "sql"),
        "day1": (643, 933, 278),
    },
    "Database Administrator": {
        "primary": ("sql", "trees", "design", "binary_search", "graphs"),
        "secondary": ("hashing", "heap", "intervals", "sorting"),
        "deprioritize": ("bit", "recursion"),
        "day1": (175, 176, 584),
    },
    "Cybersecurity": {
        "primary": ("bit", "strings", "hashing", "graphs", "stack"),
        "secondary": ("trees", "queue", "math_matrix", "binary_search"),
        "deprioritize": ("dp", "sql"),
        "day1": (191, 125, 242),
    },
    "Game Developer": {
        "primary": ("math_matrix", "graphs", "heap", "intervals", "dp"),
        "secondary": ("two_pointers", "recursion", "design", "arrays"),
        "deprioritize": ("sql",),
        "day1": (463, 733, 1572),
    },
    "Mobile App Developer (Android and iOS)": {
        "primary": ("strings", "queue", "design", "linked_list", "trees"),
        "secondary": ("two_pointers", "hashing", "arrays", "stack"),
        "deprioritize": ("sql",),
        "day1": (1768, 933, 206),
    },
    "UI/UX Designer": {
        "primary": ("math_matrix", "strings", "stack", "design", "intervals"),
        "secondary": ("arrays", "trees", "two_pointers", "hashing"),
        "deprioritize": ("sql", "bit"),
        "day1": (867, 1572, 20),
    },
    "QA / Test Automation Engineer": {
        "primary": ("strings", "binary_search", "stack", "arrays", "sql"),
        "secondary": ("trees", "intervals", "hashing", "two_pointers"),
        "deprioritize": ("dp",),
        "day1": (278, 20, 125),
    },
    "Blockchain Developer": {
        "primary": ("bit", "hashing", "trees", "graphs", "math_matrix"),
        "secondary": ("design", "stack", "dp", "arrays"),
        "deprioritize": ("sql",),
        "day1": (136, 191, 202),
    },
    "Embedded Systems / IoT Engineer": {
        "primary": ("bit", "queue", "sliding_window", "arrays", "math_matrix"),
        "secondary": ("binary_search", "stack", "design", "two_pointers"),
        "deprioritize": ("sql", "trie"),
        "day1": (191, 190, 231),
    },
    "AI/Prompt Engineer": {
        "primary": ("strings", "trie", "sliding_window", "hashing", "heap"),
        "secondary": ("design", "graphs", "dp", "arrays"),
        "deprioritize": ("linked_list", "sql"),
        "day1": (3, 14, 242),
    },
}

_TOPIC_KEYWORD_TAGS: List[Tuple[tuple, tuple, tuple]] = [
    # (keywords_in_topic, boosted_tags, exact_preferred_numbers)
    (("array", "indexing", "prefix", "subarray", "permutation"), ("arrays",), (1, 1480, 1920, 217, 53, 238)),
    (("string", "text", "regex", "token", "palindrom", "anagram", "parsing", "json", "pydantic", "validation"), ("strings", "hashing", "stack"), (344, 125, 242, 14, 387, 49, 394)),
    (("sliding window", "window", "rolling", "moving average", "stream"), ("sliding_window",), (3, 643, 1456, 209, 424, 239)),
    (("two pointer", "two-pointer", "3sum"), ("two_pointers",), (167, 15, 11, 283, 977)),
    (("stack", "parenthes", "bracket", "monotonic", "calculator", "undo"), ("stack",), (20, 682, 1475, 155, 739, 84)),
    (("async", "concurrent", "worker", "queue", "fifo", "deque", "ring buffer", "scheduler", "rate limit"), ("queue", "heap", "design"), (933, 232, 225, 621)),
    (("sql", "join", "group by", "having", "database", "query", "postgres", "cohort", "retention", "sql schema"), ("sql",), (175, 181, 183, 584, 176, 178, 180, 185)),
    (("hash", "dict", "set", "lookup", "dedup"), ("hashing",), (1, 217, 242, 49, 128, 347, 560)),
    (("binary search", "search", "bisect", "rotated", "threshold"), ("binary_search",), (704, 35, 33, 153, 875, 4)),
    (("sort", "interval", "merge", "schedule", "overlap"), ("sorting", "intervals"), (56, 57, 75, 88, 435, 215)),
    (("linked list", "pointer", "cycle", "lru", "lfu"), ("linked_list", "design"), (206, 21, 141, 19, 146, 23)),
    (("tree", "bst", "dom", "hierarchy", "merkle", "binary tree"), ("trees",), (104, 226, 100, 102, 98, 236, 124)),
    (("graph", "bfs", "dfs", "dijkstra", "topological", "dependency", "network", "route"), ("graphs",), (200, 207, 210, 133, 743, 994, 127)),
    (("heap", "priority", "top k", "top-k", "median", "kth"), ("heap",), (1046, 215, 347, 973, 295, 373)),
    (("trie", "autocomplete", "prefix tree"), ("trie",), (208, 211, 212)),
    (("matrix", "linear algebra", "vector", "grid", "2d", "math", "statistics", "probability", "variance"), ("math_matrix",), (867, 1572, 48, 54, 73, 74, 204)),
    (("dynamic programming", "dp", "knapsack", "subsequence", "coin", "robber", "climb"), ("dp",), (70, 746, 198, 322, 300, 1143, 72)),
    (("greedy", "jump", "candy", "partition"), ("greedy",), (121, 122, 55, 45, 134, 763, 135)),
    (("bit", "bitwise", "register", "mask", "xor", "crypt"), ("bit",), (136, 191, 190, 338, 231, 67)),
    (("recursion", "backtrack", "permutation", "subset", "combination", "queen"), ("recursion",), (78, 46, 39, 17, 22, 51)),
    (("design", "cache", "system", "api", "rate", "twitter", "store"), ("design",), (146, 155, 380, 981, 355, 460)),
]


def _domain_slug(domain: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (domain or "software_engineer").lower()).strip("_")


def _extract_topic_boost(topic: str) -> Tuple[set, Dict[int, int]]:
    tl = (topic or "").lower()
    boost_tags: set = set()
    preferred: Dict[int, int] = {}
    for keywords, tags, nums in _TOPIC_KEYWORD_TAGS:
        if any(k in tl for k in keywords):
            boost_tags.update(tags)
            for idx, num in enumerate(nums):
                # Preserve priority order among explicit topic matches
                preferred[num] = max(preferred.get(num, 0), 85 - idx * 5)
    return boost_tags, preferred


def _difficulty_targets(skill_level: str, day_number: int, duration_days: int) -> Tuple[str, str, str]:
    """Return 3 target difficulty levels respecting gradual phase progression."""
    total = max(7, duration_days)
    ratio = day_number / total
    lvl = skill_level if skill_level in ("Beginner", "Intermediate", "Advanced") else "Intermediate"

    # Foundation phase (~first 17% of roadmap, minimum Day 1..max(1, round(total*15/90)))
    if ratio <= 16 / 90:
        if lvl == "Beginner":
            return ("Easy", "Easy", "Easy")
        if lvl == "Advanced":
            return ("Easy", "Medium", "Medium")  # Never introduce Hard in Foundation
        return ("Easy", "Easy", "Medium")

    # Early-to-mid Skill Development (~17%..45%)
    if ratio <= 41 / 90:
        if lvl == "Beginner":
            return ("Easy", "Easy", "Medium") if day_number % 2 == 0 else ("Easy", "Easy", "Easy")
        if lvl == "Advanced":
            return ("Medium", "Medium", "Hard") if day_number % 2 == 0 else ("Medium", "Medium", "Medium")
        return ("Easy", "Medium", "Medium")

    # Projects phase (~45%..72%)
    if ratio <= 66 / 90:
        if lvl == "Beginner":
            return ("Easy", "Medium", "Medium")
        if lvl == "Advanced":
            return ("Medium", "Hard", "Medium") if day_number % 3 != 0 else ("Medium", "Hard", "Hard")
        return ("Medium", "Medium", "Hard") if day_number % 3 == 0 else ("Easy", "Medium", "Medium")

    # Placement Preparation (~72%..100%)
    if lvl == "Beginner":
        return ("Easy", "Medium", "Medium")
    if lvl == "Advanced":
        return ("Medium", "Hard", "Hard") if day_number % 2 == 0 else ("Medium", "Medium", "Hard")
    return ("Easy", "Medium", "Hard") if day_number % 2 == 1 else ("Medium", "Medium", "Hard")


def _deterministic_tiebreaker(domain: str, number: int) -> int:
    digest = hashlib.sha256(f"{domain}:{number}".encode("utf-8")).hexdigest()
    return int(digest[:6], 16) % 17


def _pick_one(
    candidates: List[dict],
    target_diff: str,
    used_numbers: set,
    recent_numbers: set,
    day_used: set,
    avoid_easy: bool = False,
) -> Optional[dict]:
    fallback_order = {
        "Easy": ("Easy", "Medium", "Hard"),
        "Medium": ("Medium", "Hard", "Easy") if avoid_easy else ("Medium", "Easy", "Hard"),
        "Hard": ("Hard", "Medium") if avoid_easy else ("Hard", "Medium", "Easy"),
    }[target_diff]

    # 1. Strict unused pool respecting avoid_easy
    for diff in fallback_order:
        if avoid_easy and diff == "Easy":
            continue
        for prob in candidates:
            if prob["number"] not in used_numbers and prob["number"] not in day_used and prob["difficulty"] == diff:
                return prob

    # 2. If Advanced Medium/Hard pool was exhausted on long roadmaps, reuse Medium/Hard outside recent 25 days
    if avoid_easy:
        for diff in fallback_order:
            if diff == "Easy":
                continue
            for prob in candidates:
                if prob["number"] not in recent_numbers and prob["number"] not in day_used and prob["difficulty"] == diff:
                    return prob

    # 3. Any unused / non-same-day fallback
    for prob in candidates:
        if prob["number"] not in used_numbers and prob["number"] not in day_used:
            return prob
    for prob in candidates:
        if prob["number"] not in day_used:
            return prob
    return None


def _get_domain_topics(domain: str, duration_days: int) -> List[str]:
    from .roadmap_generator import DOMAIN_CURRICULA, _compute_phase_boundaries, _select_indices

    curriculum = DOMAIN_CURRICULA.get(domain, DOMAIN_CURRICULA["Software Engineer"])
    p1_end, p2_end, p3_end, p4_end = _compute_phase_boundaries(duration_days)
    phase_pools = [
        (range(1, p1_end + 1), curriculum["p1"]),
        (range(p1_end + 1, p2_end + 1), curriculum["p2"]),
        (range(p2_end + 1, p3_end + 1), curriculum["p3"]),
        (range(p3_end + 1, p4_end + 1), curriculum["p4"]),
    ]
    topics: List[str] = []
    for day_range, pool in phase_pools:
        cnt = len(list(day_range))
        for idx in _select_indices(len(pool), cnt):
            topics.append(pool[idx])
    return topics


def _score_problem(
    prob: dict,
    domain: str,
    profile: dict,
    boost_tags: set,
    preferred_nums: Dict[int, int],
    day_number: int,
) -> Tuple[int, int, int]:
    tags = set(prob["tags"])
    score = 0

    for t in profile["primary"]:
        if t in tags:
            score += 65 if t == "sql" else 45
    for t in profile["secondary"]:
        if t in tags:
            score += 18
    for t in profile["deprioritize"]:
        if t in tags:
            score -= 95 if t == "sql" else 28

    # Topic alignment boost
    for bt in boost_tags:
        if bt in tags:
            score += 55
    score += preferred_nums.get(prob["number"], 0)

    # Extra Day 1 anchor boost for domain-specific onboarding
    if day_number == 1 and prob["number"] in profile.get("day1", ()):
        pos = profile["day1"].index(prob["number"])
        score += 220 - pos * 20

    # Mild tie-breaker keeping domains distinct without scrambling relevance
    tie = _deterministic_tiebreaker(domain, prob["number"])
    return (score, tie, -prob["number"])


def _format_challenge(prob: dict, domain: str) -> dict:
    slug = _domain_slug(domain)
    return {
        "id": f"{slug}_lc_{prob['number']}",
        "leetcode_number": prob["number"],
        "leetcode_url": prob["leetcode_url"],
        "title": prob["title"],
        "difficulty": prob["difficulty"],
        "topic": prob["topic"],
        "prompt": prob["prompt"],
        "sample_input": prob["sample_input"],
        "sample_output": prob["sample_output"],
        "starter_code": prob["starter_code"],
        "solution_hint": prob["solution_hint"],
    }


def _select_three_for_day(
    clean_domain: str,
    skill_level: str,
    day_number: int,
    total_days: int,
    cur_topic: str,
    used_numbers: set,
    recent_numbers: set,
) -> List[dict]:
    profile = DOMAIN_PROFILES[clean_domain]
    boost_tags, preferred_nums = _extract_topic_boost(cur_topic)
    diff_targets = _difficulty_targets(skill_level, day_number, total_days)
    avoid_easy = skill_level == "Advanced" and (day_number / max(7, total_days)) > 16 / 90

    ranked = sorted(
        ALL_LEETCODE_PROBLEMS,
        key=lambda p: _score_problem(p, clean_domain, profile, boost_tags, preferred_nums, day_number),
        reverse=True,
    )

    day_picks: List[dict] = []
    day_used: set = set()
    for slot_diff in diff_targets:
        picked = _pick_one(
            ranked,
            slot_diff,
            used_numbers,
            recent_numbers,
            day_used,
            avoid_easy=avoid_easy,
        )
        if picked is not None:
            day_used.add(picked["number"])
            used_numbers.add(picked["number"])
            day_picks.append(picked)
    return day_picks


@lru_cache(maxsize=256)
def _build_default_schedule(clean_domain: str, skill_level: str, total_days: int) -> Tuple[Tuple[dict, ...], ...]:
    day_topics = _get_domain_topics(clean_domain, total_days)
    used_numbers: set = set()
    schedule: List[Tuple[dict, ...]] = []

    for d in range(1, total_days + 1):
        if len(used_numbers) + 3 > len(ALL_LEETCODE_PROBLEMS):
            recent_prev = {p["number"] for day_t in schedule[-25:] for p in day_t}
            used_numbers = set(recent_prev)

        recent_numbers = {p["number"] for day_t in schedule[-25:] for p in day_t}
        day_picks = _select_three_for_day(
            clean_domain=clean_domain,
            skill_level=skill_level,
            day_number=d,
            total_days=total_days,
            cur_topic=day_topics[d - 1],
            used_numbers=used_numbers,
            recent_numbers=recent_numbers,
        )
        schedule.append(tuple(day_picks))

    return tuple(schedule)


def get_daily_leetcode_challenges(
    domain: str,
    day_number: int = 1,
    skill_level: str = "Intermediate",
    duration_days: int = 90,
    topic: Optional[str] = None,
) -> List[dict]:
    """Deterministically assign 3 unique, domain- & day-specific LeetCode problems."""
    clean_domain = domain if domain in DOMAIN_PROFILES else "Software Engineer"
    total_days = max(7, min(365, int(duration_days or 90)))
    target_day = max(1, min(total_days, int(day_number or 1)))
    day_topics = _get_domain_topics(clean_domain, total_days)

    sched = _build_default_schedule(clean_domain, skill_level, total_days)
    if not topic or topic == day_topics[target_day - 1]:
        return [_format_challenge(p, clean_domain) for p in sched[target_day - 1]]

    prior = sched[: target_day - 1]
    used_numbers = {p["number"] for day_t in prior for p in day_t}
    recent_numbers = {p["number"] for day_t in prior[-25:] for p in day_t}
    if len(used_numbers) + 3 > len(ALL_LEETCODE_PROBLEMS):
        used_numbers = set(recent_numbers)

    day_picks = _select_three_for_day(
        clean_domain=clean_domain,
        skill_level=skill_level,
        day_number=target_day,
        total_days=total_days,
        cur_topic=topic,
        used_numbers=used_numbers,
        recent_numbers=recent_numbers,
    )
    return [_format_challenge(p, clean_domain) for p in day_picks]
