"""Run unittest with explicit start, completion and failure records."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts/v02"))


class Results(unittest.TextTestResult):
    def emit(self, test, action):
        print(json.dumps({"Time": datetime.now(timezone.utc).isoformat(), "Action": action,
                          "Test": test.id().split(".")[-1]}), flush=True)

    def startTest(self, test):
        self.emit(test, "run")
        super().startTest(test)

    def addSuccess(self, test):
        self.emit(test, "pass")
        super().addSuccess(test)

    def addFailure(self, test, err):
        self.emit(test, "fail")
        super().addFailure(test, err)

    def addError(self, test, err):
        self.emit(test, "fail")
        super().addError(test, err)

    def addSkip(self, test, reason):
        self.emit(test, "skip")
        super().addSkip(test, reason)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover(str(HERE))
    result = unittest.TextTestRunner(resultclass=Results, verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful() or bool(result.skipped))

