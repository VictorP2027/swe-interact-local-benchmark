import json,sys,tempfile,unittest
from pathlib import Path
import contract_guard as gate

class VerificationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.folder=tempfile.TemporaryDirectory()
        self.root=Path(self.folder.name);self.repo=self.root/"repo";self.repo.mkdir()
        (self.repo/"source.txt").write_text("broken")
        self.pack=self.root/"pack.json"
    def tearDown(self):self.folder.cleanup()
    def configure(self,code,kind="json",timeout=5):
        self.pack.write_text(json.dumps(dict(schema_version=1,id="test",fingerprint=["*.txt"],checks=[
            dict(id="behavior",kind=kind,argv=[sys.executable,"-c",code],timeout_seconds=timeout)])))
    def meaningful_check(self):
        self.configure("import json;from pathlib import Path;print(json.dumps(dict(passed=Path('source.txt').read_text()=='correct',executed=1)))")
    def evaluate(self,_=0):return gate.check_repository(self.repo,self.pack)
    def test_real_assertion_passes_and_cleans_probe(self):
        self.meaningful_check();(self.repo/"source.txt").write_text("correct")
        self.assertTrue(self.evaluate()["verified"])
        self.assertEqual([p.name for p in self.repo.iterdir()],["source.txt"])
    def test_successful_exit_without_tests_cannot_verify(self):
        self.configure("import json;print(json.dumps(dict(Action='pass',Package='fake')))",kind="go-test-json")
        r=self.evaluate();self.assertFalse(r["verified"]);self.assertEqual(r["checks"][0]["status"],"no_tests")
    def test_json_zero_assertions_cannot_verify(self):
        self.configure("print('{\"passed\":true,\"executed\":0}')")
        self.assertFalse(self.evaluate()["verified"])
    def test_all_skipped_go_tests_cannot_verify(self):
        events=[dict(Action='run',Package='fake',Test='TestSkipped'),
                dict(Action='skip',Package='fake',Test='TestSkipped'),dict(Action='pass',Package='fake')]
        r=gate.classify('go-test-json',0,'\n'.join(json.dumps(e) for e in events))
        self.assertEqual(r['status'],'no_tests');self.assertEqual(r['tests_executed'],0)
    def test_skipped_tests_are_excluded_from_execution_count(self):
        events=[dict(Action='run',Test='TestSkipped'),dict(Action='skip',Test='TestSkipped'),
                dict(Action='run',Test='TestReal'),dict(Action='pass',Test='TestReal'),dict(Action='pass')]
        r=gate.classify('go-test-json',0,'\n'.join(json.dumps(e) for e in events))
        self.assertEqual(r['status'],'pass');self.assertEqual(r['tests_executed'],1)
    def test_incomplete_go_test_events_cannot_verify(self):
        events=[dict(Action='run',Test='TestIncomplete'),dict(Action='pass')]
        r=gate.classify('go-test-json',0,'\n'.join(json.dumps(e) for e in events))
        self.assertEqual(r['status'],'no_tests')
    def test_missing_verifier_blocks(self):
        self.meaningful_check();p=json.loads(self.pack.read_text());p["checks"][0]["argv"]=["definitely-missing-contract-verifier"];self.pack.write_text(json.dumps(p))
        r=self.evaluate();self.assertEqual(r["status"],"verification_error");self.assertFalse(r["verified"])
    def test_verifier_source_mutation_invalidates_pass(self):
        self.configure("from pathlib import Path;Path('source.txt').write_text('correct');print('{\"passed\":true,\"executed\":1}')")
        r=self.evaluate();self.assertTrue(r["source_changed_during_check"]);self.assertFalse(r["verified"])
    def test_empty_pack_rejected(self):
        self.pack.write_text('{"schema_version":1,"checks":[]}')
        with self.assertRaises(ValueError):self.evaluate()
    def test_real_repair_rechecks_current_source(self):
        self.meaningful_check()
        def repair(message,index):
            self.assertIn("verification failed",message)
            (self.repo/"source.txt").write_text("correct");return dict(exit_code=0)
        r=gate.repair_loop(self.evaluate,repair,self.root/"reports",2)
        self.assertTrue(r["verified"]);self.assertEqual(len(r["checks"]),2);self.assertEqual(len(r["repairs"]),1)
    def test_agent_success_without_fix_exhausts_budget(self):
        self.meaningful_check();r=gate.repair_loop(self.evaluate,lambda *_:dict(exit_code=0),self.root/"reports",2)
        self.assertFalse(r["verified"]);self.assertEqual(r["status"],"blocked");self.assertEqual(len(r["repairs"]),2)
    def test_verification_error_does_not_prompt_repair(self):
        self.configure("print('{}')")
        def repair(*_):self.fail("No repair should run when verification is unevaluable")
        r=gate.repair_loop(self.evaluate,repair,self.root/"reports",2);self.assertEqual(r["status"],"blocked")
    def test_timeout_blocks_and_cleans_probe(self):
        self.configure("import time;time.sleep(20)",timeout=.05)
        r=self.evaluate();self.assertFalse(r["verified"]);self.assertEqual(r["checks"][0]["status"],"timeout")
        self.assertEqual([p.name for p in self.repo.iterdir()],["source.txt"])
    def test_callback_failure_is_recorded_as_blocked(self):
        self.meaningful_check()
        def repair(*_):raise RuntimeError("agent unavailable")
        r=gate.repair_loop(self.evaluate,repair,self.root/"reports",2)
        self.assertEqual(r["status"],"blocked");self.assertFalse(r["verified"])

if __name__=="__main__":unittest.main()
