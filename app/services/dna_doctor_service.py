import json
import logging
from typing import Dict, Any, List, Optional
from app.database.connection import get_db

logger = logging.getLogger(__name__)

# Medical specialty mappings based on diagnostic DNA categories and genomic findings
DISEASE_SPECIALTY_MAP = {
    'cancer': {
        'primary': [
            'Medical Oncology',
            'Surgical Oncology',
            'Radiation Oncology'
        ],
        'secondary': [
            'Gynecological Oncology',
            'Thoracic Surgical Oncology',
            'Head and Neck Oncology',
            'Palliative Medicine & Oncology',
            'Medical Oncology & Hematology',
            'Medical Oncology & Pathology'
        ],
        'reason': "Recommended based on oncogenic and pathogenic genetic variants identified in your DNA report."
    },
    'sickle': {
        'primary': [
            'Clinical Hematology & Bone Marrow Transplant',
            'Medical Oncology & Hematology'
        ],
        'secondary': [
            'Pediatrician',
            'General Physician'
        ],
        'reason': "Recommended based on hemoglobinopathy and beta-globin (HBB) variant markers identified in your DNA report."
    },
    'cystic': {
        'primary': [
            'Pediatrician',
            'General Physician',
            'Cardiologist'
        ],
        'secondary': [
            'General Surgery'
        ],
        'reason': "Recommended for CFTR genetic variant evaluation, pulmonary management, and specialized genetic counseling."
    },
    'huntington': {
        'primary': [
            'Neurologist',
            'General Physician'
        ],
        'secondary': [
            'Palliative Medicine & Oncology'
        ],
        'reason': "Recommended for neurogenetic assessment and trinucleotide repeat clinical consultation."
    },
    'healthy': {
        'primary': [
            'General Physician',
            'Cardiologist'
        ],
        'secondary': [
            'Orthopedic Doctor'
        ],
        'reason': "Recommended for routine preventative genomic wellness check and baseline cardiovascular health screening."
    }
}


