import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"ocs"))
import from_commits as c
import validate_ocs as v
import release_adapter as a
from quality import changed_hint

class ConverterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=v.load_schema()

    def convert(self, message):
        return c.convert_message(message)[0]

    def bundle(self, commits, **kw):
        return c.make_bundle(commits,"@example/parcel-client","npm","1.2.0","2026-12-24",self.schema,**kw)

    def test_all_known_types(self):
        for kind,expected in c.MAP.items():
            with self.subTest(kind=kind):
                self.assertEqual(self.convert(kind+": Added a specific behavior.")["type"],expected)
    def test_case_and_scope(self):
        self.assertEqual(self.convert("FEAT(api): Added pagination."),{"type":"added","description":"api: Added pagination."})
    def test_bang(self):
        self.assertEqual(self.convert("fix(api)!: Removed old endpoint.")["type"],"breaking")
    def test_breaking_footer(self):
        m="feat: Add new endpoint.\n\nSome context.\n\nBREAKING CHANGE: clients must switch.\n  Update config.\nRefs: #4"
        result=self.convert(m)
        self.assertEqual(result["type"],"breaking")
        self.assertIn("clients must switch. Update config.",result["description"])
        self.assertNotIn("Refs:",result["description"])
    def test_hyphenated_breaking(self):
        self.assertEqual(self.convert("fix: Fixed schema.\n\nBREAKING-CHANGE: Required new field.")["type"],"breaking")
    def test_security_precedence(self):
        ch,w=c.convert_message("security!: Blocked legacy grants.\n\nBREAKING CHANGE: use new permissions.")
        self.assertEqual(ch["type"],"security")
        self.assertNotIn("advisory",ch)
        self.assertTrue(w)
        self.assertIn("use new permissions.",ch["description"])
    def test_no_inferred_security(self):
        self.assertEqual(self.convert("fix: Fixed security settings display.")["type"],"fixed")
    def test_unknown_requires_review(self):
        for m in ["wip: Changed stuff.","Random message"]:
            with self.assertRaises(v.InvalidOCS):c.convert_message(m)
            result,w=c.convert_message(m,True)
            self.assertEqual(result["type"],"other");self.assertTrue(w)
    def test_vague_warning_only(self):
        self.assertTrue(changed_hint("changed","Updated settings."))
        self.assertTrue(changed_hint("changed","Changed default timeout."))
        self.assertFalse(changed_hint("changed","Changed button color."))
        self.assertFalse(changed_hint("fixed","Updated settings."))
        f,w=self.bundle(["change: Updated settings."])
        self.assertTrue(w)
        self.assertEqual(v.validate_json(f["changelog.json"],self.schema),1)
    def test_bad_text(self):
        for m in ["fix: <b>HTML</b>","fix: invalid \x01 text","fix: bad \u202e text","fix: "+("x"*1601)]:
            with self.subTest(m=m[:20]),self.assertRaises(v.InvalidOCS): c.convert_message(m)
    def test_bundle_profiles(self):
        files,w=self.bundle(["feat: Added filters.","fix: Fixed duplicate emails.","fix!: Removed old route."])
        self.assertEqual(set(files),{"changelog.json","CHANGELOG.md","CHANGELOG.txt","REVIEW.txt"})
        self.assertEqual(v.validate_json(files["changelog.json"],self.schema),1)
        self.assertEqual(v.validate_markdown(files["CHANGELOG.md"],self.schema),1)
        self.assertEqual(files["CHANGELOG.md"],files["CHANGELOG.txt"])
    def test_history(self):
        f,_=self.bundle(["fixed: Bad type"],allow_unmapped=True)
        old=json.loads(f["changelog.json"]);old["releases"][0].update(version="1.1.0",date="2026-12-20")
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"old.json";p.write_text(json.dumps(old));before=p.read_bytes()
            f,_=self.bundle(["fix: Fixed duplicate emails."],history=p)
            self.assertEqual(len(json.loads(f["changelog.json"])["releases"]),2)
            self.assertEqual(before,p.read_bytes())
            with self.assertRaises(v.InvalidOCS):c.make_bundle(["fix: Something."],"different","npm","1.3.0","2026-12-25",self.schema,history=p)
            with self.assertRaises(v.InvalidOCS):c.make_bundle(["fix: Something."],"@example/parcel-client","npm","1.1.0","2026-12-25",self.schema,history=p)
    def test_never_overwrite(self):
        files,_=self.bundle(["fix: Fixed duplicate emails."])
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"output";c.write_bundle(p,files)
            before=(p/"changelog.json").read_bytes()
            with self.assertRaises(FileExistsError):c.write_bundle(p,files)
            self.assertEqual(before,(p/"changelog.json").read_bytes())
    def test_too_many(self):
        with self.assertRaises(v.InvalidOCS):self.bundle(["fix: Fixed error."]*251)
    def test_real_git_range(self):
        with tempfile.TemporaryDirectory() as t:
            def g(*args):return subprocess.check_output(["git","-C",t,*args],stderr=subprocess.DEVNULL,text=True).strip()
            g("init");g("config","user.email","test@example.invalid");g("config","user.name","OCS fixture")
            g("commit","--allow-empty","-m","feat: Initial release.");g("tag","v1.1.0")
            g("commit","--allow-empty","-m","fix: Fixed bad response.")
            g("commit","--allow-empty","-m","feat!: New API.","-m","BREAKING CHANGE: use v2.")
            g("tag","v1.2.0")
            messages=c.git_messages(Path(t),"v1.1.0","v1.2.0")
            self.assertEqual(len(messages),2)
            f,_=self.bundle(messages)
            self.assertEqual([x["type"] for x in json.loads(f["changelog.json"])["releases"][0]["changes"]],["fixed","breaking"])
            with self.assertRaises(v.InvalidOCS):c.resolve(Path(t),"--help")
            with self.assertRaises(v.InvalidOCS):c.git_messages(Path(t),"v1.2.0","v1.1.0")
    def test_github_metadata(self):
        raw={"action":"published","release":{"draft":False,"tag_name":"v1.2.0","published_at":"2026-12-24T23:59:00Z","html_url":"https://example.org/release"}}
        self.assertEqual(a.metadata("github-event",raw,"example"),("v1.2.0","2026-12-24","https://example.org/release"))
        with self.assertRaises(v.InvalidOCS):a.metadata("github-event",raw,"example",explicit_version="1.0.0")
        self.assertEqual(a.metadata("github-event",raw,"example",explicit_version="1.2.0")[0],"1.2.0")
        raw["release"]["draft"]=True
        with self.assertRaises(v.InvalidOCS):a.metadata("github-event",raw,"example")
    def test_release_please(self):
        raw={"release_created":"true","version":"1.2.0"}
        self.assertEqual(a.metadata("release-please",raw,"example","2026-12-24")[:2],("1.2.0","2026-12-24"))
        with self.assertRaises(v.InvalidOCS):a.metadata("release-please",raw,"example")
        raw["release_created"]="false"
        with self.assertRaises(v.InvalidOCS):a.metadata("release-please",raw,"example","2026-12-24")
    def test_changesets_exact_package(self):
        raw={"published":"true","publishedPackages":[{"name":"a","version":"1.2.0"},{"name":"b","version":"3.1.0"}]}
        self.assertEqual(a.metadata("changesets",raw,"b","2026-12-24")[0],"3.1.0")
        with self.assertRaises(v.InvalidOCS):a.metadata("changesets",raw,"c","2026-12-24")
    def test_explicit_publish_confirmation(self):
        for tool in ("semantic-release","standard-version"):
            with self.assertRaises(v.InvalidOCS):a.metadata(tool,{"version":"1.2.0"},"example","2026-12-24")
            self.assertEqual(a.metadata(tool,{"published":True,"version":"1.2.0"},"example","2026-12-24")[0],"1.2.0")

if __name__=="__main__":unittest.main()
