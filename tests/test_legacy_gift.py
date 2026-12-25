"""Synthetic archives only. No submitted work or distributed assessments."""
import unittest

from docencia.gift import GiftError, parse_gift
from docencia.legacy_gift import parse_legacy_gift


class LegacyGiftTests(unittest.TestCase):
    def test_synthetic_source_banks(self):
        for size, prompt, options in [
            (159, "<pre>x[::2]</pre> &amp;bar{e}", "=&bar{e}\n~%-50%&bar{i}"),
            (160, "<pre>\nlabels = {'a': 1}\nvalues = {v for v in labels}\n</pre>",
             "~%+50%Uno\n~%-100%Dos\n~%50%Tres"),
            (180, "<p>Escoge una igualdad</p>", "=x=y<sup>n</sup>\n~%-50%x=z<sup>m</sup>"),
            (60, "Straightforward", "=A\n~B"),
        ]:
            with self.subTest(size=size):
                bank = "$CATEGORY: Test\n" + "\n\n".join(
                    f"::F{i}::[html]{prompt} {{\n{options}\n}}" for i in range(size))
                parsed = parse_legacy_gift(bank, language="en")
                self.assertEqual(len(parsed),size)
                self.assertEqual(parsed[-1]["id"],f"F{size-1}")
                self.assertTrue(all(q["category"]=="Test" and q["prompt"]==prompt for q in parsed))
                if size == 60:
                    self.assertEqual(parsed,parse_gift(bank))
                else:
                    with self.assertRaises(GiftError):
                        parse_gift(bank.split("\n\n")[0])
                if size == 160:
                    self.assertEqual([o["weight"] for o in parsed[0]["options"]],[50,-100,50])
                else:
                    self.assertEqual(parsed[0]["options"][0]["text"],options.splitlines()[0][1:])

    def test_math_option_not_extra_correct_answer(self):
        text = "::Q::[html]Which? {\n~x=y&lt;sup&gt;n&lt;/sup&gt;\n=Other\n}"
        result = parse_legacy_gift(text)[0]["options"]
        self.assertEqual([o["weight"] for o in result],[0,100])
        self.assertEqual(result[0]["text"],"x=y&lt;sup&gt;n&lt;/sup&gt;")

    def test_categories_comments_and_types(self):
        bank = ("// heading\n$CATEGORY: A\n::1::[html]<pre>// heading\nx = x[::2]</pre>{FALSE}\n"
                "$CATEGORY: B\n::2::[html]&lt;pre&gt;x[::2]&lt;/pre&gt;{#2:0.01}")
        a,b = parse_legacy_gift(bank)
        self.assertEqual(a["prompt"],"<pre>// heading\nx = x[::2]</pre>")
        self.assertFalse(a["true_answer"])
        self.assertEqual(b["category"],"B")
        self.assertEqual(b["numerical"][0]["tolerance"],0.01)

    def test_reject_ambiguous_malformed_or_unsafe(self):
        for case in (
            "Question {\n=Yes\n~No\n}\n$CATEGORY: changed\n::A::Other{TRUE}",
            "<pre>x[::2]{TRUE}", "Nested {other} {TRUE}",
            "Q {\n=x=y<sup>n</sup>~Other\n~B\n}",
            "Q {\n=bad=other\n~B\n}",
            "<script>active()</script>{FALSE}", "<p onclick='x'>Q</p>{TRUE}",
            "Q {\n~%10%a\n~%60%b\n}", "Q {\n=A\n~A\n}",
        ):
            with self.subTest(case=case), self.assertRaises(GiftError):
                parse_legacy_gift("::A::[html]"+case)

    def test_matching_mixed_banks(self):
        for size, pairs in ((160,16),(60,2)):
            with self.subTest(size=size):
                rows = "\n".join(f"=<p><code>modo='{k}'</code></p> -> <p>texto {k}</p>" for k in "xyzw")
                prompt = "<pre><code>d = {'k':1}</code></pre> <code>{i:i for i in d}</code>"
                tests = [f"::M{k}::[html]{prompt} {{\n{rows}\n}}" for k in range(pairs)]
                tests.extend(f"::S{k}::[html]One? {{\n=<code>{{'x':2}}</code>\n~Other\n}}"
                             for k in range(size-pairs))
                parsed = parse_legacy_gift("\n\n".join(tests))
                self.assertEqual(len(parsed),size)
                self.assertEqual(sum(q["type"]=="matching" for q in parsed), pairs)
                self.assertEqual(parsed[0]["prompt"],prompt)
                self.assertEqual(len(parsed[0]["matches"]),4)
                self.assertEqual(parsed[0]["matches"][0],
                                 {"left":"<p><code>modo='x'</code></p>","right":"<p>texto x</p>"})
                self.assertEqual(parsed[-1]["options"][0]["text"],"<code>{'x':2}</code>")