def get_user_dna_reports_and_analyses(user_id: int) -> List[Dict[str, Any]]:
    """
    Fetches all available generated reports and completed genomic analyses for the user.
    Integrates results from reports, complete_analyses, disease_predictions, and mutation_analyses.
    """
    if not user_id:
        return []

    results = []
    seen_keys = set()

    try:
        with get_db() as conn:
            cur = conn.cursor(dictionary=True)

            # 1. Fetch user's formal generated reports
            sql_reports = """
                SELECT 
                    r.id as report_id,
                    r.report_uuid,
                    r.title,
                    r.analysis_type,
                    r.analysis_id,
                    r.file_name,
                    r.created_at,
                    c.sequence_name as complete_seq_name,
                    c.summary_metrics_json,
                    c.disease_prediction_id as complete_dp_id,
                    d.sequence_name as dp_seq_name,
                    d.predicted_category as dp_category,
                    d.risk_category as dp_risk,
                    d.probability as dp_prob,
                    m.sample_name as mut_sample_name,
                    m.total_mutations as mut_total,
                    m.mutation_rate as mut_rate
                FROM reports r
                LEFT JOIN complete_analyses c ON r.analysis_type = 'complete' AND r.analysis_id = c.id
                LEFT JOIN disease_predictions d ON (
                    (r.analysis_type = 'disease' AND r.analysis_id = d.id)
                    OR (r.analysis_type = 'complete' AND c.disease_prediction_id = d.id)
                )
                LEFT JOIN mutation_analyses m ON (
                    (r.analysis_type = 'mutation' AND r.analysis_id = m.id)
                    OR (r.analysis_type = 'complete' AND c.mutation_analysis_id = m.id)
                )
                WHERE r.user_id = %s
                ORDER BY r.created_at DESC
                LIMIT 20
            """
            cur.execute(sql_reports, (user_id,))
            report_rows = cur.fetchall() or []

            for row in report_rows:
                rep_id = row['report_id']
                rep_key = f"rep_{rep_id}"
                if rep_key in seen_keys:
                    continue
                seen_keys.add(rep_key)

                # Extract findings
                pred_category = row.get('dp_category')
                risk_tier = row.get('dp_risk')
                probability = row.get('dp_prob')
                total_muts = row.get('mut_total')
                mutation_rate = row.get('mut_rate')
                seq_name = row.get('complete_seq_name') or row.get('dp_seq_name') or row.get('mut_sample_name') or 'DNA Sequence'

                # If complete analysis, also check summary_metrics_json
                if row.get('summary_metrics_json'):
                    try:
                        metrics = json.loads(row['summary_metrics_json'])
                        if not pred_category and metrics.get('predicted_category'):
                            pred_category = metrics.get('predicted_category')
                        if not risk_tier and metrics.get('risk_category'):
                            risk_tier = metrics.get('risk_category')
                        if probability is None and metrics.get('disease_probability') is not None:
                            probability = metrics.get('disease_probability')
                        if total_muts is None and metrics.get('total_mutations') is not None:
                            total_muts = metrics.get('total_mutations')
                    except Exception:
                        pass

                results.append({
                    'report_id': rep_id,
                    'report_uuid': row.get('report_uuid'),
                    'title': row.get('title') or 'DNA Analysis Report',
                    'analysis_type': row.get('analysis_type') or 'complete',
                    'created_at': row['created_at'].strftime("%d %b %Y, %I:%M %p") if row.get('created_at') else "",
                    'raw_date': row.get('created_at'),
                    'sequence_name': seq_name,
                    'predicted_category': pred_category or 'General DNA Analysis',
                    'risk_category': risk_tier or 'Standard',
                    'probability': round(float(probability), 1) if probability is not None else None,
                    'total_mutations': total_muts if total_muts is not None else 0,
                    'mutation_rate': round(float(mutation_rate), 1) if mutation_rate is not None else None,
                    'is_formal_report': True
                })

            # 2. Also check if user has standalone disease_predictions not yet turned into formal reports
            sql_dp = """
                SELECT id, sequence_name, predicted_category, probability, risk_category, created_at
                FROM disease_predictions
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT 5
            """
            cur.execute(sql_dp, (user_id,))
            dp_rows = cur.fetchall() or []
            for dp in dp_rows:
                dp_key = f"dp_{dp['id']}"
                if dp_key in seen_keys:
                    continue
                seen_keys.add(dp_key)

                results.append({
                    'report_id': f"analysis_dp_{dp['id']}",
                    'report_uuid': None,
                    'title': f"Disease Prediction: {dp.get('predicted_category') or 'Genomic Risk'}",
                    'analysis_type': 'disease',
                    'created_at': dp['created_at'].strftime("%d %b %Y, %I:%M %p") if dp.get('created_at') else "",
                    'raw_date': dp.get('created_at'),
                    'sequence_name': dp.get('sequence_name') or 'DNA Sequence',
                    'predicted_category': dp.get('predicted_category') or 'Healthy',
                    'risk_category': dp.get('risk_category') or 'Standard',
                    'probability': round(float(dp['probability']), 1) if dp.get('probability') is not None else None,
                    'total_mutations': 0,
                    'mutation_rate': None,
                    'is_formal_report': False
                })

            cur.close()
    except Exception as e:
        logger.error(f"Error fetching user DNA reports for doctor recommendations: {e}", exc_info=True)

    return results


def map_findings_to_specialties(predicted_category: Optional[str] = None,
                                 total_mutations: int = 0) -> Dict[str, Any]:
    """
    Maps identified genomic findings and disease classifications to appropriate medical doctor specialties.
    """
    category_clean = (predicted_category or "").lower().strip()

    # Match predefined disease specialties
    matched_config = None
    matched_disease = "Healthy"

    for disease_key, config in DISEASE_SPECIALTY_MAP.items():
        if disease_key in category_clean:
            matched_config = config
            if disease_key == 'sickle':
                matched_disease = "Sickle Cell Disease"
            elif disease_key == 'cystic':
                matched_disease = "Cystic Fibrosis"
            elif disease_key == 'huntington':
                matched_disease = "Huntington's Disease"
            else:
                matched_disease = disease_key.title()
            break

    if not matched_config:
        # Fallback to high mutation burden -> Oncology
        if total_mutations > 10:
            matched_config = DISEASE_SPECIALTY_MAP['cancer']
            matched_disease = "Genomic Mutation Variance"
        else:
            matched_config = DISEASE_SPECIALTY_MAP['healthy']
            matched_disease = "Genomic Screening / General"

    primary_specialties = matched_config['primary']
    secondary_specialties = matched_config['secondary']
    all_specialties = primary_specialties + secondary_specialties

    return {
        'matched_disease': matched_disease,
        'primary_specialties': primary_specialties,
        'secondary_specialties': secondary_specialties,
        'all_specialties': all_specialties,
        'reason': matched_config['reason']
    }


