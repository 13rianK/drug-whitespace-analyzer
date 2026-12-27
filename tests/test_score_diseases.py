"""Run with: python -m unittest discover tests"""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "drug-whitespace-analyzer", "scripts"))
import score_diseases as sd

DISEASE = {"disease_name": "A", "therapeutic_area": "Oncology", "us_prevalence": 100000,
           "severity_category": "debilitating"}
DRUG = {"disease_name": "A"}


def trial(phase):
    return {"disease_name": "A", "trial_phase": phase, "trial_status": "RECRUITING"}


class Scoring(unittest.TestCase):
    def test_phase_spellings(self):
        for text, key in [("Phase 2", "PHASE2"), ("PHASE3", "PHASE3"), ("Phase 1b/2a", "PHASE1"),
                          ("PHASE2/PHASE3", "PHASE2"), (None, None)]:
            self.assertEqual(sd.normalize_phase(text), key)

    def test_phase_3_trial_gets_phase_3_weight(self):
        got = sd.compute_scores([DISEASE], [DRUG], [trial("Phase 3")], [])[0]
        self.assertEqual(got["weighted_pipeline_count"], 0.6)

    def test_approval_rates_come_from_the_workbook(self):
        rates = {"Oncology": {"PHASE1": .05, "PHASE2": .155, "PHASE3": .592,
                              "orphan": 1.4, "breakthrough": 1.25, "novel": .7}}
        got = sd.compute_scores([DISEASE], [DRUG], [trial("Phase 2"), trial("Phase 3")], [], rates)[0]
        self.assertEqual(got["expected_new_approvals"], 0.75)

    def test_missing_data_is_not_ranked(self):
        text = {**DISEASE, "us_prevalence": "about 1 million"}
        for disease, drugs in [(DISEASE, []), (text, [DRUG])]:
            got = sd.compute_scores([disease], drugs, [], [])[0]
            self.assertIsNone(got["composite_whitespace_score"])
            self.assertTrue(got["data_gaps"])

    def test_unmatched_names_are_found(self):
        self.assertEqual(sd.find_unmatched_names([DISEASE], Drugs=[{"disease_name": "A (alpha)"}]),
                         {"Drugs": ["A (alpha)"]})


if __name__ == "__main__":
    unittest.main()
