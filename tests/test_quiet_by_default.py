"""VIOMCIPHER - a command prints its result and nothing else.

`viomcipher hash --algo sha256 "hello"` used to print the digest and then a
page of lecture: the keyspace table, how the hash gets out of a database, how
it is turned back into a password, and the fix. All of that is course
material and has to stay, but printing it after every hash buried the one
line the user asked for. It now lives behind --explain, the same flag that
already turns on the step-by-step diagram, and nothing was deleted: the
tables and the fix steps are all still there, one flag away.

The wizard is held to the same rule: it asks before it explains.
"""

import hashlib
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import viomcipher as sc  # noqa: E402

CLI = os.path.join(HERE, "viomcipher.py")

# Lines that only the advice section prints.
ADVICE_MARKERS = (
    "does not protect you from",
    "How the hash gets out of the database",
    "How it is turned back into the password",
    "Time to try the whole keyspace",
    "The fix, in the order that matters",
)

SALTED_DIGEST = hashlib.sha256(b"hunter2").hexdigest()


def run(*args):
    return subprocess.run([sys.executable, CLI, *args],
                          capture_output=True, text=True)


def wizard(stdin):
    return subprocess.run([sys.executable, CLI, "--no-color"],
                          capture_output=True, text=True, input=stdin)


def advice_in(text):
    return [m for m in ADVICE_MARKERS if m in text]


class TestHashIsQuiet(unittest.TestCase):
    def test_default_prints_the_digest_and_stops(self):
        r = run("hash", "--algo", "sha256", "--no-color", "hello")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(hashlib.sha256(b"hello").hexdigest(), r.stdout)
        self.assertEqual(advice_in(r.stdout), [], r.stdout)

    def test_the_run_is_short(self):
        r = run("hash", "--algo", "sha256", "--no-color", "hello")
        # header, algorithm, digest and the blank lines around them
        self.assertLessEqual(len(r.stdout.strip().splitlines()), 4, r.stdout)

    def test_explain_brings_the_whole_advice_back(self):
        r = run("hash", "--algo", "sha256", "--explain", "--no-color", "hello")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(advice_in(r.stdout), list(ADVICE_MARKERS), r.stdout)
        self.assertIn(hashlib.sha256(b"hello").hexdigest(), r.stdout)
        self.assertIn("rockyou.txt", r.stdout)
        self.assertIn("Argon2id", r.stdout)

    def test_explain_code_also_brings_the_advice(self):
        r = run("hash", "--algo", "sha256", "--explain-code", "--no-color",
                "hello")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== The code behind each step ==", r.stdout)
        self.assertEqual(advice_in(r.stdout), list(ADVICE_MARKERS), r.stdout)

    def test_audit_alone_does_not_lecture(self):
        r = run("hash", "--algo", "sha256", "--audit", "--no-color", "123456")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== Audit of a hash ==", r.stdout)
        self.assertIn("CRACKED", r.stdout)
        self.assertEqual(advice_in(r.stdout), [], r.stdout)

    def test_audit_with_explain_lectures(self):
        r = run("hash", "--algo", "sha256", "--audit", "--explain",
                "--no-color", "123456")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("CRACKED", r.stdout)
        self.assertEqual(advice_in(r.stdout), list(ADVICE_MARKERS), r.stdout)

    def test_the_advice_still_covers_every_hash(self):
        for algo in sc.HASH_NAMES:
            buf = io.StringIO()
            with redirect_stdout(buf):
                sc.print_hash_advisory(algo)
            out = buf.getvalue()
            self.assertEqual(advice_in(out), list(ADVICE_MARKERS),
                             "%s lost part of its advice:\n%s" % (algo, out))
            for name, _ in sc.FIX_STEPS:
                self.assertIn(name, out, "%s: fix step %r missing"
                              % (algo, name))
            for label, _ in sc._crack_table(sc.HASH_INFO[algo]["gpu"]):
                self.assertIn(label.split(" (")[0], out,
                              "%s: keyspace row %r missing" % (algo, label))

    def test_json_is_unchanged(self):
        r = run("hash", "--algo", "sha256", "--json", "--no-color", "hello")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["result"], hashlib.sha256(b"hello").hexdigest())
        self.assertNotIn("_steps", data)


