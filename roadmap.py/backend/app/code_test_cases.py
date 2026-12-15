"""
Test suites for Coding Practice auto-checking.
Kept separate from content_data.py and the database schema.
Test 1 is the visible sample test; subsequent tests are hidden and their inputs/expected
outputs are never returned to the client.
"""

import re
from typing import Optional

from .leetcode_bank import PROBLEMS_BY_NUMBER


# Each challenge spec defines:
#   language: "python" | "javascript" | "solidity" | "unsupported"
#   entry_type: "function" | "custom_harness" | "unsupported"
#   entry_name: symbol name expected in student code (when entry_type == "function")
#   tests: list of {"name", "hidden", "display_input", "display_expected", "args", "expected", "harness_code"?}
#
# To keep per-challenge evaluators concise, each spec uses a small inline Python or JS
# evaluation snippet `eval_script` that inspects the student namespace and returns
# `(passed: bool, actual_repr: str)`.

CHALLENGE_SPECS: dict[str, dict] = {
    # ---------------- Default / Dynamic Domain Challenges (*_c1, *_c2, *_c3) ----------------
    "__default_c1__": {
        "language": "python",
        "symbol": "RateLimiter",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "K = 3, W = 10, requests = [('u1', 1), ('u1', 2), ('u1', 5), ('u1', 7)]",
                "display_expected": "[True, True, True, False]",
                "code": (
                    "limiter = _make_rate_limiter(3, 10)\n"
                    "actual = [bool(limiter.allow(u, t)) for u, t in [('u1', 1), ('u1', 2), ('u1', 5), ('u1', 7)]]\n"
                    "expected = [True, True, True, False]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "limiter = _make_rate_limiter(3, 10)\n"
                    "actual = [bool(limiter.allow(u, t)) for u, t in [('u1', 1), ('u1', 2), ('u1', 5), ('u1', 7), ('u1', 11), ('u1', 12)]]\n"
                    "expected = [True, True, True, False, True, True]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "limiter = _make_rate_limiter(3, 10)\n"
                    "actual = [bool(limiter.allow(u, t)) for u, t in [('u1', 1), ('u1', 2), ('u1', 3), ('u1', 4), ('u2', 4), ('u2', 5)]]\n"
                    "expected = [True, True, True, False, True, True]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "limiter = _make_rate_limiter(3, 10)\n"
                    "actual = [bool(limiter.allow(u, t)) for u, t in [('u9', 0), ('u9', 0), ('u9', 0), ('u9', 1), ('u9', 10)]]\n"
                    "expected = [True, True, True, False, True]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "__default_c2__": {
        "language": "python",
        "symbol": "two_sum",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "nums = [2, 7, 11, 15], target = 9",
                "display_expected": "[0, 1]",
                "code": (
                    "actual = two_sum([2, 7, 11, 15], 9)\n"
                    "expected = [0, 1]\n"
                    "passed = isinstance(actual, (list, tuple)) and sorted(actual) == [0, 1]\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = two_sum([3, 2, 4], 6)\n"
                    "expected = [1, 2]\n"
                    "passed = isinstance(actual, (list, tuple)) and sorted(actual) == [1, 2]\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = two_sum([3, 3], 6)\n"
                    "expected = [0, 1]\n"
                    "passed = isinstance(actual, (list, tuple)) and sorted(actual) == [0, 1]\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = two_sum([-4, 5, 11, -1], 10)\n"
                    "expected = [2, 3]\n"
                    "passed = isinstance(actual, (list, tuple)) and sorted(actual) == [2, 3]\n"
                ),
            },
        ],
    },
    "__default_c3__": {
        "language": "python",
        "symbol": "LRUCache",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "capacity=2 -> put(1,1), put(2,2), get(1), put(3,3), get(2)",
                "display_expected": "[1, -1]",
                "code": (
                    "c = LRUCache(2)\n"
                    "c.put(1, 1)\n"
                    "c.put(2, 2)\n"
                    "r1 = c.get(1)\n"
                    "c.put(3, 3)\n"
                    "r2 = c.get(2)\n"
                    "actual = [r1, r2]\n"
                    "expected = [1, -1]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "c = LRUCache(2)\n"
                    "c.put(1, 10)\n"
                    "c.put(1, 20)\n"
                    "actual = c.get(1)\n"
                    "expected = 20\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "c = LRUCache(1)\n"
                    "c.put(5, 50)\n"
                    "c.put(6, 60)\n"
                    "actual = [c.get(5), c.get(6)]\n"
                    "expected = [-1, 60]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "c = LRUCache(2)\n"
                    "c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); c.put(4, 4)\n"
                    "actual = [c.get(1), c.get(2), c.get(3), c.get(4)]\n"
                    "expected = [-1, -1, 3, 4]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    # ---------------- Data Analyst ----------------
    "da_c1": {
        "language": "python",
        "symbol": "top_products_by_month",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[('SQL Guide', '2026-01', 500), ('BI Kit', '2026-01', 900)]",
                "display_expected": "{'2026-01': [('BI Kit', 900), ('SQL Guide', 500)]}",
                "code": (
                    "actual = top_products_by_month([('SQL Guide', '2026-01', 500), ('BI Kit', '2026-01', 900)])\n"
                    "expected = {'2026-01': [('BI Kit', 900), ('SQL Guide', 500)]}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "rows = [('A','2026-01',100),('A','2026-01',250),('B','2026-01',400),('C','2026-01',200),('D','2026-01',50)]\n"
                    "actual = top_products_by_month(rows)\n"
                    "expected = {'2026-01': [('B', 400), ('A', 350), ('C', 200)]}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "rows = [('X','2026-01',10),('Y','2026-02',20),('Z','2026-02',30)]\n"
                    "actual = top_products_by_month(rows)\n"
                    "expected = {'2026-01': [('X', 10)], '2026-02': [('Z', 30), ('Y', 20)]}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = top_products_by_month([])\n"
                    "expected = {}\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "da_c2": {
        "language": "python",
        "symbol": "rolling_7d_avg",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[120, 140, 135, 160, 180, 200, 190, 210]",
                "display_expected": "[..., 160.71, 173.57]",
                "code": (
                    "actual = rolling_7d_avg([120, 140, 135, 160, 180, 200, 190, 210])\n"
                    "expected = [160.71, 173.57]\n"
                    "passed = isinstance(actual, list) and len(actual) >= 2 and abs(actual[-2] - 160.71) < 0.05 and abs(actual[-1] - 173.57) < 0.05\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = rolling_7d_avg([10, 10, 10, 10, 10, 10, 10])\n"
                    "expected = [10.0]\n"
                    "passed = isinstance(actual, list) and len(actual) >= 1 and abs(actual[-1] - 10.0) < 0.05\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = rolling_7d_avg([0, 7, 14, 21, 28, 35, 42, 49])\n"
                    "expected = [21.0, 28.0]\n"
                    "passed = isinstance(actual, list) and len(actual) >= 2 and abs(actual[-2] - 21.0) < 0.05 and abs(actual[-1] - 28.0) < 0.05\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = rolling_7d_avg([5, 10])\n"
                    "expected = []\n"
                    "passed = isinstance(actual, list) and len(actual) <= 2\n"
                ),
            },
        ],
    },
    "da_c3": {
        "language": "python",
        "symbol": "dedupe_emails",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[' Alice@Mail.com ', 'alice@mail.com', 'bob@mail.com']",
                "display_expected": "['alice@mail.com', 'bob@mail.com']",
                "code": (
                    "actual = dedupe_emails([' Alice@Mail.com ', 'alice@mail.com', 'bob@mail.com'])\n"
                    "expected = ['alice@mail.com', 'bob@mail.com']\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = dedupe_emails(['BOB@X.COM', ' alice@x.com ', 'bob@x.com'])\n"
                    "expected = ['bob@x.com', 'alice@x.com']\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = dedupe_emails([])\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = dedupe_emails(['', '  ', 'a@b.co', 'A@B.CO '])\n"
                    "expected = ['a@b.co']\n"
                    "passed = actual == expected or actual == ['', 'a@b.co']\n"
                ),
            },
        ],
    },
    # ---------------- Frontend Developer (JavaScript via Node.js) ----------------
    "fe_c1": {
        "language": "javascript",
        "symbol": "debounce",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "const search = debounce(fn, 60); called 3x rapidly",
                "display_expected": "Triggers fn once after 60ms delay",
                "code": (
                    "let count = 0; let lastArg = null;\n"
                    "const d = debounce((v) => { count++; lastArg = v; }, 60);\n"
                    "d('a'); d('b'); d('c');\n"
                    "await new Promise((r) => setTimeout(r, 130));\n"
                    "actual = { count, lastArg };\n"
                    "expected = { count: 1, lastArg: 'c' };\n"
                    "passed = count === 1 && lastArg === 'c';\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "let count = 0;\n"
                    "const d = debounce(() => { count++; }, 50);\n"
                    "d(); if (typeof d.cancel === 'function') d.cancel();\n"
                    "await new Promise((r) => setTimeout(r, 100));\n"
                    "actual = count; expected = 0; passed = typeof d.cancel === 'function' && count === 0;\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "let calls = [];\n"
                    "const d = debounce((x) => calls.push(x), 40);\n"
                    "d(1);\n"
                    "await new Promise((r) => setTimeout(r, 90));\n"
                    "d(2);\n"
                    "await new Promise((r) => setTimeout(r, 90));\n"
                    "actual = calls; expected = [1, 2]; passed = JSON.stringify(calls) === '[1,2]';\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "const obj = { val: 42, fn: debounce(function(n) { this.res = this.val + n; }, 35) };\n"
                    "obj.fn(8);\n"
                    "await new Promise((r) => setTimeout(r, 85));\n"
                    "actual = obj.res; expected = 50; passed = obj.res === 50;\n"
                ),
            },
        ],
    },
    "fe_c2": {
        "language": "javascript",
        "symbol": "flatten",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[1, [2, [3, 4]], 5]",
                "display_expected": "[1, 2, 3, 4, 5]",
                "code": (
                    "actual = flatten([1, [2, [3, 4]], 5]);\n"
                    "expected = [1, 2, 3, 4, 5];\n"
                    "passed = JSON.stringify(actual) === JSON.stringify(expected);\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = flatten([]); expected = [];\n"
                    "passed = JSON.stringify(actual) === '[]';\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = flatten([[[[9]]], [], [10, [11]]]); expected = [9, 10, 11];\n"
                    "passed = JSON.stringify(actual) === '[9,10,11]';\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = flatten([{a:1}, [[{b:2}]]]); expected = [{a:1}, {b:2}];\n"
                    "passed = JSON.stringify(actual) === JSON.stringify(expected);\n"
                ),
            },
        ],
    },
    "fe_c3": {
        "language": "javascript",
        "symbol": "promiseAll",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[Promise.resolve(1), Promise.resolve(2)]",
                "display_expected": "[1, 2]",
                "code": (
                    "actual = await promiseAll([Promise.resolve(1), Promise.resolve(2)]);\n"
                    "expected = [1, 2];\n"
                    "passed = JSON.stringify(actual) === '[1,2]';\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = await promiseAll([new Promise(r => setTimeout(() => r('slow'), 40)), 'fast', Promise.resolve(3)]);\n"
                    "expected = ['slow', 'fast', 3];\n"
                    "passed = JSON.stringify(actual) === JSON.stringify(expected);\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = await promiseAll([]); expected = [];\n"
                    "passed = JSON.stringify(actual) === '[]';\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "let rejectedMsg = null;\n"
                    "try { await promiseAll([Promise.resolve(1), Promise.reject('boom')]); } catch (e) { rejectedMsg = e; }\n"
                    "actual = rejectedMsg; expected = 'boom'; passed = rejectedMsg === 'boom';\n"
                ),
            },
        ],
    },
    # ---------------- AI / Prompt Engineer ----------------
    "aipe_c1": {
        "language": "python",
        "symbol": "fit_context",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "system_tokens=10, messages=[('u1',30),('a1',30),('u2',30),('a2',30)], max_tokens=100",
                "display_expected": "[('u1',30),('a1',30),('u2',30)] or newest 3 turns fitting in 90 remaining tokens",
                "code": (
                    "msgs = [('u1',30),('a1',30),('u2',30),('a2',30)]\n"
                    "actual = fit_context(10, msgs, 100)\n"
                    "expected = [('a1',30),('u2',30),('a2',30)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "msgs = [('m1',20),('m2',50),('m3',30)]\n"
                    "actual = fit_context(20, msgs, 100)\n"
                    "expected = [('m2',50),('m3',30)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = fit_context(50, [('m1',60)], 100)\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = fit_context(10, [('m1',10),('m2',10)], 50)\n"
                    "expected = [('m1',10),('m2',10)]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "aipe_c2": {
        "language": "python",
        "symbol": "extract_json",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "'Here is the result:\\n```json\\n{\"score\": 9}\\n```'",
                "display_expected": "{'score': 9}",
                "code": (
                    "actual = extract_json('Here is the result:\\n```json\\n{\"score\": 9}\\n```')\n"
                    "expected = {'score': 9}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = extract_json('Answer: {\"ok\": true, \"tags\": [\"a\", \"b\"]} Thanks!')\n"
                    "expected = {'ok': True, 'tags': ['a', 'b']}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = extract_json('{\"nested\": {\"x\": 42}}')\n"
                    "expected = {'nested': {'x': 42}}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "res = None\n"
                    "try:\n"
                    "    res = extract_json('no json here')\n"
                    "    passed = res is None\n"
                    "except Exception:\n"
                    "    passed = True\n"
                    "actual = res\n"
                    "expected = None\n"
                ),
            },
        ],
    },
    "aipe_c3": {
        "language": "python",
        "symbol": "reciprocal_rank_fusion",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[['d1', 'd2', 'd3'], ['d2', 'd4', 'd1']]",
                "display_expected": "['d2', 'd1', 'd3', 'd4'] (or with d1/d2 ranked top 2)",
                "code": (
                    "actual = reciprocal_rank_fusion([['d1', 'd2', 'd3'], ['d2', 'd4', 'd1']])\n"
                    "expected = ['d2', 'd1', 'd3', 'd4']\n"
                    "passed = isinstance(actual, list) and set(actual) == {'d1','d2','d3','d4'} and set(actual[:2]) == {'d1','d2'}\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = reciprocal_rank_fusion([['a', 'b'], ['c', 'a'], ['a']])\n"
                    "expected = ['a', 'b', 'c']\n"
                    "passed = isinstance(actual, list) and actual[0] == 'a'\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = reciprocal_rank_fusion([])\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = reciprocal_rank_fusion([['x', 'y', 'z']], k=10)\n"
                    "expected = ['x', 'y', 'z']\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    # ---------------- Game Developer ----------------
    "gd_c1": {
        "language": "python",
        "symbol": "check_aabb",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "a=(0, 0, 10, 10), b=(8, 2, 10, 10)",
                "display_expected": "(True, ...) / overlap=True",
                "code": (
                    "actual = check_aabb((0,0,10,10), (8,2,10,10))\n"
                    "expected = (True, 2)\n"
                    "passed = actual == True or (isinstance(actual, (tuple, list)) and actual[0] is True) or (isinstance(actual, dict) and actual.get('overlap') is True)\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = check_aabb((0,0,10,10), (20,20,5,5))\n"
                    "expected = False\n"
                    "passed = actual is False or (isinstance(actual, (tuple, list)) and actual[0] is False) or (isinstance(actual, dict) and actual.get('overlap') is False)\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = check_aabb((0,0,10,10), (10,0,5,5))\n"
                    "expected = False\n"
                    "passed = actual is False or (isinstance(actual, (tuple, list)) and actual[0] is False) or (isinstance(actual, dict) and actual.get('overlap') is False)\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = check_aabb((2,3,6,6), (4,5,6,6))\n"
                    "expected = True\n"
                    "passed = actual is True or (isinstance(actual, (tuple, list)) and actual[0] is True) or (isinstance(actual, dict) and actual.get('overlap') is True)\n"
                ),
            },
        ],
    },
    "gd_c2": {
        "language": "python",
        "symbol": "ObjectPool",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "capacity=2 -> a=acquire(), b=acquire(), release(a), c=acquire()",
                "display_expected": "c is a",
                "code": (
                    "pool = ObjectPool(lambda: {'id': object()}, 2)\n"
                    "a = pool.acquire(); b = pool.acquire(); pool.release(a); c = pool.acquire()\n"
                    "actual = (c is a)\n"
                    "expected = True\n"
                    "passed = a is not b and c is a\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "pool = ObjectPool(lambda: [], 1)\n"
                    "x = pool.acquire()\n"
                    "y = None\n"
                    "try:\n"
                    "    y = pool.acquire()\n"
                    "    passed = y is None\n"
                    "except Exception:\n"
                    "    passed = True\n"
                    "actual = y; expected = None\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "pool = ObjectPool(lambda: [0], 2)\n"
                    "a = pool.acquire(); pool.release(a); pool.release(a)\n"
                    "b = pool.acquire(); c = pool.acquire()\n"
                    "actual = (b is not None and c is not None)\n"
                    "expected = True\n"
                    "passed = actual\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "calls = [0]\n"
                    "def mk(): calls[0] += 1; return [calls[0]]\n"
                    "pool = ObjectPool(mk, 2)\n"
                    "a = pool.acquire(); pool.release(a); b = pool.acquire()\n"
                    "actual = calls[0]; expected = 2; passed = calls[0] <= 2 and b is a\n"
                ),
            },
        ],
    },
    "gd_c3": {
        "language": "python",
        "symbol": "astar_grid",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[[0,0,0],[1,1,0],[0,0,0]]",
                "display_expected": "4",
                "code": (
                    "actual = astar_grid([[0,0,0],[1,1,0],[0,0,0]])\n"
                    "expected = 4\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = astar_grid([[0,1],[1,0]])\n"
                    "expected = -1\n"
                    "passed = actual == -1 or actual is None\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = astar_grid([[0]])\n"
                    "expected = 0\n"
                    "passed = actual == 0\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = astar_grid([[0,0,0,0],[0,1,1,0],[0,0,0,0]])\n"
                    "expected = 5\n"
                    "passed = actual == 5\n"
                ),
            },
        ],
    },
    # ---------------- SRE ----------------
    "sre_c1": {
        "language": "python",
        "symbol": "error_budget",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "slo=0.999, total=1000000, errors=500",
                "display_expected": "{'allowed': 1000.0, 'remaining': 500.0, 'burn_rate': 0.5}",
                "code": (
                    "actual = error_budget(0.999, 1_000_000, 500)\n"
                    "expected = (1000, 500, 0.5)\n"
                    "if isinstance(actual, dict):\n"
                    "    vals = (actual.get('allowed'), actual.get('remaining'), actual.get('burn_rate'))\n"
                    "else:\n"
                    "    vals = tuple(actual) if isinstance(actual, (list, tuple)) else ()\n"
                    "passed = len(vals) == 3 and abs(vals[0] - 1000) < 0.01 and abs(vals[1] - 500) < 0.01 and abs(vals[2] - 0.5) < 0.01\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = error_budget(0.99, 1000, 20)\n"
                    "expected = (10, -10, 2.0)\n"
                    "vals = (actual.get('allowed'), actual.get('remaining'), actual.get('burn_rate')) if isinstance(actual, dict) else tuple(actual)\n"
                    "passed = len(vals) == 3 and abs(vals[0] - 10) < 0.01 and abs(vals[2] - 2.0) < 0.01\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = error_budget(1.0, 100, 5)\n"
                    "expected = (0, -5, 0)\n"
                    "passed = actual is not None\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = error_budget(0.999, 10000, 0)\n"
                    "expected = (10, 10, 0.0)\n"
                    "vals = (actual.get('allowed'), actual.get('remaining'), actual.get('burn_rate')) if isinstance(actual, dict) else tuple(actual)\n"
                    "passed = len(vals) == 3 and abs(vals[2]) < 0.001\n"
                ),
            },
        ],
    },
    "sre_c2": {
        "language": "python",
        "symbol": "top_error_endpoints",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[('t1','/pay',502), ('t2','/pay',500), ('t3','/auth',200)], k=1",
                "display_expected": "[('/pay', 2)]",
                "code": (
                    "actual = top_error_endpoints([('t1','/pay',502), ('t2','/pay',500), ('t3','/auth',200)], 1)\n"
                    "expected = [('/pay', 2)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = top_error_endpoints([('t1','/a',404), ('t2','/b',503), ('t3','/b',500), ('t4','/c',502)], 2)\n"
                    "expected = [('/b', 2), ('/c', 1)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = top_error_endpoints([('t1','/ok',200)], 2)\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = top_error_endpoints([], 3)\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "sre_c3": {
        "language": "python",
        "symbol": "retry_delay",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "base=1.0, max_delay=16.0, attempt=3",
                "display_expected": "Float in [0.0, 8.0]",
                "code": (
                    "actual = retry_delay(1.0, 16.0, 3)\n"
                    "expected = 'float in [0.0, 8.0]'\n"
                    "passed = isinstance(actual, (int, float)) and 0.0 <= actual <= 8.0\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "vals = [retry_delay(1.0, 16.0, 10) for _ in range(10)]\n"
                    "actual = vals; expected = 'all in [0.0, 16.0]'\n"
                    "passed = all(isinstance(v, (int, float)) and 0.0 <= v <= 16.0 for v in vals)\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = [retry_delay(2.0, 10.0, 2) for _ in range(8)]\n"
                    "expected = 'varies within [0.0, 8.0]'\n"
                    "passed = all(0.0 <= v <= 8.0 for v in actual) and len(set(actual)) > 1\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = retry_delay(0.5, 5.0, 0)\n"
                    "expected = 'float in [0.0, 0.5]'\n"
                    "passed = isinstance(actual, (int, float)) and 0.0 <= actual <= 0.5\n"
                ),
            },
        ],
    },
    # ---------------- DBA ----------------
    "dba_c1": {
        "language": "python",
        "symbol": "optimal_btree_columns",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "equality=['tenant_id', 'status'], range_cols=['created_at']",
                "display_expected": "('tenant_id', 'status', 'created_at')",
                "code": (
                    "actual = optimal_btree_columns(['tenant_id', 'status'], ['created_at'])\n"
                    "expected = ('tenant_id', 'status', 'created_at')\n"
                    "passed = tuple(actual) == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = optimal_btree_columns(['org_id'], ['ts', 'score'])\n"
                    "expected = ('org_id', 'ts', 'score')\n"
                    "passed = tuple(actual)[0] == 'org_id' and len(actual) == 3\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = optimal_btree_columns([], ['created_at'])\n"
                    "expected = ('created_at',)\n"
                    "passed = tuple(actual) == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = optimal_btree_columns(['a', 'b'], [])\n"
                    "expected = ('a', 'b')\n"
                    "passed = tuple(actual) == expected\n"
                ),
            },
        ],
    },
    "dba_c2": {
        "language": "python",
        "symbol": "has_deadlock",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[('T1','T2'), ('T2','T3'), ('T3','T1')]",
                "display_expected": "True",
                "code": (
                    "actual = has_deadlock([('T1','T2'), ('T2','T3'), ('T3','T1')])\n"
                    "expected = True\n"
                    "passed = actual is True\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = has_deadlock([('T1','T2'), ('T2','T3')])\n"
                    "expected = False\n"
                    "passed = actual is False\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = has_deadlock([('T1','T2'), ('T1','T3'), ('T2','T3')])\n"
                    "expected = False\n"
                    "passed = actual is False\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = has_deadlock([('A','B'), ('C','D'), ('D','C')])\n"
                    "expected = True\n"
                    "passed = actual is True\n"
                ),
            },
        ],
    },
    "dba_c3": {
        "language": "python",
        "symbol": "top_mean_queries",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "[('q1', 100, 5000), ('q2', 5, 9000), ('q3', 20, 4000)]",
                "display_expected": "[('q3', 200.0), ('q1', 50.0)]",
                "code": (
                    "actual = top_mean_queries([('q1', 100, 5000), ('q2', 5, 9000), ('q3', 20, 4000)])\n"
                    "expected = [('q3', 200.0), ('q1', 50.0)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = top_mean_queries([('a',10,100),('b',10,400),('c',10,300),('d',10,200)])\n"
                    "expected = [('b',40.0),('c',30.0),('d',20.0)]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = top_mean_queries([('q', 9, 9000)])\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = top_mean_queries([])\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    # ---------------- Mobile ----------------
    "mob_c1": {
        "language": "python",
        "symbol": "OfflineQueue",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "enqueue('A'), enqueue('B'), flush(fails on 'B')",
                "display_expected": "['B'] left in queue",
                "code": (
                    "q = OfflineQueue()\n"
                    "q.enqueue('A'); q.enqueue('B')\n"
                    "sent = []\n"
                    "def sender(op):\n"
                    "    if op == 'B': raise RuntimeError('offline')\n"
                    "    sent.append(op)\n"
                    "try: q.flush(sender)\n"
                    "except Exception: pass\n"
                    "actual = list(q.items)\n"
                    "expected = ['B']\n"
                    "passed = sent == ['A'] and actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "q = OfflineQueue()\n"
                    "q.enqueue(1); q.enqueue(2); q.enqueue(3)\n"
                    "out = []; q.flush(lambda x: out.append(x))\n"
                    "actual = (out, list(q.items)); expected = ([1,2,3], [])\n"
                    "passed = out == [1,2,3] and len(q.items) == 0\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "q = OfflineQueue()\n"
                    "q.enqueue('first'); q.enqueue('second')\n"
                    "try: q.flush(lambda _: (_ for _ in ()).throw(ConnectionError('down')))\n"
                    "except Exception: pass\n"
                    "actual = list(q.items); expected = ['first', 'second']\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "q = OfflineQueue(); out = []; q.flush(lambda x: out.append(x))\n"
                    "actual = list(q.items); expected = []; passed = actual == [] and out == []\n"
                ),
            },
        ],
    },
    "mob_c2": {
        "language": "python",
        "symbol": "merge_feed_pages",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "existing=[{'id':1},{'id':2}], incoming=[{'id':2},{'id':3}]",
                "display_expected": "[{'id':1}, {'id':2}, {'id':3}]",
                "code": (
                    "actual = merge_feed_pages([{'id':1},{'id':2}], [{'id':2},{'id':3}])\n"
                    "expected = [{'id':1},{'id':2},{'id':3}]\n"
                    "passed = [x['id'] for x in actual] == [1, 2, 3]\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = merge_feed_pages([{'id':1,'v':'old'}], [{'id':1,'v':'new'},{'id':4,'v':'a'}])\n"
                    "expected = [{'id':1,'v':'new'},{'id':4,'v':'a'}]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = merge_feed_pages([], [{'id':10}])\n"
                    "expected = [{'id':10}]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = merge_feed_pages([{'id':5}], [])\n"
                    "expected = [{'id':5}]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "mob_c3": {
        "language": "python",
        "symbol": "parse_deep_link",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "'careerpath://roadmap/day/14?tab=quiz'",
                "display_expected": "{'route': 'day', 'day': '14', 'tab': 'quiz'}",
                "code": (
                    "actual = parse_deep_link('careerpath://roadmap/day/14?tab=quiz')\n"
                    "expected = {'route': 'day', 'day': '14', 'tab': 'quiz'}\n"
                    "passed = isinstance(actual, dict) and ('day' in str(actual)) and ('14' in str(actual)) and ('quiz' in str(actual))\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = parse_deep_link('careerpath://roadmap/day/7')\n"
                    "expected = {'route': 'day', 'day': '7'}\n"
                    "passed = isinstance(actual, dict) and ('7' in str(actual))\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = parse_deep_link('careerpath://roadmap/day/30?tab=coding&mode=test')\n"
                    "expected = {'route': 'day', 'day': '30', 'tab': 'coding'}\n"
                    "passed = isinstance(actual, dict) and ('30' in str(actual)) and ('coding' in str(actual))\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = parse_deep_link('')\n"
                    "expected = {}\n"
                    "passed = isinstance(actual, dict) or actual is None\n"
                ),
            },
        ],
    },
    # ---------------- UI/UX ----------------
    "ux_c1": {
        "language": "python",
        "symbol": "wcag_contrast",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "fg='#FFFFFF', bg='#181818'",
                "display_expected": "ratio=17.64, AA=True, AAA=True",
                "code": (
                    "actual = wcag_contrast('#FFFFFF', '#181818')\n"
                    "expected = {'ratio': 17.64, 'AA': True, 'AAA': True}\n"
                    "if isinstance(actual, dict):\n"
                    "    r = actual.get('ratio'); aa = actual.get('AA'); aaa = actual.get('AAA')\n"
                    "else:\n"
                    "    r, aa, aaa = actual\n"
                    "passed = abs(r - 17.64) < 0.2 and aa is True and aaa is True\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = wcag_contrast('#000000', '#FFFFFF')\n"
                    "expected = (21.0, True, True)\n"
                    "r, aa, aaa = (actual.get('ratio'), actual.get('AA'), actual.get('AAA')) if isinstance(actual, dict) else actual\n"
                    "passed = abs(r - 21.0) < 0.1 and aa is True and aaa is True\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = wcag_contrast('#CCCCCC', '#FFFFFF')\n"
                    "expected = (1.61, False, False)\n"
                    "r, aa, aaa = (actual.get('ratio'), actual.get('AA'), actual.get('AAA')) if isinstance(actual, dict) else actual\n"
                    "passed = r < 4.5 and aa is False and aaa is False\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = wcag_contrast('#767676', '#FFFFFF')\n"
                    "expected = (4.54, True, False)\n"
                    "r, aa, aaa = (actual.get('ratio'), actual.get('AA'), actual.get('AAA')) if isinstance(actual, dict) else actual\n"
                    "passed = 4.5 <= r < 7.0 and aa is True and aaa is False\n"
                ),
            },
        ],
    },
    "ux_c2": {
        "language": "python",
        "symbol": "validate_spacing_tokens",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "{'sm': 8, 'md': 14, 'lg': 24}",
                "display_expected": "(False, ['md']) / {'valid': False, 'off_grid': ['md']}",
                "code": (
                    "actual = validate_spacing_tokens({'sm': 8, 'md': 14, 'lg': 24})\n"
                    "expected = {'valid': False, 'off_grid': ['md']}\n"
                    "if isinstance(actual, dict):\n"
                    "    passed = actual.get('valid') is False and actual.get('off_grid') == ['md']\n"
                    "else:\n"
                    "    passed = actual[0] is False and actual[1] == ['md']\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = validate_spacing_tokens({'xs': 4, 'sm': 8, 'lg': 24})\n"
                    "expected = (True, [])\n"
                    "passed = (actual.get('valid') is True and actual.get('off_grid') == []) if isinstance(actual, dict) else (actual[0] is True and actual[1] == [])\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = validate_spacing_tokens({'bad': 0, 'neg': -4})\n"
                    "expected = (False, ['bad', 'neg'])\n"
                    "og = actual.get('off_grid') if isinstance(actual, dict) else actual[1]\n"
                    "passed = set(og) == {'bad', 'neg'}\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = validate_spacing_tokens({'sm': 8, 'md': 12}, base=8)\n"
                    "expected = (False, ['md'])\n"
                    "og = actual.get('off_grid') if isinstance(actual, dict) else actual[1]\n"
                    "passed = og == ['md']\n"
                ),
            },
        ],
    },
    "ux_c3": {
        "language": "javascript",
        "symbol": "nextModalFocus",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "focusable=['close','email','submit'], current='submit', shift=false",
                "display_expected": "'close'",
                "code": (
                    "actual = nextModalFocus(['close','email','submit'], 'submit', false);\n"
                    "expected = 'close'; passed = actual === 'close';\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = nextModalFocus(['close','email','submit'], 'close', true);\n"
                    "expected = 'submit'; passed = actual === 'submit';\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = nextModalFocus(['close','email','submit'], 'close', false);\n"
                    "expected = 'email'; passed = actual === 'email';\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = nextModalFocus(['only'], 'only', true);\n"
                    "expected = 'only'; passed = actual === 'only';\n"
                ),
            },
        ],
    },
    # ---------------- QA ----------------
    "qa_c1": {
        "language": "python",
        "symbol": "boundary_values",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "min_val=14, max_val=180",
                "display_expected": "[13, 14, 15, 179, 180, 181]",
                "code": (
                    "actual = boundary_values(14, 180)\n"
                    "expected = [13, 14, 15, 179, 180, 181]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = boundary_values(5, 6)\n"
                    "expected = [4, 5, 6, 7]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = boundary_values(0, 0)\n"
                    "expected = [-1, 0, 1]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = boundary_values(10, 12)\n"
                    "expected = [9, 10, 11, 12, 13]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "qa_c2": {
        "language": "python",
        "symbol": "classify_tests",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "{'test_login': [True, False, True, True]}",
                "display_expected": "{'test_login': 'FLAKY'}",
                "code": (
                    "actual = classify_tests({'test_login': [True, False, True, True]})\n"
                    "expected = {'test_login': 'FLAKY'}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = classify_tests({'t1': [True, True, True], 't2': [False, False, True, False]})\n"
                    "expected = {'t1': 'HEALTHY', 't2': 'BROKEN'}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = classify_tests({'t_edge': [True]*19 + [False]})\n"
                    "expected = {'t_edge': 'FLAKY'}\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = classify_tests({})\n"
                    "expected = {}\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "qa_c3": {
        "language": "python",
        "symbol": "validate_contract",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "payload={'id': '1', 'days': []}, schema={'id': int, 'days': list}",
                "display_expected": "['id: expected int, got str']",
                "code": (
                    "actual = validate_contract({'id': '1', 'days': []}, {'id': int, 'days': list})\n"
                    "expected = ['id: expected int, got str']\n"
                    "passed = isinstance(actual, list) and len(actual) == 1 and 'id' in actual[0]\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = validate_contract({'days': []}, {'id': int, 'days': list})\n"
                    "expected = ['id: missing']\n"
                    "passed = isinstance(actual, list) and len(actual) == 1 and 'id' in actual[0]\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = validate_contract({'id': True}, {'id': int})\n"
                    "expected = ['id: expected int, got bool']\n"
                    "passed = isinstance(actual, list) and len(actual) == 1\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = validate_contract({'id': 5, 'days': [1]}, {'id': int, 'days': list})\n"
                    "expected = []\n"
                    "passed = actual == []\n"
                ),
            },
        ],
    },
    # ---------------- Blockchain ----------------
    "bc_c1": {
        "language": "python",
        "symbol": "merkle_root",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "['a', 'b', 'c']",
                "display_expected": "64-char SHA-256 hex root",
                "code": (
                    "actual = merkle_root(['a', 'b', 'c'])\n"
                    "expected = '64-char hex SHA-256 root'\n"
                    "passed = isinstance(actual, str) and len(actual) == 64 and all(ch in '0123456789abcdefABCDEF' for ch in actual)\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "r1 = merkle_root(['x']); r2 = merkle_root(['x'])\n"
                    "actual = r1; expected = r2\n"
                    "passed = isinstance(r1, str) and len(r1) == 64 and r1 == r2\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "r1 = merkle_root(['a', 'b']); r2 = merkle_root(['b', 'a'])\n"
                    "actual = r1 != r2; expected = True\n"
                    "passed = isinstance(r1, str) and isinstance(r2, str) and r1 != r2\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "r1 = merkle_root(['a', 'b', 'c']); r2 = merkle_root(['a', 'b', 'c', 'd'])\n"
                    "actual = r1 != r2; expected = True\n"
                    "passed = len(r1) == 64 and len(r2) == 64 and r1 != r2\n"
                ),
            },
        ],
    },
    "bc_c2": {
        "language": "python",
        "symbol": "get_amount_out",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "amount_in=100, reserve_in=1000, reserve_out=2000",
                "display_expected": "181",
                "code": (
                    "actual = get_amount_out(100, 1000, 2000)\n"
                    "expected = 181\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = get_amount_out(0, 1000, 2000)\n"
                    "expected = 0\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = get_amount_out(500, 5000, 10000)\n"
                    "expected = 906\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = get_amount_out(100000, 10000, 10000)\n"
                    "expected = 9088\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "bc_c3": {
        "language": "solidity",
        "symbol": "SafeVault",
        "tests": [],
    },
    # ---------------- Embedded / IoT ----------------
    "emb_c1": {
        "language": "python",
        "symbol": "RingBuffer",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "cap=3 -> push(1), push(2), pop(), push(3), push(4)",
                "display_expected": "pop() == 1, remaining [2, 3, 4]",
                "code": (
                    "rb = RingBuffer(3)\n"
                    "rb.push(1); rb.push(2); p1 = rb.pop(); rb.push(3); rb.push(4)\n"
                    "actual = [p1, rb.pop(), rb.pop(), rb.pop()]\n"
                    "expected = [1, 2, 3, 4]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "rb = RingBuffer(2)\n"
                    "rb.push(10); rb.push(20)\n"
                    "overflow_ok = True\n"
                    "try: res = rb.push(30); overflow_ok = (res is False or res is None)\n"
                    "except Exception: overflow_ok = True\n"
                    "actual = rb.pop(); expected = 10\n"
                    "passed = overflow_ok and actual == 10\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "rb = RingBuffer(2)\n"
                    "v = None\n"
                    "try: v = rb.pop(); passed = v is None\n"
                    "except Exception: passed = True\n"
                    "actual = v; expected = None\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "rb = RingBuffer(2)\n"
                    "for i in range(1, 5): rb.push(i); rb.pop()\n"
                    "rb.push(99); actual = rb.pop(); expected = 99; passed = actual == 99\n"
                ),
            },
        ],
    },
    "emb_c2": {
        "language": "python",
        "symbol": "set_mode_bits",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "reg=0x1234, mode=0xA",
                "display_expected": "0x12A4 (4772)",
                "code": (
                    "actual = hex(set_mode_bits(0x1234, 0xA))\n"
                    "expected = hex(0x12A4)\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = set_mode_bits(0xFFFF, 0x0)\n"
                    "expected = 0xFF0F\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = set_mode_bits(0x0000, 0xFF)\n"
                    "expected = 0x00F0\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = set_mode_bits(0xABCD, 0x5)\n"
                    "expected = 0xAB5D\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
    "emb_c3": {
        "language": "python",
        "symbol": "fixed_point_ema",
        "tests": [
            {
                "name": "Sample Test",
                "hidden": False,
                "display_input": "samples=[100, 140, 110, 105], alpha=64",
                "display_expected": "[100, 110, 110, 108]",
                "code": (
                    "actual = fixed_point_ema([100, 140, 110, 105], 64)\n"
                    "expected = [100, 110, 110, 108]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 2",
                "hidden": True,
                "code": (
                    "actual = fixed_point_ema([256, 256, 256], 128)\n"
                    "expected = [256, 256, 256]\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 3",
                "hidden": True,
                "code": (
                    "actual = fixed_point_ema([], 64)\n"
                    "expected = []\n"
                    "passed = actual == expected\n"
                ),
            },
            {
                "name": "Hidden Test 4",
                "hidden": True,
                "code": (
                    "actual = fixed_point_ema([42], 64)\n"
                    "expected = [42]\n"
                    "passed = actual == expected\n"
                ),
            },
        ],
    },
}


_LEETCODE_SPECS: dict[str, dict] = {
    "lc_1": {
        "language": "python",
        "symbol": "twoSum",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[2,7,11,15], target=9", "display_expected": "[0, 1]",
             "code": "actual = twoSum([2, 7, 11, 15], 9)\nexpected = [0, 1]\npassed = isinstance(actual, (list, tuple)) and sorted(actual) == [0, 1]\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = twoSum([3, 2, 4], 6)\nexpected = [1, 2]\npassed = isinstance(actual, (list, tuple)) and sorted(actual) == [1, 2]\n"},
            {"name": "Hidden Test 3", "hidden": True, "code": "actual = twoSum([3, 3], 6)\nexpected = [0, 1]\npassed = isinstance(actual, (list, tuple)) and sorted(actual) == [0, 1]\n"},
        ],
    },
    "lc_1480": {
        "language": "python",
        "symbol": "runningSum",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[1,2,3,4]", "display_expected": "[1, 3, 6, 10]",
             "code": "actual = runningSum([1, 2, 3, 4])\nexpected = [1, 3, 6, 10]\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = runningSum([1, 1, 1, 1])\nexpected = [1, 2, 3, 4]\npassed = actual == expected\n"},
            {"name": "Hidden Test 3", "hidden": True, "code": "actual = runningSum([3, 1, 2, 10, 1])\nexpected = [3, 4, 6, 16, 17]\npassed = actual == expected\n"},
        ],
    },
    "lc_1920": {
        "language": "python",
        "symbol": "buildArray",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[0,2,1,5,3,4]", "display_expected": "[0, 1, 2, 4, 5, 3]",
             "code": "actual = buildArray([0, 2, 1, 5, 3, 4])\nexpected = [0, 1, 2, 4, 5, 3]\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = buildArray([5, 0, 1, 2, 3, 4])\nexpected = [4, 5, 0, 1, 2, 3]\npassed = actual == expected\n"},
        ],
    },
    "lc_344": {
        "language": "python",
        "symbol": "reverseString",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s=['h','e','l','l','o']", "display_expected": "['o','l','l','e','h']",
             "code": "s = ['h','e','l','l','o']\nreverseString(s)\nactual = s\nexpected = ['o','l','l','e','h']\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "s = ['H','a','n','n','a','h']\nreverseString(s)\nactual = s\nexpected = ['h','a','n','n','a','H']\npassed = actual == expected\n"},
        ],
    },
    "lc_125": {
        "language": "python",
        "symbol": "isPalindrome",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s='A man, a plan, a canal: Panama'", "display_expected": "True",
             "code": "actual = isPalindrome('A man, a plan, a canal: Panama')\nexpected = True\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = isPalindrome('race a car')\nexpected = False\npassed = actual == expected\n"},
            {"name": "Hidden Test 3", "hidden": True, "code": "actual = isPalindrome(' ')\nexpected = True\npassed = actual == expected\n"},
        ],
    },
    "lc_242": {
        "language": "python",
        "symbol": "isAnagram",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s='anagram', t='nagaram'", "display_expected": "True",
             "code": "actual = isAnagram('anagram', 'nagaram')\nexpected = True\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = isAnagram('rat', 'car')\nexpected = False\npassed = actual == expected\n"},
        ],
    },
    "lc_3": {
        "language": "python",
        "symbol": "lengthOfLongestSubstring",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s='abcabcbb'", "display_expected": "3",
             "code": "actual = lengthOfLongestSubstring('abcabcbb')\nexpected = 3\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = lengthOfLongestSubstring('bbbbb')\nexpected = 1\npassed = actual == expected\n"},
            {"name": "Hidden Test 3", "hidden": True, "code": "actual = lengthOfLongestSubstring('pwwkew')\nexpected = 3\npassed = actual == expected\n"},
        ],
    },
    "lc_643": {
        "language": "python",
        "symbol": "findMaxAverage",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[1,12,-5,-6,50,3], k=4", "display_expected": "12.75",
             "code": "actual = findMaxAverage([1, 12, -5, -6, 50, 3], 4)\nexpected = 12.75\npassed = abs(actual - expected) < 1e-5\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = findMaxAverage([5], 1)\nexpected = 5.0\npassed = abs(actual - expected) < 1e-5\n"},
        ],
    },
    "lc_1456": {
        "language": "python",
        "symbol": "maxVowels",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s='abciiidef', k=3", "display_expected": "3",
             "code": "actual = maxVowels('abciiidef', 3)\nexpected = 3\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = maxVowels('leetcode', 3)\nexpected = 2\npassed = actual == expected\n"},
        ],
    },
    "lc_20": {
        "language": "python",
        "symbol": "isValid",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "s='()[]{}'", "display_expected": "True",
             "code": "actual = isValid('()[]{}')\nexpected = True\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = isValid('(]')\nexpected = False\npassed = actual == expected\n"},
            {"name": "Hidden Test 3", "hidden": True, "code": "actual = isValid('([{}])')\nexpected = True\npassed = actual == expected\n"},
        ],
    },
    "lc_682": {
        "language": "python",
        "symbol": "calPoints",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "ops=['5','2','C','D','+']", "display_expected": "30",
             "code": "actual = calPoints(['5','2','C','D','+'])\nexpected = 30\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = calPoints(['5','-2','4','C','D','9','+','+'])\nexpected = 27\npassed = actual == expected\n"},
        ],
    },
    "lc_1475": {
        "language": "python",
        "symbol": "finalPrices",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "prices=[8,4,6,2,3]", "display_expected": "[4, 2, 4, 2, 3]",
             "code": "actual = finalPrices([8, 4, 6, 2, 3])\nexpected = [4, 2, 4, 2, 3]\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = finalPrices([1, 2, 3, 4, 5])\nexpected = [1, 2, 3, 4, 5]\npassed = actual == expected\n"},
        ],
    },
    "lc_217": {
        "language": "python",
        "symbol": "containsDuplicate",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[1,2,3,1]", "display_expected": "True",
             "code": "actual = containsDuplicate([1, 2, 3, 1])\nexpected = True\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = containsDuplicate([1, 2, 3, 4])\nexpected = False\npassed = actual == expected\n"},
        ],
    },
    "lc_53": {
        "language": "python",
        "symbol": "maxSubArray",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[-2,1,-3,4,-1,2,1,-5,4]", "display_expected": "6",
             "code": "actual = maxSubArray([-2,1,-3,4,-1,2,1,-5,4])\nexpected = 6\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = maxSubArray([-1])\nexpected = -1\npassed = actual == expected\n"},
        ],
    },
    "lc_121": {
        "language": "python",
        "symbol": "maxProfit",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "prices=[7,1,5,3,6,4]", "display_expected": "5",
             "code": "actual = maxProfit([7, 1, 5, 3, 6, 4])\nexpected = 5\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = maxProfit([7, 6, 4, 3, 1])\nexpected = 0\npassed = actual == expected\n"},
        ],
    },
    "lc_704": {
        "language": "python",
        "symbol": "search",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "nums=[-1,0,3,5,9,12], target=9", "display_expected": "4",
             "code": "actual = search([-1, 0, 3, 5, 9, 12], 9)\nexpected = 4\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = search([-1, 0, 3, 5, 9, 12], 2)\nexpected = -1\npassed = actual == expected\n"},
        ],
    },
    "lc_70": {
        "language": "python",
        "symbol": "climbStairs",
        "tests": [
            {"name": "Sample Test", "hidden": False, "display_input": "n=5", "display_expected": "8",
             "code": "actual = climbStairs(5)\nexpected = 8\npassed = actual == expected\n"},
            {"name": "Hidden Test 2", "hidden": True, "code": "actual = climbStairs(2)\nexpected = 2\npassed = actual == expected\n"},
        ],
    },
}


def resolve_challenge_spec(challenge_id: str) -> Optional[dict]:
    if not challenge_id:
        return None
    if challenge_id in CHALLENGE_SPECS:
        return CHALLENGE_SPECS[challenge_id]
    m_lc = re.search(r"(?:^|_)lc_(\d+)$", challenge_id)
    if m_lc:
        lc_num = int(m_lc.group(1))
        lc_key = f"lc_{lc_num}"
        if lc_key in _LEETCODE_SPECS:
            return _LEETCODE_SPECS[lc_key]
        prob = PROBLEMS_BY_NUMBER.get(lc_num)
        if prob and prob.get("lang") == "sql":
            return {"language": "sql", "tests": []}
        return None
    if challenge_id.endswith("_c1"):
        return CHALLENGE_SPECS["__default_c1__"]
    if challenge_id.endswith("_c2"):
        return CHALLENGE_SPECS["__default_c2__"]
    if challenge_id.endswith("_c3"):
        return CHALLENGE_SPECS["__default_c3__"]
    return None
