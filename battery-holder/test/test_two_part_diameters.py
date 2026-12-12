"""Rebuild custom three-cell holders through the printable STL exporter."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


BUILDER = Path(__file__).resolve().parents[1] / "scripts/build_two_part_cradle.py"


class TwoPartDiameterTest(unittest.TestCase):
    def test_custom_diameters(self):
        # These widths previously left zero-area triangles at the deck edge.
        for diameter in ("18.2", "18.6"):
            with self.subTest(diameter=diameter), tempfile.TemporaryDirectory() as directory:
                result = subprocess.run(
                    [sys.executable, str(BUILDER), "--cells", "3", "--fit-d", diameter,
                     "--output-dir", directory], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                stem = f"battery-3-protected-two-part-{diameter}mm"
                self.assertEqual({p.name for p in Path(directory).iterdir()},
                                 {f"{stem}-base.stl", f"{stem}-frame.stl"})


if __name__ == "__main__":
    unittest.main()
