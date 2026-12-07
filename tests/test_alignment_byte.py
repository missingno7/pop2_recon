"""Nameless alignment byte (docs/acceptance.md): one zero byte after an exact claim, owned by no claim."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from common import ROOT
import module_gate

PAD = "    DB 0  ; Word alignment before the next routine.\n"


class AlignmentByteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from oracle import Oracle
        cls.oracle = Oracle.load()

    def judge(self, group, edit=lambda s: s, label="base", claims=None):
        from assembler import assemble_asm
        from binding import declarations, fixes
        from omf import OmfReader
        recipe = json.loads((ROOT / f"recipes/{group}.json").read_text())
        binding = json.loads((ROOT / recipe["binding"]).read_text())
        source = (ROOT / recipe["source"]).read_text().replace("\r\n", "\n")
        edited = edit(source)
        self.assertTrue(label == "base" or edited != source)
        work = ROOT / "build/workers/tests/alignment_byte" / group.replace("/", "_") / label
        work.mkdir(parents=True, exist_ok=True)
        (work / "GROUP.ASM").write_bytes(edited.encode("ascii"))
        result = assemble_asm(work / "GROUP.ASM", recipe["profile"], flags=recipe["flags"], workdir=work / "asm")
        self.assertTrue(result.ok, result.log)
        module = OmfReader().read(result.obj_bytes)
        binding.update(declarations=declarations(module), fixups=fixes(module))
        picked = [{k: c[k] for k in ("target_id", "public")} for c in recipe["claims"]
                  if claims is None or c["public"] in claims]
        return module_gate.check_group(result.obj_bytes, picked, self.oracle, binding=binding,
                                       group_id=recipe["group_id"])

    def refused(self, report, public, message):
        claim = next(c for c in report["claims"] if c["public"] == public)
        self.assertFalse(claim["exact"])
        self.assertRegex(claim["reason"], message)
        self.assertEqual(report["alignment_bytes"], [])

    def test_real_padding_needs_no_name(self):
        report = self.judge("ptool/frame_rect")
        self.assertTrue(report["exact"])
        self.assertEqual(report["drafts"], [])
        self.assertEqual(report["alignment_bytes"], [{"object_offset": 27, "after": "root:1129:4d72"}])
        erase = next(c for c in report["claims"] if c["public"] == "ERASERECT")
        self.assertEqual((erase["emitted_size"], erase["expected_size"]), (27, 27))  # the byte is not the claim's

    def test_a_jump_to_a_label_before_the_byte_does_not_address_it(self):
        # `jmp near ptr return_source` ends SCROLL_CONTEXT_RECTANGLE: MASM encodes 0 with a self-relative fixup to
        # its own segment, so the raw decode points at the byte while the linked jump goes back to return_source.
        report = self.judge("rectangle_text_trailer")
        self.assertTrue(report["exact"])
        self.assertIn({"object_offset": 595, "after": "root:1129:c188"}, report["alignment_bytes"])

    def test_a_nonzero_byte_is_refused(self):
        report = self.judge("ptool/frame_rect", lambda s: s.replace(PAD, "    DB 90h\n"), "nonzero")
        self.refused(report, "ERASERECT", "not zero")

    def test_two_bytes_are_refused(self):
        report = self.judge("ptool/frame_rect", lambda s: s.replace(PAD, "    DB 0, 0\n"), "two",
                            claims={"ERASERECT"})
        self.refused(report, "ERASERECT", "trimming forbidden")

    def test_a_byte_control_can_reach_is_refused(self):
        # `add ax, 4` has retf 4's length: control falls through into the byte.
        report = self.judge("ptool/frame_rect", lambda s: s.replace("    retf 4\nERASERECT ENDP",
                                                                    "    add ax, 4\nERASERECT ENDP"), "reach")
        self.refused(report, "ERASERECT", "Control can reach the alignment byte")

    def test_an_addressed_byte_is_refused(self):
        labelled = lambda s: s.replace(PAD, "pad_byte LABEL NEAR\n    DB 0\n")
        report = self.judge("ptool/frame_rect", lambda s: labelled(s).replace(
            "    mov ax, 0\n", "    mov ax, OFFSET pad_byte\n", 1), "offset")
        self.refused(report, "ERASERECT", "addresses the alignment byte")
        report = self.judge("ptool/frame_rect", lambda s: labelled(s).replace(
            "    mov ax, 0\n", "    jz pad_byte\n    nop\n", 1), "jump")
        self.refused(report, "ERASERECT", "addresses the alignment byte")

    def test_a_byte_not_aligning_the_next_public_is_refused(self):
        # COPYBITS ends at an even link address: a zero byte after it would misalign DRAWSTRING.
        report = self.judge("graf/measure_text", lambda s: s.replace("COPYBITS ENDP\n", "COPYBITS ENDP\n    DB 0\n"),
                            "even", claims={"MEASURE_CHARACTER", "CLIPRECT", "CLIPRESTORE", "COPYBITS"})
        self.refused(report, "COPYBITS", "trimming forbidden")

    def test_the_byte_rule_itself(self):
        from binding import instructions
        rows = instructions(bytes.fromhex("5dca0400"))           # pop bp; retf 4
        space = SimpleNamespace(data=bytes(8), relocations=[])
        actual = bytes.fromhex("5dca040000")
        module_gate._alignment_pad(actual, 4, 1, rows, 4, [], space)  # the accepted shape
        for message, args in (
                ("not zero", (bytes.fromhex("5dca040090"), 4, 1, rows, 4, [], space)),
                ("not zero", (actual, 4, 1, rows, 4, [], SimpleNamespace(data=bytes(5) + b"\x90", relocations=[]))),
                ("word-align", (actual, 4, 0, rows, 4, [], space)),
                ("fixup", (actual, 4, 1, rows, 4, [{"segment_offset": 3, "field_width": 2}], space)),
                ("relocation", (actual, 4, 1, rows, 4, [], SimpleNamespace(data=bytes(8),
                                                                          relocations=[{"image_offset": 5}]))),
                ("Control can reach", (actual, 4, 1, instructions(bytes.fromhex("5d050400")), 4, [], space))):
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                module_gate._alignment_pad(*args)


if __name__ == "__main__":
    unittest.main()
