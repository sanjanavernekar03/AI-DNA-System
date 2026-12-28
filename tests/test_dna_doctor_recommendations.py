import unittest
import json
from app import create_app
from app.database.connection import get_db
from app.services.dna_doctor_service import (
    map_findings_to_specialties,
    get_user_dna_reports_and_analyses,
    get_recommended_doctors_for_dna_report
)


class TestDnaDoctorRecommendations(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

        with get_db() as conn:
            cur = conn.cursor(dictionary=True)
            # Find a user with existing DNA reports
            cur.execute("""
                SELECT u.id, u.username 
                FROM users u
                JOIN reports r ON u.id = r.user_id
                LIMIT 1
            """)
            user = cur.fetchone()
            if not user:
                cur.execute("SELECT id, username FROM users LIMIT 1")
                user = cur.fetchone()
            self.user_id = user['id'] if user else 1
            self.username = user['username'] if user else 'test'
            cur.close()

        with self.client.session_transaction() as sess:
            sess['user_id'] = self.user_id
            sess['username'] = self.username

    def test_specialty_mapping_rules(self):
        """Verify genetic findings properly map to clinical medical specialties."""
        # Cancer mapping
        cancer_map = map_findings_to_specialties("Cancer Risk", 100)
        self.assertIn("Medical Oncology", cancer_map['primary_specialties'])
        self.assertIn("Surgical Oncology", cancer_map['primary_specialties'])
        self.assertEqual(cancer_map['matched_disease'], "Cancer")

        # Sickle Cell mapping
        sickle_map = map_findings_to_specialties("Sickle Cell Anemia", 10)
        self.assertTrue(any("Hematology" in s for s in sickle_map['primary_specialties']))
        self.assertIn("Sickle Cell", sickle_map['matched_disease'])

        # Huntington mapping
        hunt_map = map_findings_to_specialties("Huntington's Disease", 5)
        self.assertIn("Neurologist", hunt_map['primary_specialties'])
        self.assertEqual(hunt_map['matched_disease'], "Huntington's Disease")

        # Cystic Fibrosis mapping
        cf_map = map_findings_to_specialties("Cystic Fibrosis", 12)
        self.assertEqual(cf_map['matched_disease'], "Cystic Fibrosis")

        # General / Baseline mapping
        gen_map = map_findings_to_specialties("Healthy", 0)
        self.assertIn("General Physician", gen_map['primary_specialties'])

    def test_service_returns_verified_doctors_from_db(self):
        """Verify service retrieves real doctors from MySQL with complete doctor attributes."""
        res = get_recommended_doctors_for_dna_report(user_id=self.user_id, limit=8)
        self.assertIsInstance(res, dict)
        self.assertIn('has_reports', res)
        self.assertIn('doctors', res)

        if res['has_reports'] and res['doctors']:
            first_doc = res['doctors'][0]
            self.assertIn('full_name', first_doc)
            self.assertIn('specialty', first_doc)
            self.assertIn('qualification', first_doc)
            self.assertIn('experience_years', first_doc)
            self.assertIn('hospital_name', first_doc)
            self.assertIn('availability_days', first_doc)
            self.assertIn('formatted_fee', first_doc)
            self.assertTrue(first_doc['hospital_id'] > 0)
            self.assertTrue(first_doc['id'] > 0)

            # Verify doctor really exists in the MySQL database
            with get_db() as conn:
                cur = conn.cursor(dictionary=True)
                cur.execute("SELECT id, full_name, specialty FROM doctors WHERE id = %s", (first_doc['id'],))
                db_doc = cur.fetchone()
                cur.close()
                self.assertIsNotNone(db_doc)
                self.assertEqual(db_doc['full_name'], first_doc['full_name'])

    def test_hospitals_page_renders_new_dna_doctor_section(self):
        """Verify the Hospitals page renders the new section without altering existing features."""
        response = self.client.get('/hospitals/')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')

        # Check that the new section is present
        self.assertIn('id="dna-report-doctors-section"', html)
        self.assertIn('FIND SUITABLE DOCTOR FROM MY DNA REPORT', html)
        self.assertIn('Genomic Specialist Matcher', html)

        # Check that existing hospital search elements are still intact
        self.assertIn('id="ai-hospital-section"', html)
        self.assertIn('FIND A HOSPITAL &amp; SPECIALIST', html)
        self.assertIn('id="ai-speech-transcript-input"', html)

    def test_dna_doctor_recommendations_api(self):
        """Verify the JSON API endpoint returns doctor recommendations for a selected report."""
        # 1. API GET without parameters (uses latest report)
        response = self.client.get('/hospitals/api/dna-doctor-recommendations')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data.get('success'))
        self.assertIn('data', data)

        res_data = data['data']
        self.assertIn('has_reports', res_data)
        self.assertIn('doctors', res_data)

        # 2. If user has reports, test with explicit report_id
        if res_data.get('has_reports') and res_data.get('reports'):
            first_report = res_data['reports'][0]
            rep_id = first_report['report_id']
            rep_response = self.client.get(f'/hospitals/api/dna-doctor-recommendations?report_id={rep_id}')
            self.assertEqual(rep_response.status_code, 200)
            rep_data = rep_response.get_json()
            self.assertTrue(rep_data.get('success'))
            self.assertEqual(rep_data['data']['selected_report']['report_id'], rep_id)


if __name__ == '__main__':
    unittest.main()
