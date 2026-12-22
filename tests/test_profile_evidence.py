import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_profile_evidence import reconcile


def bilingual(name, pt, en):
    return (f"\n## Português\n| Pergunta | **{name}:** {pt} | Fonte |\n"
            f"\n## English\n| Question | **{name}:** {en} | Source |\n")


class ProfileEvidenceTests(unittest.TestCase):
    def test_actual_profile_has_bilingual_case_evidence(self):
        self.assertIn("SignalPath", reconcile((ROOT / "README.md").read_text(encoding="utf-8")))

    def test_exchanging_rows_and_events_in_one_language_is_not_parity(self):
        text = bilingual("SignalPath", "18.000 eventos; 150 linhas.", "150 events; 18,000 rows.")
        with self.assertRaisesRegex(ValueError, "differ"):
            reconcile(text)

    def test_same_error_in_both_languages_still_fails_against_source_facts(self):
        text = bilingual("MarginOps", "56 linhas de venda.", "56 sales lines.")
        with self.assertRaisesRegex(ValueError, "MarginOps"):
            reconcile(text, {"MarginOps": {"sales_lines": 65}})

    def test_complaints_month_must_match_in_translation(self):
        text = bilingual("Clearline", "24 reclamações de 1 a 7 de janeiro de 2025.",
                         "24 complaints from June 1 to 7, 2025.")
        with self.assertRaisesRegex(ValueError, "differ"):
            reconcile(text)