class TestAuditCommandIsQuiet(unittest.TestCase):
    def test_audit_prints_the_lookup_only(self):
        r = run("audit", SALTED_DIGEST, "--no-color")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("== Audit of a hash ==", r.stdout)
        self.assertEqual(advice_in(r.stdout), [], r.stdout)

    def test_audit_explain_prints_the_advice(self):
        r = run("audit", SALTED_DIGEST, "--explain", "--no-color")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(advice_in(r.stdout), list(ADVICE_MARKERS), r.stdout)


class TestOtherCommandsAreQuiet(unittest.TestCase):
    def test_encrypt_does_not_print_the_diagram_unasked(self):
        r = run("encrypt", "--algo", "aes",
                "--key", "000102030405060708090a0b0c0d0e0f",
                "--mode", "cbc", "--no-color", "meet me at midnight")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("== How it worked, step by step ==", r.stdout)
        self.assertIn("== Result ==", r.stdout)

    def test_decrypt_does_not_print_the_diagram_unasked(self):
        enc = run("encrypt", "--algo", "des", "--key", "133457799bbcdff1",
                  "--mode", "ecb", "--json", "--no-color", "01234567")
        blob = json.loads(enc.stdout)["result"]
        r = run("decrypt", "--algo", "des", "--key", "133457799bbcdff1",
                "--mode", "ecb", "--no-color", blob)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("== How it worked, step by step ==", r.stdout)
        self.assertIn("01234567", r.stdout)


class TestWizardIsQuiet(unittest.TestCase):
    # hash, sha256, no salt, no pepper, input, no diagram, no audit,
    # no advice, no HTML report
    STDIN_QUIET = "3\n1\n\n\nhello\n2\n2\n1\n1\n"
    # same, but answering yes to the advice question
    STDIN_ADVICE = "3\n1\n\n\nhello\n2\n2\n2\n1\n"

    def test_the_wizard_asks_before_it_explains(self):
        r = wizard(self.STDIN_QUIET)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Explain how a hash leaks and how to fix it?", r.stdout)
        self.assertEqual(advice_in(r.stdout), [], r.stdout)
        self.assertIn(hashlib.sha256(b"hello").hexdigest(), r.stdout)

    def test_the_wizard_prints_the_advice_when_asked(self):
        r = wizard(self.STDIN_ADVICE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(advice_in(r.stdout), list(ADVICE_MARKERS), r.stdout)

    def test_the_advice_question_defaults_to_no(self):
        r = wizard(self.STDIN_QUIET)
        found = [ln for ln in r.stdout.splitlines()
                 if "Explain how a hash leaks" in ln]
        self.assertTrue(found, r.stdout)
        after = r.stdout.split("Explain how a hash leaks", 1)[1]
        self.assertIn("choose 1-2 [1]:", after.split("Write an HTML")[0])


class TestHelpSaysSo(unittest.TestCase):
    def test_help_text_documents_the_rule(self):
        r = run("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("EVERY COMMAND PRINTS ITS RESULT AND NOTHING ELSE",
                      r.stdout)
        self.assertIn("Also print how this hash leaks", r.stdout)
        self.assertIn("Also print how that hash leaks", r.stdout)

    def _parser_help(self, command):
        """The subcommand's own -h, which main() does not intercept."""
        code = ("import sys; sys.path.insert(0, %r); import viomcipher as sc; "
                "sc.build_parser().parse_args([%r, '--help'])"
                % (HERE, command))
        return subprocess.run([sys.executable, "-c", code],
                              capture_output=True, text=True)

    def test_hash_help_mentions_explain(self):
        r = self._parser_help("hash")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("also explain how this hash leaks", r.stdout)

    def test_audit_help_mentions_explain(self):
        r = self._parser_help("audit")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("also explain how this hash leaks", r.stdout)


if __name__ == "__main__":
    unittest.main()
