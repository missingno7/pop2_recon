"""The whole-link plan stays complete and consistent (the link itself is `python tools/whole_link.py --check`)."""
import contextlib
import inspect
import io
import shutil
import sys
import unittest
from unittest import mock
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from common import ROOT, read_json
import whole_link


class LinkPlanTests(unittest.TestCase):
    def setUp(self):
        self.plan = read_json(whole_link.PLAN)

    def placed(self):
        out = list(self.plan["root"])

        def walk(area):
            for section in area:
                out.extend(section["files"])
                for nested in section.get("areas", []):
                    walk(nested)
        for area in self.plan["areas"]:
            walk(area)
        for library in self.plan["libraries"]:
            out.extend(library.get("members", []))
        return out

    def test_every_accepted_component_is_linked_exactly_once(self):
        manifest = read_json(ROOT / "layout/manifest.json")
        paths = {o["recipe"] for o in manifest["owners"]} | set(manifest["data_groups"])
        accepted = {p[len("recipes/"):-len(".json")] for p in paths
                    if read_json(ROOT / p).get("kind") != "PINNED_RUNTIME"}
        modules = {"link:" + m["name"] for m in read_json(ROOT / "link/modules.json")}
        # Rebuilt run-time modules take their members' places in RTLUTILS.LIB instead of a FILE or library member.
        rebuilt = {p for p in accepted if read_json(ROOT / f"recipes/{p}.json").get("kind") == "manager_asm"}
        self.assertEqual(sorted(row["module"] for row in self.plan["rtlutils"]), sorted(rebuilt))
        accepted -= rebuilt
        counts = Counter(self.placed())
        self.assertEqual({n for n, c in counts.items() if c > 1}, set())
        self.assertEqual(set(counts), accepted | modules)
        self.assertEqual(set(self.plan["modules"]), accepted | modules)

    def test_file_names_are_unique_dos_names(self):
        files = [m["file"] for m in self.plan["modules"].values()]
        self.assertEqual(len(files), len(set(files)))
        self.assertTrue(all(f.replace("_", "").isalnum() and f == f.upper() and len(f) <= 8 for f in files))

    def test_fills_name_linked_modules(self):
        placed = set(self.placed())
        for fill in self.plan["fills"]:
            self.assertIn(fill.get("after") or fill["before"], placed)

    def test_rebuilt_modules_are_replaced_by_the_library_manager_not_spliced(self):
        import re
        self.assertNotIn("bytearray", inspect.getsource(whole_link.rtlutils))
        stage = ROOT / "build/workers/tests/whole_link_rtlutils"
        shutil.rmtree(stage, ignore_errors=True)
        stage.mkdir(parents=True)
        whole_link.rtlutils(self.plan, ROOT / "build/workers/tests/whole_link", stage)
        shipped = whole_link.pinned(self.plan["tools"]["rtlutils"])
        library = (stage / "RTLUTILS.LIB").read_bytes()
        self.assertNotEqual(library, shipped)
        self.assertEqual(sorted(p.name for p in stage.iterdir()), ["LIB.EXE", "LIB.RSP", "RTLUTILS.LIB"])

        def modules(data, name):
            work = stage / name
            work.mkdir()
            (work / "LIB.EXE").write_bytes(whole_link.pinned(self.plan["tools"]["lib"]))
            (work / "X.LIB").write_bytes(data)
            whole_link.dos([str((work / "LIB.EXE").resolve()), "X,LISTING.TXT;"], work, 300)
            text = (work / "LISTING.TXT").read_text(encoding="latin1")
            return {m[0].upper(): int(m[2], 16) for m in re.findall(r"^(\S+)\s+Offset: ([0-9a-f]+)H\s+Code and data size: ([0-9a-f]+)H",
                                                                   text, re.M | re.I)}, [m[0].upper() for m in re.findall(
                r"^(\S+)\s+Offset: ([0-9a-f]+)H", text, re.M | re.I)]
        old_sizes, old_order = modules(shipped, "old")
        new_sizes, new_order = modules(library, "new")
        self.assertEqual(new_order, old_order)                                    # the link takes members in library order
        rebuilt = {row["basename"] for row in self.plan["rtlutils"]}
        changed = {n for n in old_sizes if old_sizes[n] != new_sizes[n]}       # `expand` keeps its size (two immediates)
        self.assertTrue({"RTCOMMON"} <= changed <= rebuilt)

    def test_building_needs_no_original_executable(self):
        self.assertNotIn("oracle", inspect.signature(whole_link.variables).parameters)
        self.assertNotIn("Oracle", inspect.getsource(whole_link.link))
        out = ROOT / "build/workers/tests/whole_link_build_only"
        shutil.rmtree(out, ignore_errors=True)

        def forbidden(*args, **kwargs):
            raise AssertionError("the original executable was read")
        with mock.patch.object(whole_link, "Oracle", mock.Mock(load=forbidden)), \
                mock.patch("oracle.Oracle.load", forbidden), \
                mock.patch.object(whole_link, "link", lambda target: (b"EXE", "MAP", 0)), \
                mock.patch.object(sys, "argv", ["whole_link.py", "--build-only", "--output", str(out)]):
            with contextlib.redirect_stdout(io.StringIO()):
                whole_link.main()
        self.assertEqual(((out / "POP.EXE").read_bytes(), (out / "POP.MAP").read_text()), (b"EXE", "MAP"))
        for flag in ("--check", "--record"):
            with mock.patch.object(sys, "argv", ["whole_link.py", "--build-only", flag]):
                with self.assertRaises(ValueError):
                    whole_link.main()

    def test_comparison_of_the_original_with_itself(self):
        from oracle import Oracle
        oracle = Oracle.load()
        report = whole_link.compare(oracle.data, oracle)
        self.assertTrue(report["identical"] and report["mz_header_equal"])
        self.assertEqual(report["bytes_equal"], report["bytes_total"])
        self.assertEqual((report["file_bytes_different"], report["relocation_tables_same_records"]), (0, True))

    def test_a_worse_link_is_refused_and_never_recorded(self):
        best = read_json(ROOT / "evidence/whole-link.json")
        whole_link.require_not_worse(best)
        for change in ({"bytes_equal": best["bytes_equal"] - 1}, {"mz_header_equal": False},
                       {"generated_variables": best["generated_variables"] + 1},
                       {"file_bytes_different_outside_relocations": 1}, {"relocation_tables_same_records": False}):
            with self.assertRaises(ValueError):
                whole_link.require_not_worse(dict(best, **change))

    def test_a_changed_record_is_not_taken_for_a_changed_order(self):
        from oracle import Oracle
        oracle = Oracle.load()
        offset, count = whole_link.relocation_tables(oracle.spaces, oracle.data)[0]
        records = [oracle.data[offset + 4 * i:offset + 4 * i + 4] for i in range(count)]

        def compared(rows):
            data = oracle.data[:offset] + b"".join(rows) + oracle.data[offset + 4 * count:]
            return whole_link.file_comparison(data, oracle, oracle)
        swapped = compared([records[1], records[0]] + records[2:])
        self.assertTrue(swapped["relocation_tables_same_records"])
        self.assertEqual(swapped["file_bytes_different_outside_relocations"], 0)
        self.assertFalse(compared([records[1]] + records[1:])["relocation_tables_same_records"])
        outside = whole_link.file_comparison(oracle.data[:-1] + bytes([oracle.data[-1] ^ 1]), oracle, oracle)
        self.assertEqual(outside["file_bytes_different_outside_relocations"], 1)


if __name__ == "__main__":
    unittest.main()
