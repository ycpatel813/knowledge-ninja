"""Replay the actual local TDD workflow in a temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

initial = 'def route(priority: str) -> str:\n    return "general"\n'
urgent = '''def route(priority: str) -> str:
    if priority == "urgent":
        return "on-call"
    return "general"
'''
strict = '''def route(priority: str) -> str:
    if priority == "urgent":
        return "on-call"
    if priority == "normal":
        return "general"
    raise ValueError("Unknown priority")
'''
normalized = '''def route(priority: str) -> str:
    if priority.strip().casefold() == "urgent":
        return "on-call"
    if priority.strip().casefold() == "normal":
        return "general"
    raise ValueError("Unknown priority")
'''
final = Path(__file__).with_name("router.py").read_text()
first_tests=Path(__file__).with_name("evidence").joinpath("test_red.py.txt").read_text()
all_tests=Path(__file__).with_name("test_router.py").read_text()
normalization_test='''    def test_priority_is_case_and_space_insensitive(self):
        self.assertEqual(route(" URGENT "), "on-call")
        self.assertEqual(route(" Normal "), "general")

'''
strict_tests=all_tests.replace(normalization_test,"")
stages=[
    ("Urgent: RED", initial, first_tests, 1),
    ("Urgent: GREEN", urgent, first_tests, 0),
    ("Unknown: RED", urgent, strict_tests, 1),
    ("Unknown: GREEN", strict, strict_tests, 0),
    ("Normalize: RED", strict, all_tests, 1),
    ("Normalize: GREEN", normalized, all_tests, 0),
    ("Review/refactor", final, all_tests, 0),
]
with TemporaryDirectory(prefix="kn-tdd-") as temp:
    d=Path(temp)
    for name, code, tests, expected in stages:
        print("\n"+name, flush=True)
        (d/"router.py").write_text(code)
        (d/"test_router.py").write_text(tests)
        result=subprocess.run([sys.executable,"-B","-m","unittest","-v"],cwd=d,text=True,capture_output=True)
        print(result.stdout+result.stderr.replace(str(d),"demo"),end="")
        print("Exit status:",result.returncode)
        if result.returncode != expected:
            raise SystemExit("Unexpected exit status")
