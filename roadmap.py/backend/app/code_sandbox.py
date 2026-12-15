"""
Isolated local subprocess sandbox for Coding Practice auto-checks.

Security note: This local subprocess sandbox is intended for development use
(temp dir, stripped environment, timeout, capped output, disabled filesystem/network,
blocked unsafe imports). For public multi-tenant deployment, execute student code
inside a dedicated container/microVM service (e.g., gVisor, Firecracker, or Judge0).
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Optional

from .code_test_cases import resolve_challenge_spec

EXECUTION_TIMEOUT_SECONDS = 4.0
MAX_CODE_LENGTH = 20_000
MAX_OUTPUT_CHARS = 65_536
RESULT_MARKER = "__CP360_RESULT__:"

_PY_RUNNER_SOURCE = r'''
import ast
import builtins
import collections
import datetime
import functools
import heapq
import hashlib
import inspect
import itertools
import json
import math
import random
import re
import statistics
import string
import sys
import time
import types
import urllib.parse

try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (4, 4))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
except Exception:
    pass

MAX_STDOUT = 65536
RESULT_MARKER = "__CP360_RESULT__:"

class _CappedStream:
    def __init__(self, limit: int):
        self.limit = limit
        self.written = 0
        self.chunks = []

    def write(self, s):
        text = str(s)
        self.written += len(text)
        if self.written > self.limit:
            raise RuntimeError("Output limit exceeded (max 64 KB)")
        if self.written <= 4096:
            self.chunks.append(text)
        return len(text)

    def flush(self):
        pass

    def get_preview(self) -> str:
        return "".join(self.chunks)


SAFE_MODULES = {
    "collections": collections,
    "math": math,
    "heapq": heapq,
    "hashlib": hashlib,
    "itertools": itertools,
    "functools": functools,
    "json": json,
    "re": re,
    "random": random,
    "string": string,
    "statistics": statistics,
    "datetime": datetime,
    "urllib.parse": urllib.parse,
}

_urllib_stub = types.ModuleType("urllib")
_urllib_stub.parse = urllib.parse
SAFE_MODULES["urllib"] = _urllib_stub

BLOCKED_DUNDERS = {
    "__subclasses__",
    "__globals__",
    "__code__",
    "__closure__",
    "__builtins__",
    "__import__",
    "__loader__",
    "__spec__",
}

BLOCKED_CALLS = {"eval", "exec", "compile", "open", "breakpoint", "__import__"}


def _static_security_check(code_text: str):
    tree = ast.parse(code_text, filename="solution.py")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in SAFE_MODULES:
                    raise PermissionError(f"Module '{alias.name}' is not allowed in the sandbox (line {node.lineno})")
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod not in SAFE_MODULES:
                raise PermissionError(f"Module '{mod}' is not allowed in the sandbox (line {node.lineno})")
        elif isinstance(node, ast.Attribute) and node.attr in BLOCKED_DUNDERS:
            raise PermissionError(f"Attribute '{node.attr}' is restricted in the sandbox (line {node.lineno})")
        elif isinstance(node, ast.Name) and node.id in BLOCKED_CALLS:
            raise PermissionError(f"Call '{node.id}' is disabled in the sandbox (line {node.lineno})")


def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level != 0 or name not in SAFE_MODULES:
        raise ImportError(f"Module '{name}' is blocked in the sandbox.")
    if name == "urllib" and fromlist:
        for item in fromlist:
            if item != "parse":
                raise ImportError(f"Module 'urllib.{item}' is blocked in the sandbox.")
    return SAFE_MODULES[name]


def _blocked_open(*args, **kwargs):
    raise PermissionError("File access outside the sandbox is blocked.")


def _make_rate_limiter_factory(ns):
    cls = ns.get("RateLimiter")
    def _factory(k=3, w=10):
        if cls is None:
            raise NameError("class 'RateLimiter' is not defined")
        try:
            return cls(k, w)
        except TypeError:
            return cls()
    return _factory


def _format_error(exc: Exception):
    line = getattr(exc, "lineno", None)
    if line is None:
        tb = exc.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == "solution.py":
                line = tb.tb_lineno
            tb = tb.tb_next
    msg = f"{exc.__class__.__name__}: {str(exc)}"
    return {"line": line, "message": msg[:240]}


def main():
    raw_in = sys.stdin.read()
    payload = json.loads(raw_in)
    student_code = payload["code"]
    tests = payload["tests"]
    symbol = payload.get("symbol")

    real_stdout = sys.stdout
    real_stderr = sys.stderr

    # First check AST syntax & safety before installing audit hooks
    try:
        _static_security_check(student_code)
    except SyntaxError as exc:
        real_stdout.write(RESULT_MARKER + json.dumps({
            "status": "compile_error",
            "error": {"line": exc.lineno, "message": f"SyntaxError: {exc.msg}"},
            "results": [],
        }))
        return
    except Exception as exc:
        real_stdout.write(RESULT_MARKER + json.dumps({
            "status": "runtime_error",
            "error": _format_error(exc),
            "results": [],
        }))
        return

    sandbox_active = False

    def _audit_hook(event, args):
        if not sandbox_active:
            return
        blocked_prefixes = ("subprocess.", "os.", "socket.", "ctypes.", "webbrowser.", "urllib.", "http.")
        if event.startswith(blocked_prefixes) or event in ("open", "exec", "compile"):
            if event == "exec" or event == "compile":
                return
            raise PermissionError(f"Action '{event}' is blocked in the sandbox.")

    try:
        sys.addaudithook(_audit_hook)
    except Exception:
        pass

    safe_builtins = {}
    for k in dir(builtins):
        if k in {"eval", "exec", "compile", "open", "breakpoint", "__import__", "input", "exit", "quit"}:
            continue
        safe_builtins[k] = getattr(builtins, k)
    safe_builtins["__import__"] = _safe_import
    safe_builtins["open"] = _blocked_open

    student_ns = {"__builtins__": safe_builtins}
    compiled = compile(student_code, "solution.py", "exec")

    capped_out = _CappedStream(MAX_STDOUT)
    sys.stdout = capped_out
    sys.stderr = capped_out
    sandbox_active = True
    try:
        exec(compiled, student_ns, student_ns)
    except Exception as exc:
        sandbox_active = False
        sys.stdout = real_stdout
        sys.stderr = real_stderr
        real_stdout.write(RESULT_MARKER + json.dumps({
            "status": "runtime_error",
            "error": _format_error(exc),
            "results": [],
        }))
        return
    finally:
        sandbox_active = False
        sys.stdout = real_stdout
        sys.stderr = real_stderr

    if symbol and symbol not in student_ns:
        real_stdout.write(RESULT_MARKER + json.dumps({
            "status": "runtime_error",
            "error": {"line": None, "message": f"Expected '{symbol}' to be defined in your solution."},
            "results": [],
        }))
        return

    student_ns["_make_rate_limiter"] = _make_rate_limiter_factory(student_ns)

    results = []
    for idx, t in enumerate(tests, start=1):
        t_start = time.perf_counter()
        test_ns = dict(student_ns)
        test_ns["passed"] = False
        test_ns["actual"] = None
        test_ns["expected"] = None
        t_out = _CappedStream(MAX_STDOUT)
        sys.stdout = t_out
        sys.stderr = t_out
        sandbox_active = True
        try:
            exec(compile(t["code"], f"<test_{idx}>", "exec"), test_ns, test_ns)
            elapsed_ms = round((time.perf_counter() - t_start) * 1000, 2)
            passed = bool(test_ns.get("passed", False))
            actual_val = test_ns.get("actual")
            actual_str = repr(actual_val)
            if len(actual_str) > 220:
                actual_str = actual_str[:217] + "..."
            item = {
                "name": t["name"],
                "hidden": bool(t.get("hidden", False)),
                "passed": passed,
                "runtime_ms": elapsed_ms,
                "error": None,
            }
            if not item["hidden"]:
                item["input"] = t.get("display_input", "")
                item["expected"] = t.get("display_expected", "")
                item["actual"] = actual_str
            results.append(item)
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - t_start) * 1000, 2)
            err = _format_error(exc)
            item = {
                "name": t["name"],
                "hidden": bool(t.get("hidden", False)),
                "passed": False,
                "runtime_ms": elapsed_ms,
                "error": err,
            }
            if not item["hidden"]:
                item["input"] = t.get("display_input", "")
                item["expected"] = t.get("display_expected", "")
                item["actual"] = err["message"]
            results.append(item)
        finally:
            sandbox_active = False
            sys.stdout = real_stdout
            sys.stderr = real_stderr

    real_stdout.write(RESULT_MARKER + json.dumps({
        "status": "ok",
        "error": None,
        "results": results,
    }))


if __name__ == "__main__":
    main()
'''


_JS_RUNNER_SOURCE = r'''
const vm = require("vm");

const RESULT_MARKER = "__CP360_RESULT__:";
const MAX_OUTPUT = 65536;

let inputChunks = [];
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => inputChunks.push(c));
process.stdin.on("end", async () => {
  try {
    const payload = JSON.parse(inputChunks.join(""));
    const code = payload.code || "";
    const tests = payload.tests || [];
    const symbol = payload.symbol || null;

    let outLen = 0;
    const safeConsole = {
      log: (...args) => {
        outLen += args.join(" ").length + 1;
        if (outLen > MAX_OUTPUT) {
          throw new Error("Output limit exceeded (max 64 KB)");
        }
      },
      warn: (...args) => safeConsole.log(...args),
      error: (...args) => safeConsole.log(...args),
    };

    const sandbox = {
      console: safeConsole,
      setTimeout,
      clearTimeout,
      Promise,
      JSON,
      Math,
      Array,
      Object,
      Number,
      String,
      Boolean,
      Set,
      Map,
      Error,
      TypeError,
    };

    const ctx = vm.createContext(sandbox);

    try {
      vm.runInContext(code, ctx, { filename: "solution.js", timeout: 2500 });
    } catch (err) {
      const m = /solution\.js:(\d+)/.exec(err && err.stack ? err.stack : "");
      const line = m ? Number(m[1]) : null;
      process.stdout.write(
        RESULT_MARKER +
          JSON.stringify({
            status: err && err.name === "SyntaxError" ? "compile_error" : "runtime_error",
            error: {
              line,
              message: `${err && err.name ? err.name : "Error"}: ${err && err.message ? err.message : String(err)}`.slice(0, 240),
            },
            results: [],
          })
      );
      return;
    }

    if (symbol && typeof sandbox[symbol] === "undefined") {
      process.stdout.write(
        RESULT_MARKER +
          JSON.stringify({
            status: "runtime_error",
            error: { line: null, message: `Expected '${symbol}' to be defined in your solution.` },
            results: [],
          })
      );
      return;
    }

    const results = [];
    for (let i = 0; i < tests.length; i++) {
      const t = tests[i];
      const tStart = Date.now();
      sandbox.passed = false;
      sandbox.actual = undefined;
      sandbox.expected = undefined;
      try {
        const asyncWrapper = `(async () => {\n${t.code}\n})();`;
        await vm.runInContext(asyncWrapper, ctx, { filename: `test_${i + 1}.js`, timeout: 2500 });
        const runtimeMs = Date.now() - tStart;
        const passed = Boolean(sandbox.passed);
        let actualStr = sandbox.actual === undefined ? "undefined" : JSON.stringify(sandbox.actual);
        if (actualStr === undefined) actualStr = String(sandbox.actual);
        if (actualStr.length > 220) actualStr = actualStr.slice(0, 217) + "...";

        const item = {
          name: t.name,
          hidden: Boolean(t.hidden),
          passed,
          runtime_ms: runtimeMs,
          error: null,
        };
        if (!item.hidden) {
          item.input = t.display_input || "";
          item.expected = t.display_expected || "";
          item.actual = actualStr;
        }
        results.push(item);
      } catch (err) {
        const runtimeMs = Date.now() - tStart;
        const m = /solution\.js:(\d+)/.exec(err && err.stack ? err.stack : "");
        const errObj = {
          line: m ? Number(m[1]) : null,
          message: `${err && err.name ? err.name : "Error"}: ${err && err.message ? err.message : String(err)}`.slice(0, 240),
        };
        const item = {
          name: t.name,
          hidden: Boolean(t.hidden),
          passed: false,
          runtime_ms: runtimeMs,
          error: errObj,
        };
        if (!item.hidden) {
          item.input = t.display_input || "";
          item.expected = t.display_expected || "";
          item.actual = errObj.message;
        }
        results.push(item);
      }
    }

    process.stdout.write(RESULT_MARKER + JSON.stringify({ status: "ok", error: null, results }));
  } catch (outerErr) {
    process.stdout.write(
      RESULT_MARKER +
        JSON.stringify({
          status: "runtime_error",
          error: { line: null, message: `Execution error: ${outerErr && outerErr.message ? outerErr.message : String(outerErr)}`.slice(0, 240) },
          results: [],
        })
    );
  }
});
'''


def _sanitize_text(text: str, tmpdir: str) -> str:
    if not text:
        return ""
    cleaned = text.replace(tmpdir, "<sandbox>")
    cleaned = re.sub(r'[A-Za-z]:\\[^\s"\':]+', "<sandbox>", cleaned)
    cleaned = re.sub(r'/(?:usr|home|tmp|var|app|Users)[^\s"\':]+', "<sandbox>", cleaned)
    return cleaned[:240]


def _minimal_env(tmpdir: str) -> dict[str, str]:
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": tmpdir,
        "TMP": tmpdir,
        "TEMP": tmpdir,
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    if os.name == "nt" and "SYSTEMROOT" in os.environ:
        env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]
    return env


def run_code_check(challenge_id: str, code: str) -> dict:
    spec = resolve_challenge_spec(challenge_id)
    if spec is None:
        return {
            "status": "unsupported",
            "message": "Auto-check is not available for this challenge",
            "passed_count": 0,
            "total_count": 0,
            "results": [],
            "error": None,
        }

    language = spec.get("language")
    if language not in ("python", "javascript"):
        return {
            "status": "unsupported",
            "message": "Auto-check for this language is coming soon",
            "passed_count": 0,
            "total_count": 0,
            "results": [],
            "error": None,
        }

    if len(code or "") > MAX_CODE_LENGTH:
        return {
            "status": "runtime_error",
            "message": f"Code exceeds maximum allowed length ({MAX_CODE_LENGTH} characters).",
            "passed_count": 0,
            "total_count": len(spec["tests"]),
            "results": [],
            "error": {"line": None, "message": "Code size limit exceeded."},
        }

    if language == "javascript" and not shutil.which("node"):
        return {
            "status": "unsupported",
            "message": "Auto-check for JavaScript requires Node.js on the server.",
            "passed_count": 0,
            "total_count": 0,
            "results": [],
            "error": None,
        }

    payload_json = json.dumps({
        "code": code,
        "symbol": spec.get("symbol"),
        "tests": spec["tests"],
    })

    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="cp360_chk_") as tmpdir:
        runner_name = "_py_runner.py" if language == "python" else "_js_runner.cjs"
        runner_path = str(Path(tmpdir) / runner_name)
        with open(runner_path, "w", encoding="utf-8") as fh:
            fh.write(_PY_RUNNER_SOURCE if language == "python" else _JS_RUNNER_SOURCE)

        cmd = (
            [sys.executable, "-I", "-B", runner_path]
            if language == "python"
            else ["node", "--max-old-space-size=128", runner_path]
        )

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        try:
            proc = subprocess.run(
                cmd,
                input=payload_json,
                cwd=tmpdir,
                env=_minimal_env(tmpdir),
                capture_output=True,
                text=True,
                timeout=EXECUTION_TIMEOUT_SECONDS,
                creationflags=creationflags,
            )
        except subprocess.TimeoutExpired:
            elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
            return {
                "status": "timeout",
                "message": "Time limit exceeded (4s). Check for infinite loops.",
                "passed_count": 0,
                "total_count": len(spec["tests"]),
                "runtime_ms": elapsed_ms,
                "results": [],
                "error": {"line": None, "message": "Time limit exceeded (4s)"},
            }

        raw_stdout = (proc.stdout or "")[:MAX_OUTPUT_CHARS]
        idx = raw_stdout.rfind(RESULT_MARKER)
        if idx == -1:
            err_msg = _sanitize_text(proc.stderr or raw_stdout, tmpdir) or "Execution failed without output."
            return {
                "status": "runtime_error",
                "message": err_msg,
                "passed_count": 0,
                "total_count": len(spec["tests"]),
                "results": [],
                "error": {"line": None, "message": err_msg},
            }

        try:
            parsed = json.loads(raw_stdout[idx + len(RESULT_MARKER) :])
        except Exception:
            return {
                "status": "runtime_error",
                "message": "Invalid runner output.",
                "passed_count": 0,
                "total_count": len(spec["tests"]),
                "results": [],
                "error": {"line": None, "message": "Unable to parse test output."},
            }

        results = parsed.get("results") or []
        for item in results:
            if item.get("error") and item["error"].get("message"):
                item["error"]["message"] = _sanitize_text(item["error"]["message"], tmpdir)
            if "actual" in item and isinstance(item["actual"], str):
                item["actual"] = _sanitize_text(item["actual"], tmpdir)
            if item.get("hidden"):
                item.pop("input", None)
                item.pop("expected", None)
                item.pop("actual", None)

        err_obj: Optional[dict] = parsed.get("error")
        if err_obj and err_obj.get("message"):
            err_obj["message"] = _sanitize_text(err_obj["message"], tmpdir)

        passed_count = sum(1 for r in results if r.get("passed"))
        total_count = len(spec["tests"])
        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)

        return {
            "status": parsed.get("status", "ok"),
            "language": language,
            "passed_count": passed_count,
            "total_count": total_count,
            "runtime_ms": elapsed_ms,
            "results": results,
            "error": err_obj,
        }
