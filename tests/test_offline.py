"""Offline checks: every script parses, keys are never hard-coded, no script starts without a key, and the
names and arguments the scripts use exist in the installed SDK. No API key and no network are used."""
import ast
import importlib.util
import inspect
import re
import subprocess
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = sorted(p for p in ROOT.rglob("*.py") if ".git" not in p.parts and "tests" not in p.parts)


class OfflineChecks(unittest.TestCase):
    def test_scripts_parse(self):
        self.assertGreaterEqual(len(SCRIPTS), 16)
        for path in SCRIPTS:
            with self.subTest(script=str(path.relative_to(ROOT))):
                ast.parse(path.read_text(encoding="utf-8"))

    def test_no_secrets_in_repo(self):
        pattern = re.compile(r"(wbx_token=[0-9a-f]{16,}|X-API-Key:\s*[A-Za-z0-9]{16,}|Bearer\s+[A-Za-z0-9]{20,})")
        for path in ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts and path.suffix in {".py", ".md", ".yml", ".json", ".example"}:
                with self.subTest(file=str(path.relative_to(ROOT))):
                    self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")))

    def test_examples_need_a_key(self):
        """Without WBXSANDBOX_API_KEY the scripts stop with a clear message before contacting anything."""
        stub = ROOT / "tests" / "_stub"
        env = {"PATH": "", "PYTHONPATH": str(stub)}
        offline = {"_env.py", "10_webhook_verify.py"}
        for path in [p for p in SCRIPTS if p.name not in offline]:
            with self.subTest(script=path.name):
                r = subprocess.run([sys.executable, str(path)], env=env, capture_output=True, text=True, cwd=path.parent)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("WBXSANDBOX_API_KEY", r.stderr)


@unittest.skipUnless(importlib.util.find_spec("wbxsandbox"), "the SDK is not installed (pip install wbxsandbox)")
class RealSdk(unittest.TestCase):
    """The scripts against the installed SDK: a renamed function, method or argument fails here, not at the reader."""

    def test_names_and_arguments_exist(self):
        import wbxsandbox as sdk
        for path in SCRIPTS:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            names = {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module == "wbxsandbox" for a in n.names}
            for name in names:
                with self.subTest(script=path.name, name=name):
                    self.assertTrue(hasattr(sdk, name), f"wbxsandbox has no {name}")
            for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
                f = call.func
                if isinstance(f, ast.Name) and f.id in names:                  # run_job(...)
                    target = getattr(sdk, f.id)
                elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in names:   # Sandbox.create(...)
                    target = getattr(getattr(sdk, f.value.id), f.attr, None)
                elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in {"sb", "job", "batch"}:
                    cls = {"sb": sdk.Sandbox, "job": sdk.Job, "batch": sdk.Batch}[f.value.id]
                    target = getattr(cls, f.attr, None)
                else:
                    continue
                with self.subTest(script=path.name, line=call.lineno):
                    self.assertIsNotNone(target, f"line {call.lineno}: {ast.unparse(f)} is not in the SDK")
                    params = inspect.signature(target).parameters
                    if any(p.kind is p.VAR_KEYWORD for p in params.values()):
                        continue
                    for kw in (k.arg for k in call.keywords if k.arg):
                        self.assertIn(kw, params, f"line {call.lineno}: {ast.unparse(f)} has no argument {kw}")

    def test_webhook_example_runs(self):
        r = subprocess.run([sys.executable, str(ROOT / "sdk" / "10_webhook_verify.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("genuine payload accepted: True", r.stdout)
        self.assertIn("tampered payload accepted: False", r.stdout)


class AnalystLoop(unittest.TestCase):
    """The ai-data-analyst agent loop with a scripted model and a fake sandbox."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / "use-cases" / "ai-data-analyst"))
        import analyst
        self.analyst = analyst

    def tearDown(self):
        sys.path.pop(0)

    def fake_sandbox(self, results):
        ran = []

        class Files:
            def list(self, path):
                return [{"name": "chart.png", "is_dir": False, "size": 10}] if ran else []

        class FakeSandbox:
            files = Files()

            def run_code(self, code, timeout=None):
                ran.append(code)
                return results.pop(0)
        return FakeSandbox(), ran

    def call(self, i, args):
        return {"id": f"c{i}", "type": "function", "function": {"name": "run_python", "arguments": args}}

    def test_runs_code_and_returns_answer(self):
        R = types.SimpleNamespace
        sb, ran = self.fake_sandbox([R(exit_code=0, stdout="x" * 20000, stderr="", timed_out=False)])
        replies = [{"role": "assistant", "tool_calls": [self.call(1, '{"code": "print(1)"}')]},
                   {"role": "assistant", "content": "Sales grew 12 %."}]
        seen = []

        def chat(messages):
            seen.append(list(messages))
            return replies.pop(0)

        answer, stats = self.analyst.analyse("q?", sb, chat, [("a.csv", 123)], log=lambda *_: None)
        self.assertEqual(answer, "Sales grew 12 %.")
        self.assertEqual(ran, ["print(1)"])
        self.assertIn("/home/user/data/a.csv (123 bytes)", seen[0][1]["content"])
        tool_msg = seen[1][-1]
        self.assertEqual(tool_msg["tool_call_id"], "c1")
        self.assertIn("characters cut", tool_msg["content"])      # long output is clipped
        self.assertIn("chart.png", tool_msg["content"])           # new files are reported
        self.assertLess(stats["chars_to_model"], 7000)

    def test_bad_arguments_and_step_limit(self):
        sb, ran = self.fake_sandbox([])
        answer, stats = self.analyst.analyse(
            "q?", sb, lambda m: {"role": "assistant", "tool_calls": [self.call(1, "not json")]}, [],
            log=lambda *_: None)
        self.assertEqual(ran, [])
        self.assertIn("Stopped after", answer)
        self.assertEqual(stats["steps"], self.analyst.MAX_STEPS)


if __name__ == "__main__":
    unittest.main()
