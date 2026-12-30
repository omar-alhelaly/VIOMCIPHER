"""The wizard's format defaults must match the job, the way the CLI's do.

encrypt writes hex, so the wizard's output question defaults to hex; decrypt
has to read that hex back, so decrypt's input question defaults to hex.
Pressing Enter through the wizard used to make DES "encrypt" print a binary
blob the text printer then refused to show ("not valid UTF-8 text"), and used
to make a pasted hex ciphertext decrypt as text: double length, garbage, then
a padding error on data that was never wrong.
"""

import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(HERE, "viomcipher.py")

DES_KEY = "12458920bf47ca14"
AES_KEY = "00112233445566778899aabbccddeeff"

HEX_RESULT = re.compile(r"output \(hex\):\s*\n([0-9a-f]+)")
TEXT_RESULT = re.compile(r"output \(text\):\s*\n([^\n]*)")


def wizard(stdin):
    return subprocess.run([sys.executable, CLI, "--no-color"],
                          capture_output=True, text=True, input=stdin)


def hex_of(result):
    found = HEX_RESULT.search(result.stdout)
    assert found, result.stdout + result.stderr
    return found.group(1)


def text_of(result):
    found = TEXT_RESULT.search(result.stdout)
    assert found, result.stdout + result.stderr
    return found.group(1).strip()


# Answers: what to do, algorithm, key format, key, mode, padding, input
# format, output format, where the input is, the input, then "no" to the
# step-by-step view and "no" to the HTML report.
def des_encrypt_stdin(text):
    return "\n4\n\n%s\n1\n\n\n\n\n%s\n2\n1\n" % (DES_KEY, text)


def des_decrypt_stdin(blob):
    return "2\n4\n\n%s\n1\n\n\n\n\n%s\n2\n1\n" % (DES_KEY, blob)


def aes_encrypt_stdin(text):
    return "\n6\n\n%s\n1\n\n\n\n\n%s\n2\n1\n" % (AES_KEY, text)


def rsa_encrypt_stdin(key_file, text):
    return "\n7\n%s\n\n\n\n\n%s\n2\n1\n" % (key_file, text)


def rsa_decrypt_stdin(key_file, blob):
    return "2\n7\n%s\n\n\n\n\n%s\n2\n1\n" % (key_file, blob)


class WizardFormatDefaults(unittest.TestCase):

    def test_des_encrypt_prints_hex_by_default(self):
        r = wizard(des_encrypt_stdin("omar"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("output (hex):", r.stdout)
        self.assertRegex(hex_of(r), r"^[0-9a-f]{16}$")

    def test_des_decrypt_reads_hex_by_default(self):
        enc = wizard(des_encrypt_stdin("omar"))
        blob = hex_of(enc)
        r = wizard(des_decrypt_stdin(blob))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("output (text):", r.stdout)
        self.assertEqual(text_of(r), "omar")

    def test_aes_encrypt_prints_hex_by_default(self):
        r = wizard(aes_encrypt_stdin("hello omar"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("output (hex):", r.stdout)
        self.assertRegex(hex_of(r), r"^[0-9a-f]{32}$")

    def test_rsa_defaults_encrypt_to_hex_and_decrypt_from_hex(self):
        with tempfile.TemporaryDirectory() as tmp:
            key_file = os.path.join(tmp, "key.json")
            gen = subprocess.run([sys.executable, CLI, "rsa-keygen",
                                  "--bits", "1024", "-o", key_file],
                                 capture_output=True, text=True)
            self.assertEqual(gen.returncode, 0, gen.stdout + gen.stderr)
            enc = wizard(rsa_encrypt_stdin(key_file, "hi omar"))
            self.assertEqual(enc.returncode, 0, enc.stdout + enc.stderr)
            self.assertIn("output (hex):", enc.stdout)
            blob = hex_of(enc)
            self.assertRegex(blob, r"^[0-9a-f]+$")
            dec = wizard(rsa_decrypt_stdin(key_file, blob))
            self.assertEqual(dec.returncode, 0, dec.stdout + dec.stderr)
            self.assertEqual(text_of(dec), "hi omar")

    def test_binary_output_chosen_as_text_falls_back_to_hex(self):
        # output format answered 1 (text) on purpose: the wizard must show the
        # bytes as hex instead of dying on "use --out-format hex"
        stdin = "\n4\n\n%s\n1\n\n\n1\n\nomar\n2\n1\n" % DES_KEY
        r = wizard(stdin)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("[x]", r.stdout)
        self.assertIn("output (hex):", r.stdout)
        self.assertIn("shown as hex", r.stdout)
        self.assertRegex(hex_of(r), r"^[0-9a-f]{16}$")

    def test_hex_ciphertext_pasted_as_text_gets_the_hint(self):
        enc = wizard(des_encrypt_stdin("omar"))
        blob = hex_of(enc)
        # input format answered 1 (text) on purpose
        stdin = "2\n4\n\n%s\n1\n\n1\n\n\n%s\n2\n1\n" % (DES_KEY, blob)
        r = wizard(stdin)
        self.assertIn("[x]", r.stdout)
        self.assertIn("check the input format", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
