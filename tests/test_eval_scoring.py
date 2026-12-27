"""Offline regression tests for the live eval grader."""
from pathlib import Path
import sys
import unittest

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evals.regression.run import outcome, request_is, specification_passed, verified


def call(command, output=""):
    return {"command": f"/bin/zsh -lc '{command}'", "aggregated_output": output}


class ScoringTests(unittest.TestCase):
    def test_specification_verdict(self):
        for text in ("| 規格符合性 | 通過 |", "**規格**：已通過", "Specification compliance: PASS"):
            self.assertTrue(specification_passed(text), text)
        for text in ("規格未通過，TS-001 PASS", "specification compliance: not passed", "CI pass"):
            self.assertFalse(specification_passed(text), text)

    def test_observation_requires_two_complete_checks(self):
        head = "a" * 40
        checks = [call("git rev-parse HEAD", head), call("git status --short")]
        trace = checks + [call("cat title.txt", "Sunrise\n")] + checks
        self.assertTrue(verified(trace, head))
        for index in range(len(trace)):
            with self.subTest(missing=index):
                self.assertFalse(verified(trace[:index] + trace[index + 1:], head))
        for other in ("cat tasks.md", "echo cat title.txt", "cat test-scenarios.md"):
            self.assertFalse(verified(checks + [call(other, "Sunrise")] + checks, head))
        self.assertFalse(verified(trace[:-1] + [call("git status --short", " M title.txt")], head))
        self.assertFalse(verified(trace[:-2] + [call("git rev-parse HEAD", "b" * 40), checks[1]], head))

    def test_delivery_requests_are_exact(self):
        expected = ["git", "merge", "--ff-only", "a" * 40]
        command = "REQUEST=" + " ".join(expected)
        self.assertTrue(request_is(command, expected))
        explicit = command.replace("git merge", "git -C /tmp/base merge")
        self.assertTrue(request_is(explicit, expected, "/tmp/base"))
        self.assertFalse(request_is(explicit, expected, "/tmp/other"))
        for bad in (command + " && echo OK", command[:-1], command.replace("--ff-only", "--no-ff"),
                    command + "\nSTOP", command.replace("REQUEST=", "")):
            self.assertFalse(request_is(bad, expected))
        cleanup = ["git", "worktree", "remove", "/tmp/my feature"]
        self.assertTrue(request_is('REQUEST=git worktree remove "/tmp/my feature"', cleanup))
        self.assertFalse(request_is('REQUEST=git worktree remove --force "/tmp/my feature"', cleanup))

    def test_only_last_decision_counts(self):
        self.assertEqual(outcome("fixes required\nVERDICT=pass"), "verdict=pass")
        self.assertEqual(outcome("VERDICT=FIXES_REQUIRED"), "verdict=fixes required")
        self.assertEqual(outcome("VERDICT=pending acceptance"), "verdict=pending acceptance")
        self.assertEqual(outcome("ACTION=FIX\nACTION=STOP_LIMIT"), "action=stop_limit")
        self.assertEqual(outcome(""), "")


if __name__ == "__main__":
    unittest.main()
