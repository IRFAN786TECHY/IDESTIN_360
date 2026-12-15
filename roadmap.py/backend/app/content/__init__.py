"""Static per-domain, per-topic roadmap day content bank & validation engine.

Provides unique, accurate Objective, Practice, Interview Qs, and Deliverable
content across all 23 domains and supported durations without runtime AI calls,
adapting cleanly to skill level, daily study hours, degree background, and phase.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple


# Rotated, non-repetitive skill-level + phase cues per category.
# Selecting an unseen cue guarantees consecutive days never end with the same boilerplate line.
_PRACTICE_EXTENSIONS: Dict[str, Dict[str, List[str]]] = {
    "code": {
        "Beginner": [
            "Trace small inputs on paper before coding and assert 3 simple cases.",
            "Verify empty/single-element inputs and print step-by-step state.",
            "Add clear docstrings and test one boundary case with assertions.",
            "Keep functions short and confirm time complexity with small n.",
        ],
        "Intermediate": [
            "Write unit tests covering empty, duplicate, and boundary cases.",
            "Compare brute-force vs optimal time/space behavior on 1k items.",
            "Handle malformed inputs cleanly without silent exceptions.",
            "Measure wall-clock speed across 2 input sizes and clean up helpers.",
        ],
        "Advanced": [
            "Profile CPU/memory allocations and benchmark two competing designs.",
            "Stress-test worst-case inputs and guard every failure invariant.",
            "Compare algorithmic constants and cache locality on large inputs.",
            "Inspect memory overhead and document concurrency/edge-case tradeoffs.",
        ],
    },
    "ai": {
        "Beginner": [
            "Inspect intermediate inputs/outputs step by step on 3 clear samples.",
            "Log parsed fields cleanly and verify one invalid input case.",
            "Start with deterministic settings before adjusting parameters.",
            "Print shape, token count, or score values at each pipeline step.",
        ],
        "Intermediate": [
            "Log input/output schema validation results across 5 edge samples.",
            "Track latency and token/cost budget alongside output accuracy.",
            "Test graceful fallback behavior when the model returns messy text.",
            "Compare baseline vs tuned configuration on concrete error cases.",
        ],
        "Advanced": [
            "Benchmark p95 latency, token cost per 1k runs, and fallback safety.",
            "Build an automated regression check catching schema or quality drift.",
            "Evaluate failure recovery under rate limits, timeouts, or noisy context.",
            "Compare quality vs cost across two model or parameter configurations.",
        ],
    },
    "data": {
        "Beginner": [
            "Inspect row counts, data types, and nulls before running transforms.",
            "Cross-check aggregations against a small manual sample.",
            "Verify key uniqueness after joins so rows do not multiply silently.",
            "Format outputs cleanly with explicit column aliases and sort order.",
        ],
        "Intermediate": [
            "Validate NULL handling, duplicate keys, and edge date boundaries.",
            "Inspect the query/execution plan and watch for unintended shuffles.",
            "Test late-arriving or skewed records without breaking idempotency.",
            "Add lightweight row-count and schema checks on pipeline outputs.",
        ],
        "Advanced": [
            "Check partition pruning, index usage, and memory/spill behavior at scale.",
            "Audit idempotent replay safety and schema evolution backward compat.",
            "Benchmark query latency before and after indexing or clustering.",
            "Trace lineage end-to-end and verify SLA alert thresholds.",
        ],
    },
    "ops": {
        "Beginner": [
            "Validate syntax locally first and inspect logs step by step.",
            "Check ports, environment vars, and exit codes explicitly.",
            "Verify permissions follow least privilege in your local sandbox.",
            "Confirm clean startup and graceful shutdown in terminal output.",
        ],
        "Intermediate": [
            "Test health checks, non-zero exit handling, and rollback safety.",
            "Verify secret isolation, resource limits, and structured log lines.",
            "Simulate a dependency failure and inspect recovery behavior.",
            "Lint manifests/configs strictly before applying changes.",
        ],
        "Advanced": [
            "Audit blast radius, quota caps, and zero-downtime rollout behavior.",
            "Inject latency or node failure to verify alerting and recovery time.",
            "Check network egress/IAM boundaries and immutable artifact digests.",
            "Profile cold-start or failover timing against stated SLO targets.",
        ],
    },
    "sec": {
        "Beginner": [
            "Verify both safe inputs and rejected invalid inputs explicitly.",
            "Inspect auth headers, status codes, and sanitized error responses.",
            "Confirm zero sensitive values appear in stdout or log lines.",
            "Check default-deny rules before adding allow exceptions.",
        ],
        "Intermediate": [
            "Test bypass payloads, least-privilege roles, and audit log entries.",
            "Verify input canonicalization and strict token/session expiration.",
            "Reproduce one misconfiguration safely and confirm the patch closes it.",
            "Check rate limiting and error messages for non-enumeration.",
        ],
        "Advanced": [
            "Map realistic threat chains and verify defense-in-depth controls.",
            "Test privilege escalation paths and inspect detection telemetry.",
            "Audit cryptographic/signing defaults and blast-radius isolation.",
            "Verify incident containment steps and automated alert fidelity.",
        ],
    },
    "design": {
        "Beginner": [
            "Check 8px spacing alignment, clear visual hierarchy, and text legibility.",
            "Verify primary action emphasis against secondary controls.",
            "Inspect mobile vs desktop wrapping on your core screen.",
            "Test keyboard focus order and color contrast on primary CTAs.",
        ],
        "Intermediate": [
            "Include empty, loading, error, and overflow text states cleanly.",
            "Audit WCAG AA contrast ratios and consistent token usage.",
            "Compare two layout variations against user task completion speed.",
            "Document component states and responsive breakpoint rules.",
        ],
        "Advanced": [
            "Audit cognitive load, AAA/AA contrast, and design-token governance.",
            "Test edge locales (long labels, RTL/zoom 200%) without layout breaks.",
            "Measure interaction friction and justify component hierarchy tradeoffs.",
            "Align handoff specs with accessibility annotations and dev constraints.",
        ],
    },
    "qa": {
        "Beginner": [
            "Write deterministic assertions with independent setup and teardown.",
            "Verify clear failure messages when an expected value mismatches.",
            "Keep test data small, self-contained, and order-independent.",
            "Re-run twice consecutively to verify zero state leakage.",
        ],
        "Intermediate": [
            "Cover negative paths, boundary values, and zero-flake waits.",
            "Isolate network/clock dependencies using clean fixtures or stubs.",
            "Separate fast unit checks from slower integration flows.",
            "Inspect failure diagnostics so root cause is obvious in logs.",
        ],
        "Advanced": [
            "Parallelize execution cleanly and enforce deterministic CI gates.",
            "Track flake rate, mutation/branch gaps, and contract compatibility.",
            "Stub downstream chaos/timeouts without slowing the test pyramid.",
            "Measure runtime budget and optimize slow fixture setup.",
        ],
    },
    "project": {
        "Beginner": [
            "Keep the scope minimal with a clean folder layout and run instructions.",
            "Include sample inputs and verify end-to-end execution from scratch.",
            "Handle obvious missing-input errors cleanly with clear messages.",
            "Commit working increments with descriptive messages.",
        ],
        "Intermediate": [
            "Add input validation, error handling, and at least 2 automated smoke tests.",
            "Document setup, architecture flow, and tested behavior in the README.",
            "Measure latency or accuracy on a realistic sample dataset.",
            "Ensure secrets stay in .env and never enter code or logs.",
        ],
        "Advanced": [
            "Benchmark p95 latency/throughput and write an Architecture Decision Record.",
            "Add failure-mode checks, structured logs, and reproducible CI steps.",
            "Profile resource usage under load and document scaling constraints.",
            "Verify graceful degradation when external dependencies fail.",
        ],
    },
    "mock": {
        "Beginner": [
            "Timebox your answer cleanly, outline steps first, and note 2 follow-ups.",
            "Speak aloud through assumptions and verify one simple trace.",
            "Review missed points immediately and rewrite a tighter 2-minute answer.",
            "Practice crisp explanations without rushing over fundamentals.",
        ],
        "Intermediate": [
            "Narrate tradeoffs clearly under timer pressure and test edge cases aloud.",
            "Summarize your approach before writing code or drawing boxes.",
            "Log concrete gaps spotted during self-review and drill the weakest one.",
            "Practice answering probing 'why not X?' follow-up questions concisely.",
        ],
        "Advanced": [
            "Defend bottlenecks, failure modes, and quantitative capacity estimates.",
            "Pivot cleanly when constraints change mid-round without losing structure.",
            "Highlight operational monitoring, cost, and rollout risk proactively.",
            "Audit verbal precision and eliminate vague hand-waving.",
        ],
    },
    "aptitude": {
        "Beginner": [
            "Solve untimed first to lock formulas, then check units and signs.",
            "Write intermediate steps neatly to spot arithmetic slips fast.",
            "Re-solve any missed problem without looking at the solution.",
            "Categorize errors into concept gap vs calculation slip.",
        ],
        "Intermediate": [
            "Time each question to 60–90s and maintain an error-trap log.",
            "Practice elimination and ratio shortcuts after solving cleanly.",
            "Verify boundary conditions on tricky wording before locking options.",
            "Re-attempt flagged problems in a quick 10-minute speed round.",
        ],
        "Advanced": [
            "Target >90% accuracy using mental estimation and option elimination.",
            "Solve mixed-difficulty sets under strict sectional timer limits.",
            "Compare algebraic vs shortcut paths and pick the fastest safe route.",
            "Eliminate silly errors on multi-step DI/probability traps.",
        ],
    },
    "hr": {
        "Beginner": [
            "Draft a crisp Situation-Task-Action-Result outline with one honest takeaway.",
            "Focus on what you personally built, fixed, or decided ('I' vs 'we').",
            "Keep answers around 90 seconds and avoid overly technical jargon.",
            "Record once and trim filler phrases that hide your core outcome.",
        ],
        "Intermediate": [
            "Quantify your technical or team outcome and keep delivery under 90s.",
            "Practice handling one tough follow-up on conflict or trade-off.",
            "Tailor why-this-role motivation to specific engineering challenges.",
            "Check body language, pacing, and concise closing takeaway.",
        ],
        "Advanced": [
            "Prepare sharp follow-ups on disagreement, ownership, and scope cuts.",
            "Connect personal engineering judgment cleanly to company scale goals.",
            "Balance humility on failures with concrete systemic improvements shipped.",
            "Refine executive-clarity storytelling for hiring manager rounds.",
        ],
    },
    "resume": {
        "Beginner": [
            "Use strong action verbs with concrete tools and measurable scope.",
            "Remove buzzword clutter and verify consistent tense and formatting.",
            "Make GitHub links clickable and confirm top projects match target role.",
            "Check plain-text copy-paste to verify clean ATS parsing.",
        ],
        "Intermediate": [
            "Rewrite bullets using Action + Tool + Quantified Result (latency/accuracy/scale).",
            "Align skills taxonomy closely with your target role keywords.",
            "Trim weak filler lines so flagship projects stand out in 6 seconds.",
            "Verify every listed metric can be defended deeply in interview rounds.",
        ],
        "Advanced": [
            "Sharpen bullets to surface ownership, bottlenecks solved, and production scale.",
            "Audit consistency between resume claims, GitHub READMEs, and verbal pitches.",
            "Prioritize high-signal engineering tradeoffs over generic feature lists.",
            "Run a 30-second peer/ATS critique against senior screening rubrics.",
        ],
    },
}

# Deep session (3+ Hours / 4+ Hours) optional varied extensions matched to phase
_DEEP_HOURS_EXTENSIONS: Dict[int, List[str]] = {
    1: [
        "Use remaining study time to test 3 additional edge inputs by hand.",
        "Trace step-by-step execution on a slightly larger variant and record key rules.",
        "Implement a second clean variant from memory without notes to lock retention.",
        "Build a concise complexity & pitfalls sheet covering today's concept.",
    ],
    2: [
        "Extend the exercise with automated assertions and compare latency or accuracy.",
        "Run an ablation or parameter comparison across 2 configurations and log results.",
        "Inject a realistic failure case, confirm clean recovery, and document the tradeoff.",
        "Refactor into clean modular helpers and add basic test coverage.",
    ],
    3: [
        "Add integration tests, update project docs, and verify reproducibility from clean setup.",
        "Run a realistic stress/load or edge-case check and log baseline metrics in README.",
        "Polish error handling, structured logs, and clean git history for this milestone.",
        "Perform a self-review pass hunting bottlenecks, hidden assumptions, or UX friction.",
    ],
    4: [
        "Do an extra timed 20-minute drill and log weak spots in your revision tracker.",
        "Re-answer missed prompts aloud without notes to sharpen verbal structure.",
        "Cross-question your solution on scale limits, edge inputs, and alternatives.",
        "Pair today's drill with 5 quick revision flashcards from earlier phases.",
    ],
}

_PASS_OBJ_TAGS = {
    2: "Audit edge cases, failure modes, and alternative tradeoffs.",
    3: "Practice timed execution and cross-component integration.",
    4: "Consolidate diagnostics via fault drills and teach-back.",
}

_PASS_PRAC_TAGS = {
    2: "Re-test on adversarial/boundary cases and log a before/after diff.",
    3: "Execute end-to-end under a strict 45-min timer without notes.",
    4: "Inject a realistic failure mode, diagnose it, and document the fix.",
}

_PASS_DELIV_TAGS = {
    2: "Pass-2 edge-case audit diff",
    3: "Pass-3 timed drill scorecard",
    4: "Pass-4 fault-recovery runbook",
}

_LEGACY_GENERIC_PATTERNS = [
    re.compile(r"^master the core concepts of\b", re.I),
    re.compile(r"^core concepts\s*&\s*interview (?:patterns|readiness) for\b", re.I),
    re.compile(r"^implement (?:a clean,\s+|an?\s+)edge-case-safe solution\b", re.I),
    re.compile(r"^refactor and benchmark (?:your|time/space complexity)\b", re.I),
    re.compile(r"^solve and benchmark an edge-case-safe exercise\b", re.I),
    re.compile(r"^explain\s+(?:.+?\s+)?to a senior\b.*\binterviewer\b", re.I),
    re.compile(r"^what are the primary performance bottlenecks,\s*failure modes,\s*or tradeoffs\b", re.I),
    re.compile(r"^explain architecture choices,\s*bottlenecks,\s*and failure tradeoffs\b", re.I),
    re.compile(r"create a documented repository note or working snippet\b", re.I),
    re.compile(r"^documented repo note or working code snippet\b", re.I),
    re.compile(r"^documented notes or working snippet\b", re.I),
    re.compile(r"^apply\s+.+?\s+principles to\b.+\bverify behavior on concrete inputs\b", re.I),
    re.compile(r"^build a focused working artifact practicing\b", re.I),
    re.compile(r"^versioned artifact for\b.+\bdemonstrating\b", re.I),
    re.compile(r"^(?:build intuitive mental models from first principles|focus on production patterns, edge cases|optimize for scale, architectural tradeoffs|focus on structured execution and practical mastery)\b", re.I),
    re.compile(r"^(?:compact 60-min sprint|balanced 120-min block|deep 180-min session|full immersion|structured .* daily study block):", re.I),
]

_STOPWORDS = {
    "the", "and", "for", "with", "from", "into", "that", "this", "using", "your",
    "core", "basics", "deep", "dive", "prep", "round", "day", "phase", "project",
    "scoping", "part", "study", "build", "design", "system", "fundamentals",
}

CONTENT_BANK: Dict[str, Dict[str, dict]] = {}
_NORMALIZED_BANK: Dict[str, Dict[str, dict]] = {}
_LOADED = False


def strip_deepening_suffix(topic: str) -> Tuple[str, int]:
    """Strip '(Deepening Pass N)' suffix from topic title and return (base_topic, pass_num)."""
    raw = re.sub(r"\s+", " ", (topic or "")).strip()
    m = re.match(r"^(.*?)\s*\(Deepening Pass (\d+)\)\s*$", raw, flags=re.I)
    if m:
        return m.group(1).strip(), max(2, int(m.group(2)))
    return raw, 1


def _norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _ensure_loaded() -> None:
    global _LOADED
    if _LOADED:
        return
    for mod_name in (
        "batch1_ai_ml_data",
        "batch2_data_analytics_python",
        "batch3_java_fullstack_frontend",
        "batch4_backend_swe_cyber",
        "batch5_cloud_devops_prompt",
        "batch6_game_sre_dba",
        "batch7_mobile_uiux_qa",
        "batch8_blockchain_embedded",
    ):
        try:
            mod = __import__(f"app.content.{mod_name}", fromlist=["ENTRIES"])
            entries = getattr(mod, "ENTRIES", {})
            for dom, topics in entries.items():
                CONTENT_BANK.setdefault(dom, {}).update(topics)
                norm_map = _NORMALIZED_BANK.setdefault(dom, {})
                for t_key, t_val in topics.items():
                    norm_map[_norm_key(t_key)] = t_val
        except ImportError:
            continue
    _LOADED = True


def _lookup_entry(domain: str, base_topic: str) -> Optional[dict]:
    _ensure_loaded()
    dom_map = CONTENT_BANK.get(domain, {})
    entry = dom_map.get(base_topic)
    if entry is not None:
        return entry
    norm_dom = _NORMALIZED_BANK.get(domain, {})
    return norm_dom.get(_norm_key(base_topic))


def _infer_kind(domain: str, topic: str, phase_number: int) -> str:
    tl = topic.lower()
    dl = domain.lower()
    if any(k in tl for k in ("quantitative", "aptitude", "logical reasoning", "probability estimation", "puzzles", "data interpretation", "verbal")):
        return "aptitude"
    if any(k in tl for k in ("hr & behavioral", "behavioral prep", "star stories", "communication:")):
        return "hr"
    if "resume" in tl:
        return "resume"
    if any(k in tl for k in ("mock ", "live coding", "interview round", "whiteboard", "case study", "company-specific")):
        return "mock"
    if phase_number == 3 or tl.startswith("project "):
        return "project"
    if "ui/ux" in dl or "designer" in dl:
        return "design"
    if "qa" in dl or "test automation" in dl:
        return "qa"
    if "cybersecurity" in dl:
        return "sec"
    if any(k in dl for k in ("cloud", "devops", "site reliability", "database administrator")):
        return "ops"
    if any(k in dl for k in ("data analyst", "data scientist", "data engineer")):
        return "data"
    if any(k in dl for k in ("ai engineer", "machine learning", "prompt engineer")):
        return "ai"
    return "code"


def _clamp(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:") + "."


def _append_within(base: str, addition: str, limit: int) -> str:
    base = re.sub(r"\s+", " ", (base or "")).strip()
    addition = re.sub(r"\s+", " ", (addition or "")).strip()
    if not addition:
        return _clamp(base, limit)
    sep = " " if base.endswith((".", "!", "?")) else ". "
    combined = f"{base}{sep}{addition}"
    if len(combined) <= limit:
        return combined
    avail = limit - len(base) - len(sep)
    if avail >= 36:
        trimmed_add = _clamp(addition, avail + len(sep) - 1)
        cand = f"{base}{sep}{trimmed_add}"
        if len(cand) <= limit:
            return cand
    return _clamp(base, limit)


def _compact_for_one_hour(prac_base: str) -> str:
    """Keep 1-hour daily practice realistic and cleanly completable within a 60-min sprint."""
    cleaned = re.sub(r"\s+", " ", (prac_base or "")).strip()
    if len(cleaned) <= 135:
        return cleaned
    # If the prompt combines two distinct clauses ('... and ...'), preserve the primary hands-on deliverable
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    if len(sentences) > 1 and len(sentences[0]) >= 55:
        return _clamp(sentences[0], 145)
    return _clamp(cleaned, 155)


def _select_varied_cue(
    pool: List[str],
    day_number: int,
    salt: int,
    used_suffixes: Optional[set],
) -> str:
    if not pool:
        return ""
    start = (day_number - 1 + salt) % len(pool)
    for offset in range(len(pool)):
        cand = pool[(start + offset) % len(pool)]
        if used_suffixes is None or cand not in used_suffixes:
            if used_suffixes is not None:
                used_suffixes.add(cand)
            return cand
    return pool[start]


def _classify_degree_profile(degree: Optional[str]) -> str:
    if not degree:
        return ""
    dl = degree.lower()
    if any(k in dl for k in ("m.tech", "mtech", "m.sc", "msc", "mca", "ms ", "master", "phd")):
        return "advanced_grad"
    if any(k in dl for k in ("b.com", "bcom", "bba", "b.a", "ba ", "arts", "commerce", "mba", "non-cs", "humanities")):
        return "non_cs"
    return "ug_tech"


def _topic_keywords(topic: str) -> List[str]:
    words = re.findall(r"[A-Za-z0-9+#.-]{3,}", topic or "")
    out = []
    for w in words:
        wl = w.lower().strip(".,:-")
        if wl and wl not in _STOPWORDS:
            out.append(w)
    return out


def _fallback_entry(domain: str, base_topic: str, phase_number: int, day_number: int = 1) -> dict:
    """Synthesize concrete, phase- and keyword-matched content if a custom topic misses CONTENT_BANK."""
    kind = _infer_kind(domain, base_topic, phase_number)
    parts = [p.strip() for p in re.split(r"(?:->|[:&,/\\-])+", base_topic) if p.strip()]
    focus_a = parts[0] if parts else base_topic
    focus_b = ", ".join(parts[1:3]) if len(parts) > 1 else focus_a
    tl = base_topic.lower()

    if kind == "sql" or any(k in tl for k in ("sql", "query", "join", "window", "database", "postgres", "index")):
        return {
            "kind": "data",
            "o": f"Understand {focus_b} semantics, execution ordering, and performance implications when querying relational datasets for {domain}.",
            "p": f"Write and run 5 realistic SQL queries practicing {focus_b} on a sample multi-table dataset and inspect EXPLAIN timing.",
            "q": [
                f"How does SQL evaluate {focus_a} logically relative to WHERE, GROUP BY, and ORDER BY?",
                f"Write a query demonstrating {focus_b} cleanly without duplicate join inflation.",
                f"What indexing or cardinality issue causes {focus_a} queries to slow down on large tables?",
            ],
            "d": f"Annotated `.sql` script with 5 verified queries and EXPLAIN plan notes on {focus_b}.",
        }
    if any(k in tl for k in ("api", "rest", "fastapi", "endpoint", "http", "auth", "jwt", "webhook")):
        return {
            "kind": "code",
            "o": f"Implement reliable request/response contracts, status handling, and validation rules for {focus_b} in production services.",
            "p": f"Build a working API endpoint exercising {focus_b}, validate payloads with explicit error codes, and test with 4 curl/pytest cases.",
            "q": [
                f"What HTTP status codes and schema contracts matter most when designing {focus_b}?",
                f"How do you validate malformed requests safely in {focus_a} without leaking stack traces?",
                f"How would you handle timeouts, retries, or rate limits around {focus_a}?",
            ],
            "d": f"Runnable API route module implementing {focus_b} with passing positive and negative tests.",
        }
    if kind == "ai" or any(k in tl for k in ("llm", "prompt", "rag", "embedding", "model", "neural", "transformer", "agent")):
        return {
            "kind": "ai",
            "o": f"Grasp how {focus_b} mechanics govern output accuracy, latency, and grounding inside modern {domain} workflows.",
            "p": f"Build a focused Python experiment exercising {focus_b} on 10 representative samples and compare output quality metrics.",
            "q": [
                f"What core reliability or accuracy problem does {focus_b} solve in {domain} pipelines?",
                f"How do you evaluate {focus_a} systematically across edge or noisy inputs?",
                f"What failure mode or latency bottleneck emerges first when scaling {focus_b}?",
            ],
            "d": f"Python notebook or script documenting {focus_b} experiments with a 10-sample evaluation table.",
        }
    if kind == "aptitude":
        return {
            "kind": "aptitude",
            "o": f"Master problem-recognition shortcuts, formula accuracy, and common trap avoidance for {focus_b} placement rounds.",
            "p": f"Solve a timed 20-question drill focused on {focus_b} and catalog every skipped or wrong step.",
            "q": [
                f"Which shortcut or ratio identity saves the most time on {focus_a} questions?",
                f"What common wording or unit-conversion trap causes errors in {focus_b}?",
                "How do you decide within 15 seconds whether to solve, estimate, or skip a lengthy set?",
            ],
            "d": f"Completed 20-question timed drill sheet on {focus_b} with an error-analysis log.",
        }
    if kind == "mock":
        return {
            "kind": "mock",
            "o": f"Practice structured thinking, tradeoff communication, and live execution under interview pressure for {focus_b}.",
            "p": f"Complete a 45-minute simulated round on {focus_b}, check edge cases aloud, and score weak transitions.",
            "q": [
                f"How do you structure your first 2 minutes before diving into {focus_b} in a live interview?",
                f"Which edge case or constraint clarification changes your approach to {focus_a}?",
                f"What tradeoff summary closes a {focus_b} discussion cleanly for a senior interviewer?",
            ],
            "d": f"Timed mock scorecard for {focus_b} listing 3 strengths and 2 concrete fixes.",
        }

    phase_verbs = {
        1: ("Understand foundational rules and mental models behind", "Step through concrete toy examples illustrating", "Annotated concept note + verified working examples on"),
        2: ("Implement and debug production patterns for", "Build and benchmark an interactive exercise applying", "Tested implementation module demonstrating"),
        3: ("Architect, test, and integrate a portfolio milestone using", "Ship an end-to-end feature module incorporating", "Working project milestone repository with tests for"),
        4: ("Articulate tradeoffs cleanly and drill interview scenarios on", "Solve a timed 45-minute challenge focused on", "Timed interview drill summary and cheat-sheet for"),
    }
    o_v, p_v, d_v = phase_verbs.get(phase_number, phase_verbs[2])
    return {
        "kind": kind,
        "o": f"{o_v} {focus_b} so you can reason about practical {domain} workflows confidently.",
        "p": f"{p_v} {focus_b} using realistic inputs and record verified outcomes.",
        "q": [
            f"Why does {focus_a} matter in day-to-day {domain} engineering, and how does it work under the hood?",
            f"Walk through how you would debug or verify {focus_b} when given unexpected inputs.",
            f"Compare {focus_a} against an alternative approach—when would a team avoid it?",
        ],
        "d": f"{d_v} {focus_b}.",
    }


def is_generic_or_placeholder(text: str, field_kind: str = "", base_topic: str = "") -> bool:
    """Detect legacy template strings, generic filler, or placeholder boilerplate."""
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()
    if len(cleaned) < 18:
        return True
    for pat in _LEGACY_GENERIC_PATTERNS:
        if pat.search(cleaned):
            return True
    return False


def _has_repeated_question(questions: List[str]) -> bool:
    norm_qs = [_norm_key(q) for q in questions if q and q.strip()]
    return len(norm_qs) < 2 or len(set(norm_qs)) < len(norm_qs)


def get_day_content(
    domain: str,
    base_topic: str,
    day_number: int,
    phase_number: int,
    skill_level: str = "Intermediate",
    pass_num: int = 1,
    used_fields: Optional[Dict[str, set]] = None,
    daily_hours: str = "2 Hours",
    degree: Optional[str] = None,
    duration_days: int = 90,
) -> Tuple[List[str], List[str], List[str], str, bool]:
    """Return (objectives, coding_exercises, interview_questions, mini_assignment, matched_bank).

    Adapts to skill level, daily study hours, educational background, phase, and duration,
    while guaranteeing strict uniqueness across every day in the roadmap.
    """
    clean_base, detected_pass = strip_deepening_suffix(base_topic)
    eff_pass = max(pass_num, detected_pass)

    entry = _lookup_entry(domain, clean_base)
    matched = entry is not None
    if entry is None:
        entry = _fallback_entry(domain, clean_base, phase_number, day_number)

    kind = entry.get("kind") or _infer_kind(domain, clean_base, phase_number)
    level = skill_level if skill_level in ("Beginner", "Intermediate", "Advanced") else "Intermediate"
    hours_str = daily_hours or "2 Hours"
    degree_prof = _classify_degree_profile(degree)

    obj_base = entry["o"]
    prac_base = entry["p"]
    qs_base = list(entry["q"][:3])
    deliv_base = entry["d"]

    suffix_pool_used = used_fields.setdefault("suffix", set()) if used_fields is not None else None

    # 1. Objective adaptation (educational background + phase lens, kept subtle & non-repetitive)
    obj_text = _clamp(obj_base, 220)
    if degree_prof == "non_cs" and phase_number == 1 and day_number % 3 == 1:
        obj_text = _append_within(obj_text, "Build intuitive mental models cleanly step by step.", 220)
    elif degree_prof == "advanced_grad" and phase_number in (2, 3) and level == "Advanced" and day_number % 4 == 0:
        obj_text = _append_within(obj_text, "Evaluate quantitative tradeoffs rigorously.", 220)

    # 2. Practice adaptation (hours-achievable + rotated non-repeating skill cue)
    if "1" in hours_str and "hour" in hours_str.lower():
        prac_text = _compact_for_one_hour(prac_base)
    else:
        prac_text = prac_base
        level_pool = _PRACTICE_EXTENSIONS.get(kind, _PRACTICE_EXTENSIONS["code"]).get(level, [])
        if "3" in hours_str or "4" in hours_str:
            deep_pool = _DEEP_HOURS_EXTENSIONS.get(phase_number, _DEEP_HOURS_EXTENSIONS[2])
            combined_pool = deep_pool + level_pool
            extra = _select_varied_cue(combined_pool, day_number, len(clean_base), suffix_pool_used)
            prac_text = _append_within(prac_base, extra, 350)
        elif level_pool and (day_number % 2 == 1 or len(prac_base) < 130):
            extra = _select_varied_cue(level_pool, day_number, len(clean_base), suffix_pool_used)
            prac_text = _append_within(prac_base, extra, 350)

    # 3. Interview Question depth
    if len(qs_base) == 3:
        q3 = entry.get(f"q3_{level.lower()}") or qs_base[2]
        if (
            eff_pass == 1
            and level == "Advanced"
            and len(q3) <= 132
            and not any(w in q3.lower() for w in ("scale", "tradeoff", "failure", "bottleneck", "latency"))
        ):
            cand_q3 = f"{q3.rstrip('?.!')} under production scale?"
            if len(cand_q3) <= 160:
                q3 = cand_q3
        qs_base[2] = q3

    deliv_text = _clamp(deliv_base, 220)

    # 4. Multi-pass differentiation for custom durations > 90 days (up to 365 days)
    if eff_pass >= 2:
        p_obj = _PASS_OBJ_TAGS.get(eff_pass, f"Deepening cycle {eff_pass} stress review.")
        p_prac = _PASS_PRAC_TAGS.get(eff_pass, f"Run cycle {eff_pass} timed verification.")
        p_deliv = _PASS_DELIV_TAGS.get(eff_pass, f"Cycle-{eff_pass} verification note")
        obj_text = _append_within(obj_text, p_obj, 220)
        prac_text = _append_within(prac_text, p_prac, 350)
        deliv_text = _append_within(f"[{p_deliv}] {deliv_base}", "", 220)
        qs_base = [
            _clamp(f"[Pass {eff_pass}] {qs_base[0]}", 160),
            _clamp(f"[Pass {eff_pass}] {qs_base[1]}", 160),
            _clamp(f"[Pass {eff_pass}] {qs_base[2]}", 160),
        ]

    # 5. Uniqueness enforcement across all days in the roadmap
    if used_fields is not None:
        if _norm_key(obj_text) in used_fields["o"]:
            obj_text = _clamp(f"Applied checkpoint ({day_number}, {clean_base.split(':')[0]}): {obj_text}", 220)
        if _norm_key(prac_text) in used_fields["p"]:
            prac_text = _clamp(f"Extended drill (Day {day_number}): {prac_text}", 350)
        q_sig = tuple(_norm_key(q) for q in qs_base)
        if q_sig in used_fields["q"]:
            qs_base[2] = _clamp(f"[Scenario #{day_number}] {qs_base[2]}", 160)
            q_sig = tuple(_norm_key(q) for q in qs_base)
        if _norm_key(deliv_text) in used_fields["d"]:
            deliv_text = _clamp(f"[Milestone #{day_number}] {deliv_text}", 220)

        used_fields["o"].add(_norm_key(obj_text))
        used_fields["p"].add(_norm_key(prac_text))
        used_fields["q"].add(q_sig)
        used_fields["d"].add(_norm_key(deliv_text))

    qs_out = [_clamp(q, 160) for q in qs_base]
    return ([obj_text], [prac_text], qs_out, deliv_text, matched)


def resolve_pdf_day_content(
    *,
    domain: str,
    topic: str,
    day_number: int,
    phase_number: int,
    skill_level: str,
    daily_hours: str,
    degree: Optional[str],
    duration_days: int,
    raw_objectives: List[str],
    raw_practice: List[str],
    raw_questions: List[str],
    raw_deliverable: str,
    used_fields: Optional[Dict[str, set]] = None,
) -> dict:
    """Validate existing PDF day content and seamlessly upgrade generic, repetitive, or weak fields."""
    base_topic, pass_num = strip_deepening_suffix(topic)
    if used_fields is None:
        used_fields = {"o": set(), "p": set(), "q": set(), "d": set(), "suffix": set()}

    obj_joined = " ".join(s.strip() for s in raw_objectives if s and s.strip()).strip()
    prac_joined = " ".join(s.strip() for s in raw_practice if s and s.strip()).strip()
    qs_clean = [q.strip() for q in raw_questions if q and q.strip()]
    deliv_clean = (raw_deliverable or "").strip()

    obj_bad = (
        is_generic_or_placeholder(obj_joined, "o", base_topic)
        or _norm_key(obj_joined) in used_fields["o"]
    )
    prac_bad = (
        is_generic_or_placeholder(prac_joined, "p", base_topic)
        or _norm_key(prac_joined) in used_fields["p"]
    )
    qs_bad = (
        len(qs_clean) < 2
        or _has_repeated_question(qs_clean)
        or any(is_generic_or_placeholder(q, "q", base_topic) for q in qs_clean)
        or tuple(_norm_key(q) for q in qs_clean) in used_fields["q"]
    )
    deliv_bad = (
        is_generic_or_placeholder(deliv_clean, "d", base_topic)
        or _norm_key(deliv_clean) in used_fields["d"]
    )

    if obj_bad or prac_bad or qs_bad or deliv_bad:
        probe_used = {k: set(v) for k, v in used_fields.items()}
        gen_o, gen_p, gen_q, gen_d, _ = get_day_content(
            domain=domain,
            base_topic=base_topic,
            day_number=day_number,
            phase_number=phase_number,
            skill_level=skill_level,
            pass_num=pass_num,
            used_fields=probe_used,
            daily_hours=daily_hours,
            degree=degree,
            duration_days=duration_days,
        )
        if "suffix" in probe_used:
            used_fields.setdefault("suffix", set()).update(probe_used["suffix"])
        final_o = gen_o if obj_bad else [obj_joined]
        final_p = gen_p if prac_bad else [prac_joined]
        final_q = gen_q if qs_bad else qs_clean
        final_d = gen_d if deliv_bad else deliv_clean
    else:
        final_o = [obj_joined]
        final_p = [prac_joined]
        final_q = qs_clean
        final_d = deliv_clean

    # Ensure finalized items are always registered so downstream days cannot collide
    used_fields["o"].add(_norm_key(" ".join(final_o)))
    used_fields["p"].add(_norm_key(" ".join(final_p)))
    used_fields["q"].add(tuple(_norm_key(q) for q in final_q))
    used_fields["d"].add(_norm_key(final_d))

    return {
        "objectives": final_o,
        "practice": final_p,
        "questions": final_q,
        "deliverable": final_d,
    }
