import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import core, quick

class ReliabilityTests(unittest.TestCase):
    def test_interrupted_save_is_completed(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(core, 'DATA', Path(folder)):
            before=core.state()
            after=dict(before, revision=before['revision']+1)
            core.atomic_json(core.DATA/'save-transaction.json', {'history': [], 'state': after})
            self.assertEqual(core.state()['revision'], after['revision'])
            self.assertFalse((core.DATA/'save-transaction.json').exists())

    def test_unpin_matches_syllable_separators(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            quick.change('pin', 'nihao', '你好', root)
            quick.change('unpin', "ni'hao", '你好', root)
            self.assertEqual(quick.read(root)[0], [{'code':'nihao','word':'你好','mode':'unpin'}])

    def test_background_job_does_not_block_status(self):
        import jobs, threading, time
        entered, release = threading.Event(), threading.Event()
        def work():
            entered.set()
            release.wait(3)
            return {'ok': True}
        result = jobs.start_callable(work)
        try:
            self.assertTrue(entered.wait(1))
            self.assertEqual(jobs.status()['id'], result['async_job'])
            self.assertTrue(jobs.status()['running'])
            with self.assertRaises(ValueError):
                jobs.start_callable(work)
        finally:
            release.set()
            for _ in range(100):
                if not jobs.status()['running']: break
                time.sleep(.01)
        self.assertEqual(jobs.status()['result'], {'ok': True})