def get_recommended_doctors_for_dna_report(user_id: int, report_id: Any = None, limit: int = 8) -> Dict[str, Any]:
    """
    Main function to fetch user's DNA report, analyze the results, and recommend
    verified doctors matching the identified genetic findings.
    """
    user_reports = get_user_dna_reports_and_analyses(user_id)

    if not user_reports:
        return {
            'has_reports': False,
            'reports': [],
            'selected_report': None,
            'findings': None,
            'specialties': [],
            'doctors': []
        }

    # Find selected report or default to latest
    selected_report = user_reports[0]
    if report_id:
        target_str = str(report_id).strip()
        for r in user_reports:
            if str(r['report_id']) == target_str or str(r.get('report_uuid')) == target_str:
                selected_report = r
                break

    # Analyze results and map to medical specialties
    pred_category = selected_report.get('predicted_category')
    total_mutations = selected_report.get('total_mutations') or 0
    mapping = map_findings_to_specialties(pred_category, total_mutations)
    target_specialties = mapping['all_specialties']

    # Fetch verified doctors from the database matching target specialties
    doctors = []
    try:
        with get_db() as conn:
            cur = conn.cursor(dictionary=True)

            placeholders = ", ".join(["%s"] * len(target_specialties))
            sql = f"""
                SELECT 
                    d.id,
                    d.hospital_id,
                    d.full_name,
                    d.specialty,
                    d.qualification,
                    d.experience_years,
                    d.availability_days,
                    d.available_slots_json,
                    d.schedule_json,
                    d.consultation_fee,
                    h.name as hospital_name,
                    h.address as hospital_address,
                    h.city as hospital_city,
                    h.state as hospital_state,
                    h.phone as hospital_phone
                FROM doctors d
                JOIN hospitals h ON d.hospital_id = h.id
                WHERE d.specialty IN ({placeholders})
                ORDER BY 
                    CASE 
                        WHEN d.specialty IN ({", ".join(["%s"] * len(mapping['primary_specialties']))}) THEN 1 
                        ELSE 2 
                    END,
                    d.experience_years DESC
                LIMIT %s
            """
            params = list(target_specialties) + list(mapping['primary_specialties']) + [limit]
            cur.execute(sql, tuple(params))
            rows = cur.fetchall() or []

            for d in rows:
                # Format availability
                avail_days = d.get('availability_days') or "Monday - Saturday"
                fee = d.get('consultation_fee')
                formatted_fee = f"₹{fee} per visit" if fee else "Fee upon booking"

                # Extract qualifications
                qual = d.get('qualification') or "Medical Specialist"
                qual_short = qual.split('•')[0].strip() if '•' in qual else qual
                if len(qual_short) > 65:
                    qual_short = qual_short[:62] + "..."

                # Clean working hours
                time_range = "09:00 AM – 01:00 PM"
                if d.get('schedule_json'):
                    try:
                        sched = json.loads(d['schedule_json'])
                        for day_slots in sched.values():
                            if isinstance(day_slots, list) and day_slots:
                                time_range = f"{day_slots[0]} – {day_slots[-1]}"
                                break
                    except Exception:
                        pass

                # Specialty Badge Style
                is_primary = d.get('specialty') in mapping['primary_specialties']
                match_badge = "Top Match for Genetic Risk" if is_primary else "Related Specialist"

                doctors.append({
                    'id': d['id'],
                    'hospital_id': d['hospital_id'],
                    'full_name': d['full_name'],
                    'specialty': d['specialty'],
                    'qualification': qual,
                    'qualification_short': qual_short,
                    'experience_years': d.get('experience_years') or 10,
                    'availability_days': avail_days,
                    'availability_time': time_range,
                    'consultation_fee': fee,
                    'formatted_fee': formatted_fee,
                    'hospital_name': d['hospital_name'],
                    'hospital_address': d.get('hospital_address') or "",
                    'hospital_city': d.get('hospital_city') or "",
                    'hospital_state': d.get('hospital_state') or "",
                    'hospital_phone': d.get('hospital_phone') or "",
                    'is_primary_match': is_primary,
                    'match_badge': match_badge,
                    'match_reason': mapping['reason']
                })

            cur.close()
    except Exception as e:
        logger.error(f"Error querying doctors for DNA report recommendations: {e}", exc_info=True)

    return {
        'has_reports': True,
        'reports': user_reports,
        'selected_report': selected_report,
        'findings': {
            'disease': mapping['matched_disease'],
            'predicted_category': selected_report.get('predicted_category'),
            'risk_category': selected_report.get('risk_category'),
            'probability': selected_report.get('probability'),
            'total_mutations': selected_report.get('total_mutations'),
            'mutation_rate': selected_report.get('mutation_rate'),
            'reason': mapping['reason']
        },
        'specialties': mapping['primary_specialties'],
        'doctors': doctors
    }
