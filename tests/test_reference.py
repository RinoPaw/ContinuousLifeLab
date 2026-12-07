import tempfile
import unittest
from pathlib import Path
import numpy as np
from continuous_life.reference import replay, audit, ref

class ReferenceTests(unittest.TestCase):
    def test_replay_and_accounting(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "replay"
            report = replay(270, 300, path)
            with np.load(path/"trace.npz", allow_pickle=False) as data:
                trace = data["trace"].copy()
            self.assertEqual(audit(trace, 270), report["audit"])
            self.assertEqual(report["metrics"]["steps"], report["audit"]["steps"])
            trace[0, ref.COLS.index("motor")] += .1
            with self.assertRaises(ValueError):
                audit(trace, 270)
            with self.assertRaises(FileExistsError):
                replay(270, 300, path)

if __name__ == "__main__":
    unittest.main()
