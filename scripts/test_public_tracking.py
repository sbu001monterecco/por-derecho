"""Regression tests with synthetic identifiers. Never log source values."""
import json
import unittest
import public_tracking as policy


class TrackingTests(unittest.TestCase):
    def test_public_data(self):
        policy.audit()

    def test_publication_preserves_proceeding_and_removes_reference(self):
        for value in ("00000 00 1 2020 0000000", "00000-00-1-2020-0000000",
                      "0000000120200000000", "LI0000000000", "IUP LR0000000000"):
            with self.subTest(length=len(value)):
                before = "DP 1901/2026 " + value
                with self.assertRaises(AssertionError):
                    policy.check({"aliases": [before]}, "synthetic")
                after = policy.public_value("Secondary_Reference", before)
                self.assertIn("DP 1901/2026", after)
                self.assertNotIn(value, after)
                self.assertEqual(after, policy.public_value("Secondary_Reference", after))
                policy.check(after, "synthetic")

    def test_download(self):
        self.assertEqual(len(policy.verify_register()), 131)
        with self.assertRaises(AssertionError):
            policy.verify_register("0" * 64)
        for sep in ("&nbsp;", "&#160;", "&#xa0;", "\u00a0", "\u202f", "\u200b", "\u00ad", "\u2011", "\u2013", "\u2060", "\ufeff", "&shy;", "&ndash;", "\u202a", "\u2061", "\u2066", "\u034f", "\ufe0f"):
            with self.assertRaises(AssertionError):
                policy.check(sep.join(["00000", "00", "1", "2020", "0000000"]), "synthetic")

    def test_fail_closed(self):
        for key in ("nig", "IUP", "NIG"):
            with self.assertRaises(AssertionError):
                policy.check({key: "unrecognised"}, "synthetic")
        with self.assertRaises(AssertionError):
            policy.check(json.loads(r'{"label":"\u004cI0000000000"}'), "synthetic")
        with self.assertRaises(AssertionError):
            policy.verify_source("VAL-CIV-001", "0" * 64)


if __name__ == "__main__":
    unittest.main()
