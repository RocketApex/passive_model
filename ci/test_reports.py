"""Check the report contract without Docker or network access."""

import io
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest

publish = runpy.run_path(str(Path(__file__).resolve().parents[1] / "bin/ci"))["publish"]


def report(name, *, total=1, result=""):
    return (f'<testsuites><testsuite name="{name}" tests="{total}" failures="0" errors="0" skipped="0">'
            f'<testcase classname="{name}" name="example">{result}</testcase></testsuite></testsuites>').encode()


class ReportsTest(unittest.TestCase):
    def collect(self, *documents):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name)
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            for index, data in enumerate(documents):
                entry = tarfile.TarInfo(f"./TEST-{index}.xml")
                entry.size = len(data)
                archive.addfile(entry, io.BytesIO(data))
        publish(stream, path)
        return sorted(p.read_bytes() for p in path.glob("*.xml"))

    def test_collects_required_and_additional_suites(self):
        docs = [report("ExtraTest"), report("PassiveModelTest")]
        self.assertEqual(self.collect(docs[1]), [docs[1]])
        self.assertEqual(self.collect(*docs), sorted(docs))

    def test_incomplete_evidence_cannot_pass(self):
        good = report("PassiveModelTest")
        for files in ([], [report("ExtraTest")], [good, good], [report("PassiveModelTest", total=2)], [b"<testsuites/>"]):
            with self.subTest(files=files), self.assertRaises(ValueError):
                self.collect(*files)

    def test_result_failures_cannot_pass_with_a_successful_exit(self):
        for tag in ("failure", "error", "skipped"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                self.collect(report("PassiveModelTest"), report("ExtraTest", result=f"<{tag}/>"))


if __name__ == "__main__":
    unittest.main()
