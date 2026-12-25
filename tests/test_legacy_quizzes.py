"""Private, synthetic reconstructions of the old on-disk contract, without real tests."""
import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from docencia.feedback import build_feedback
from docencia.moodle import check_moodle


def save(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def question(n, form, size, reverse_tf=False):
    title = f"Pregunta {n:02}"
    # Across all four sets: 43 true/false positions. The final form uses
    # a different source at position 43.
    source = 46 if size == 45 and form == 4 and n == 43 else n
    tf = source in ((3, 7, 11, 15, 43) if size == 45 else (3, 7))
    q = dict(question_number=n, source_name=f"q{source:02}", source_category="Topic",
             workshop=1, subcategory="Synthetic", type="choice", numeric_answer=None,
             numeric_tolerance=None, subcategory_cycle=1,
             pool_restarted_before_selection=False, option_mapping=[])
    prefix = "Respuesta " if form % 2 else ""
    if n % 4 == 0:
        q.update(type="numerical", numeric_answer="3.5", numeric_tolerance="0.1")
        body = "#3.5:0.1"
        masked = "#\n=3.5:0.1#"
    else:
        if n % 4 == 1 or (not tf and n % 4 == 3):
            options = [("=", None), ("~", "-50"), ("~", None)]
        elif n % 4 == 2:
            options = [("~", "50"), ("~", "50"), ("~", "-100")]
        else:
            q["type"] = "truefalse"
            options = [("~", None), ("=", None)]
        lines, labels = [], []
        for i, (kind, weight) in enumerate(options):
            marker = kind + (f"%{weight}%" if weight is not None else "")
            lines.append(marker + f"PRIVATE{i+1}")
            labels.append(marker)
        body = "FALSE" if q["type"] == "truefalse" else "\n".join(lines)
        answers = []
        for i in range(len(options)):
            source_index = (i + form) % len(options)
            kind, weight = options[source_index]
            label = chr(65+i)
            details = (dict(is_correct=kind == "=") if q["type"] == "truefalse"
                       else dict(kind=kind, weight=weight))
            q["option_mapping"].append(dict(label=label, source_index=source_index+1, **details))
            answers.append(labels[source_index] + prefix + label)
        if tf and reverse_tf:
            answers.reverse()
        masked = "\n" + "\n".join(answers)
    bank = f"::q{source:02}::[html]Item {source} <pre>x[::2]</pre> {{\n{body}\n}}\n"
    gift = f"::{title}::[html]<p>{title}</p>{{{masked}\n}}\n"
    return q, bank, gift


def fingerprints(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in folder.iterdir()}


class LegacyQuizzes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def fixture(self, name="demo", size=4):
        folder = self.root/name
        folder.mkdir()
        manifest = folder/"demo_manifest.json"
        versions = []
        all_bank = {}
        masked = []
        for model in range(1,5):
            slug = f"v{model:02}"
            category = f"Topic/Version {model:02}"
            masked.append("$CATEGORY: " + category + "\n")
            rows, bank, gift = zip(*(question(n, model, size, reverse_tf=(
                model == 1 and (name != "final" or n != 43)))
                for n in range(1,size+1)))
            all_bank.update(zip((row["source_name"] for row in rows), bank))
            masked.extend(gift)
            pdf = f"{slug}.pdf"
            (folder/pdf).write_bytes(b"%PDF-1.4\n% synthetic " + slug.encode() + b"\n%%EOF")
            versions.append(dict(version_name=f"Version {model:02}", version_slug=slug,
                                 seed=model, pdf_path=pdf, gift_path="masked.gift",
                                 moodle_category=category, questions=list(rows)))
        (folder/"bank.gift").write_text("$CATEGORY: Topic\n\n" + "\n".join(all_bank.values()),encoding="utf-8")
        (folder/"masked.gift").write_text("\n".join(masked),encoding="utf-8")
        save(manifest,dict(input="bank.gift", versions=versions))
        # Capture the synthetic originals before any check, never from the audit output.
        proof = self.root/(name+".json")
        save(proof,dict(sha256=fingerprints(folder),language="es",
                        attestation="Teacher compared distributed originals and archived bank."))
        return manifest,dict(legacy_base=folder,legacy_evidence=proof)

    def test_four_sets(self):
        count = tf = inverted = 0
        for name, size in zip(("first","second","third","final"), (20,20,20,45)):
            manifest, options = self.fixture(name,size)
            if name == "first":
                extra = manifest.parent/"v01-en.pdf"
                extra.write_bytes(b"%PDF-1.4\n% additional language\n%%EOF")
                proof = json.loads(options["legacy_evidence"].read_bytes())
                proof["sha256"][extra.name] = hashlib.sha256(extra.read_bytes()).hexdigest()
                proof["extra_pdfs"] = {"v01":[extra.name]}
                save(options["legacy_evidence"], proof)
            originals = fingerprints(manifest.parent)
            for i in range(1,5):
                order = [f"Pregunta {n:02}" for n in range(1,size+1)]
                result = check_moodle(manifest,f"v{i:02}",order,**options)
                self.assertEqual(result["status"],"ok")
                self.assertTrue(result["order_checked"])
                self.assertFalse(result["moodle_verified"])
                self.assertEqual(result["category"],f"Topic/Version {i:02}")
                self.assertEqual([s["reference"] for s in result["slots"]],order)
                for slot in result["slots"]:
                    if slot["type"] == "truefalse":
                        tf += 1
                        inverted += slot["labels"] == ["B", "A"]
                count += len(result["slots"])
            self.assertEqual(originals,fingerprints(manifest.parent))
        self.assertEqual((count,tf,inverted),(420,43,10))

    def test_provenance(self):
        manifest, options = self.fixture()
        result = check_moodle(manifest,"v01",legacy_base=manifest.parent)
        self.assertEqual(result["status"],"unverified")
        self.assertTrue(result["legacy"]["required"])
        self.assertEqual(result["legacy"]["sha256"],fingerprints(manifest.parent))
        result = check_moodle(manifest,"v01",["Pregunta 02","Pregunta 01"],**options)
        self.assertEqual(result["status"],"mismatch")
        self.assertTrue(result["differences"])
        with self.assertRaises(ValueError):
            check_moodle(manifest,"v99",**options)
        bank = manifest.parent/"bank.gift"
        bank.write_text(bank.read_text(encoding="utf-8").replace("Item","Other"), encoding="utf-8")
        with self.assertRaises(ValueError):
            check_moodle(manifest,"v01",**options)

    def test_changed_masked_key(self):
        manifest, options = self.fixture()
        gift = manifest.parent/"masked.gift"
        raw = gift.read_text(encoding="utf-8")
        for initial, wrong in (("~Respuesta B\n=Respuesta A", "=Respuesta B\n~Respuesta A"),
                               ("=3.5:0.1#", "=3.5:0.2#"),
                               ("~%-50%Respuesta A", "~%-25%Respuesta A"),
                               ("Pregunta 02", "Pregunta 01")):
            with self.subTest(initial=initial):
                self.assertIn(initial,raw)
                gift.write_text(raw.replace(initial,wrong,1),encoding="utf-8")
                with self.assertRaises(ValueError):
                    check_moodle(manifest,"v01",legacy_base=manifest.parent)

    def test_inconsistent_originals(self):
        manifest, options = self.fixture()
        initial = manifest.read_bytes()
        for change in ("category","duplicate","index","negative","truth","tolerance","missing","path"):
            with self.subTest(change=change):
                data = json.loads(initial)
                version = data["versions"][0]
                a,b,c,d = version["questions"]
                if change == "category":
                    version["moodle_category"] = "Topic/Other"
                elif change == "duplicate":
                    data["versions"][1]["version_slug"] = "v01"
                elif change == "index":
                    a["option_mapping"][0]["source_index"] = 0
                elif change == "negative":
                    b["option_mapping"][1]["weight"] = "-90"
                elif change == "truth":
                    c["option_mapping"][0]["is_correct"] = False
                elif change == "tolerance":
                    d["numeric_tolerance"] = "0.2"
                elif change == "missing":
                    del a["source_name"]
                else:
                    version["pdf_path"] = "../demo.json"
                save(manifest,data)
                with self.assertRaises(ValueError):
                    check_moodle(manifest,"v01",legacy_base=manifest.parent)

    def test_feedback_requires_independent_evidence(self):
        manifest, options = self.fixture()
        before = fingerprints(manifest.parent)
        config = self.root/"config.json"
        save(config,dict(schema_version=1,identifier_column="ID",model_column="Model",
                         feedback_column="Text",status_column="State",
                         question_columns={str(n):f"P{n}" for n in range(1,5)},
                         answer_columns={str(n):f"A{n}" for n in range(1,5)},
                         max_scores={str(n):1 for n in range(1,5)}))
        sheet = self.root/"results.csv"
        raw = ("ID;Model;State;P1;P2;P3;P4;A1;A2;A3;A4;Text;Grade\n"
               "synth;v01;Done;0;0.5;1;1;A;A;A;3.5;;7,25\n")
        sheet.write_text(raw,encoding="utf-8")
        blocked = self.root/"blocked"
        result = build_feedback(manifest,[sheet],config,blocked,legacy_base=manifest.parent)
        self.assertNotEqual(result["status"],"ok")
        self.assertFalse(result["legacy"]["verified"])
        self.assertFalse(list(blocked.glob("*.csv")))
        result = build_feedback(manifest,[sheet],config,self.root/"review",detailed=True,**options)
        self.assertEqual(result["status"],"ok",result)
        with Path(result["outputs"][0]).open(encoding="utf-8-sig",newline="") as stream:
            row, = csv.DictReader(stream,delimiter=";")
        self.assertEqual((row["ID"],row["Grade"]),("synth","7,25"))
        self.assertIn("penalización",row["Text"])
        self.assertIn("crédito parcial",row["Text"])
        self.assertNotIn("PRIVATE",row["Text"])
        self.assertEqual(sheet.read_text(encoding="utf-8"),raw)
        self.assertEqual(fingerprints(manifest.parent),before)
        invalid = self.root/"invalid"
        bank = manifest.parent/"bank.gift"
        bank.write_bytes(bank.read_bytes().replace(b"PRIVATE1", b"OTHER"))
        result = build_feedback(manifest,[sheet],config,invalid,**options)
        self.assertNotEqual(result["status"],"ok")
        self.assertFalse(list(invalid.glob("*.csv")))

    def test_signed_delimited_percentages(self):
        from decimal import Decimal
        from docencia.legacy_quizzes import _percentage
        for token in ("%25%", "%50%", "%+50%", "%-33.33333%", "-50%", "50"):
            self.assertEqual(_percentage(token), Decimal(token.strip("%")))
        for token in ("%50", "%%", "%%25%", "%-50%%", "25%%", "% 50%", "%+%", "NaN", 50, True):
            with self.subTest(token=token), self.assertRaises(ValueError):
                _percentage(token)
        manifest, options = self.fixture()
        data = json.loads(manifest.read_bytes())
        for version in data["versions"]:
            for q in version["questions"]:
                for option in q["option_mapping"]:
                    if option.get("weight") is not None:
                        option["weight"] = "%" + option["weight"] + "%"
        save(manifest,data)
        before = fingerprints(manifest.parent)
        result = check_moodle(manifest,"v01",legacy_base=manifest.parent)
        self.assertEqual(result["status"],"unverified")
        self.assertEqual(before,fingerprints(manifest.parent))
        with self.assertRaises(ValueError):
            check_moodle(manifest,"v01",**options)

    def test_commands_in_private_course(self):
        import subprocess
        import sys
        from docencia.project import initialize_course
        from docencia.portable import layout, standard_roles
        course = self.root
        paths = layout("es")
        initialize_course(course, portable=True, spaces=standard_roles(paths), language="es")
        self.root = course/paths[3]
        manifest, options = self.fixture()
        cli = Path(__file__).resolve().parents[1]/"scripts/docencia.py"

        def run(*args, expected=0):
            proc = subprocess.run([sys.executable,"-B",cli,*args], cwd=course, capture_output=True)
            self.assertEqual(proc.returncode,expected,proc.stderr[:300])
            return json.loads(proc.stdout)
        before = fingerprints(manifest.parent)
        self.assertEqual(run("validate-bank",manifest.parent/"bank.gift","--legacy-html")["questions"],4)
        args = ["--legacy-base",manifest.parent]
        self.assertEqual(run("check-moodle",manifest,"--model","v01",*args,expected=1)["status"],"unverified")
        args += ["--legacy-evidence",options["legacy_evidence"]]
        self.assertEqual(run("check-moodle",manifest,"--model","v01",*args)["status"],"ok")
        config = self.root/"config.json"
        save(config,dict(identifier_column="ID",model_column="Model",status_column="State",
                         feedback_column="Text",question_columns={str(n):f"P{n}" for n in range(1,5)},
                         max_scores={str(n):1 for n in range(1,5)}))
        sheet = self.root/"results.csv"
        sheet.write_text("ID;Model;State;P1;P2;P3;P4;Text;Grade\nx;v01;Done;0;0.5;1;1;;7,25\n",encoding="utf-8")
        result = run("build-feedback",manifest,*args,"--input",sheet,"--config",config,
                     "--output",self.root/"feedback")
        self.assertEqual(result["status"],"ok")
        self.assertEqual(before,fingerprints(manifest.parent))
