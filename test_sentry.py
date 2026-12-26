import io
import unittest
from sentry import audit


def check(records):
    return audit(io.StringIO("split,text,label\n" + records))


class AuditTests(unittest.TestCase):
    def test_unicode_and_spacing(self):
        self.assertEqual(check("train,Ｆoo  BAR,a\ntest, foo bar ,a"),
                         ["OVERLAP train=1 test=2"])

    def test_group_conflict(self):
        rows = "test,x,a\ntrain,X,b\ntrain,x,a\ntest,x,b"
        self.assertEqual(check(rows), ["CONFLICT train=2,3 test=1,4"])

    def test_within_split_only(self):
        self.assertEqual(check("train,x,a\ntrain,X,a\ntest,y,a"), [])

    def test_multiline_csv(self):
        rows = 'train,"first,\nsecond",a\ntest,"first, second",a'
        self.assertEqual(check(rows), ["OVERLAP train=1 test=2"])

    def test_bad_records(self):
        for row in ("train,,a", "test,x,", "dev,x,a", "train,x", "test,x,a,b"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                check("train,x,a\ntest,y,a\n" + row)

    def test_headers(self):
        for header in ("split,text", "split,text,label,text"):
            with self.assertRaises(ValueError):
                audit(io.StringIO(header + "\n"))

    def test_missing_split(self):
        with self.assertRaises(ValueError):
            check("train,x,a")

    def test_preserves_punctuation(self):
        self.assertEqual(check("train,C++,a\ntest,C,a"), [])
