"""Offline tests for the CONADLIGIA53 scraper (no network access)."""

import re
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scraper # noqa: E402

# One job exactly as ANOFM returns it (only the fields we use)
SAMPLE_JOB = {
    "id": 3437058,
    "employer_tax_code": "41360953",
    "occupation": "LUCRATOR BUCATARIE (SPALATOR VASE MARI)",
    "address_locality_name": "Gorj > MUNICIPIUL TARGU JIU > TARGU JIU",
    "work_regime_id": 1,
    "job_expiry_date": "2026-12-31",
}

class TestCleanLocation(unittest.TestCase):
    def test_keep_only_the_locality_with_diacritics(self):
        self.assertEqual(scraper.clean_location("Gorj > MUNICIPIUL TARGU JIU > TARGU JIU"), "Târgu Jiu")
        
    def test_bucharest_sector_becomes_bucuresti(self):
        self.assertEqual(scraper.clean_location("Municipiul București > MUNICIPIUL BUCURESTI > BUCURESTI SECTORUL 3"), "București")
        
    def test_unknown_locality_is_capitalized(self):
        self.assertEqual(scraper.clean_location("Dolj > MUNICIPIUL CRAIOVA > CRAIOVA"), "Craiova")

    def test_known_locality_gets_diacritics(self):
        self.assertEqual(scraper.clean_location("Iasi > MUNICIPIUL IASI > IASI"), "Iași")

class TestConvertWorkmode(unittest.TestCase):
    def test_office_is_on_site(self):
        self.assertEqual(scraper.convert_workmode(1), 'on-site')
        
    def test_office_plus_remote_is_hybrid(self):
        self.assertEqual(scraper.convert_workmode(4), "hybrid")

    def test_unknown_value_is_none(self):
        self.assertIsNone(scraper.convert_workmode(99))
        
class TestIsValid(unittest.TestCase):
    def test_active_job_of_our_company_is_valid(self):
        self.assertTrue(scraper.is_valid(SAMPLE_JOB, today=date(2026,11,27)))
        
    def test_expired_job_is_not_valid(self):
        self.assertFalse(scraper.is_valid(SAMPLE_JOB, today=date(2027, 1, 1)))

    def test_job_of_another_company_is_not_valid(self):
        other = dict(SAMPLE_JOB, employer_tax_code="12345678")
        self.assertFalse(scraper.is_valid(other, today=date(2026, 11, 27)))


class TestBuildJob(unittest.TestCase):
    def test_builds_the_peviitor_format(self):
        job = scraper.build_job(SAMPLE_JOB)
        self.assertEqual(job["url"], "https://mediere.anofm.ro/app/module/mediere/job/3437058")
        self.assertEqual(job["title"], "LUCRATOR BUCATARIE (SPALATOR VASE MARI)")
        self.assertEqual(job["company"], "CONADLIGIA53 S.R.L.")
        self.assertEqual(job["cif"], "41360953")
        self.assertEqual(job["location"], ["Târgu Jiu"])
        self.assertEqual(job["workmode"], "on-site")
        self.assertEqual(job["status"], "scraped")
        self.assertRegex(job["date"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

    def test_unknown_workmode_is_left_out(self):
        job = scraper.build_job(dict(SAMPLE_JOB, work_regime_id=99))
        self.assertNotIn("workmode", job)


if __name__ == "__main__":
    unittest.main()