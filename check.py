"""Compare reports with saved examples without overwriting the answers."""
from pathlib import Path
from tempfile import TemporaryDirectory
from difflib import unified_diff
from main import run


def check():
    folder = Path(__file__).parent / "tests"
    inputs = sorted(folder.glob("input_*.txt"))
    passed = 0
    with TemporaryDirectory() as directory:
        for source in inputs:
            answer = folder / source.name.replace("input_", "output_")
            target = Path(directory) / "actual.txt"
            run(source, target)
            actual = target.read_text(encoding="utf-8")
            expected = answer.read_text(encoding="utf-8")
            if actual == expected:
                print("PASS", source.name)
                passed += 1
            else:
                print("FAIL", source.name)
                print("".join(unified_diff(expected.splitlines(True), actual.splitlines(True))))
    print(f"{passed}/{len(inputs)} passed")
    return passed == len(inputs) and len(inputs) >= 10


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
