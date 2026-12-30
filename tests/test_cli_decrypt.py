"""The decrypt command must read back what encrypt wrote.

encrypt prints hex by default, so decrypt has to read hex by default. It used
to default --in-format to text, which turned the hex ciphertext into its own
ASCII bytes (32 bytes instead of 16), decrypted that to garbage and then failed
the PKCS#7 check with "Invalid PKCS#7 padding" on a perfectly good ciphertext.
"""

import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.join(HERE, "viomcipher.py")

AES_KEY = "00112233445566778899aabbccddeeff"
DES_KEY = "0011223344556677"
TDES_KEY = "00112233445566778899aabbccddeeff"


def run(args, stdin=None):
    return subprocess.run([sys.executable, CLI] + args,
                          capture_output=True, text=True, input=stdin)


def encrypt_json(algo, key, mode, text):
    r = run(["encrypt", "--algo", algo, "--key", key, "--mode", mode,
             "--json", text])
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


def decrypt_json(algo, key, mode, blob, iv=None, stdin=None, extra=()):
    args = ["decrypt", "--algo", algo, "--key", key, "--mode", mode, "--json"]
    if iv:
        args += ["--iv", iv]
    args += list(extra)
    if stdin is None:
        args.append(blob)
    return run(args, stdin=stdin)


class CliDecryptRoundTrip(unittest.TestCase):
    # 11 bytes: needs padding. 16 bytes: exactly one AES block, no padding room.
    TEXTS = ("hello world", "sixteen byte msg")

    def check(self, algo, key, mode, text, route):
        enc = encrypt_json(algo, key, mode, text)
        ct, iv = enc["result"], enc["iv"]
        if route == "positional":
            r = decrypt_json(algo, key, mode, ct, iv=iv)
        else:
            r = decrypt_json(algo, key, mode, None, iv=iv, stdin=ct)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["result"], text)

    def test_aes_ecb_positional(self):
        for text in self.TEXTS:
            self.check("aes", AES_KEY, "ecb", text, "positional")

    def test_aes_ecb_stdin(self):
        for text in self.TEXTS:
            self.check("aes", AES_KEY, "ecb", text, "stdin")

    def test_aes_cbc_positional(self):
        for text in self.TEXTS:
            self.check("aes", AES_KEY, "cbc", text, "positional")

    def test_aes_cbc_stdin(self):
        for text in self.TEXTS:
            self.check("aes", AES_KEY, "cbc", text, "stdin")

    def test_des_and_3des_round_trip(self):
        for algo, key in (("des", DES_KEY), ("3des", TDES_KEY)):
            for mode in ("ecb", "cbc"):
                for text in self.TEXTS:
                    self.check(algo, key, mode, text, "positional")

    def test_explicit_in_format_still_honoured(self):
        enc = encrypt_json("aes", AES_KEY, "ecb", "hello world")
        self.assertEqual(enc["format"], "hex")
        b64 = run(["encrypt", "--algo", "aes", "--key", AES_KEY, "--mode",
                   "cbc", "--out-format", "base64", "--json", "hello world"])
        d = json.loads(b64.stdout)
        r = decrypt_json("aes", AES_KEY, "cbc", d["result"], iv=d["iv"],
                         extra=["--in-format", "base64"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["result"], "hello world")

    def test_wrong_key_is_still_refused(self):
        enc = encrypt_json("aes", AES_KEY, "ecb", "hello world")
        r = decrypt_json("aes", "ff" * 16, "ecb", enc["result"])
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("padding", r.stdout.lower())

    def test_encrypt_still_reads_its_input_as_text(self):
        # only decrypt's default changed; encrypt still takes plaintext as text
        r = run(["encrypt", "--algo", "aes", "--key", AES_KEY, "--mode", "ecb",
                 "--json", "hello world"])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = json.loads(r.stdout)["result"]
        self.assertRegex(out, r"^[0-9a-f]{32}$")


if __name__ == "__main__":
    unittest.main()
