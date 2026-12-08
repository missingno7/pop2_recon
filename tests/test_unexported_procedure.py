"""An ASM claim may name a PROC the module does not export: the listing of the same assembly gives its offset."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from module_gate import listing_procedures

LISTING = ("CHECK_ROM_SIGNATURE  . . . . . .  \tF PROC\t0152\tPRINCE_TEXT\tGlobal\tLength = 001E\n"
           "IGNORE_CTRL_BREAK  . . . . . . .  \tF PROC\t00CC\tPRINCE_TEXT\tLength = 0001\n"
           "INPUT_DONE . . . . . . . . . . .  \tL NEAR\t0188\tPRINCE_TEXT\n"
           "TRACK_KEYBOARD_IRQ . . . . . . .  \tN PROC\t008D\tPRINCE_TEXT\tLength = 002B\n")


class UnexportedProcedureTests(unittest.TestCase):
    def test_only_procedures_without_global_are_taken(self):
        self.assertEqual(listing_procedures(LISTING),
                         {"IGNORE_CTRL_BREAK": ("PRINCE_TEXT", 0xCC), "TRACK_KEYBOARD_IRQ": ("PRINCE_TEXT", 0x8D)})
        self.assertEqual(listing_procedures(None), {})


if __name__ == "__main__":
    unittest.main()
