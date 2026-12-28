import os
import sys
from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

from app.reports.report_styles import (
    get_biotech_report_styles, NAVY_PRIMARY, TEAL_SECONDARY, ACCENT_CYAN,
    DARK_SLATE, MUTED_SLATE, BORDER_LIGHT, BG_SLATE_LIGHT, BG_HIGHLIGHT,
    ALERT_RED, ALERT_BG_RED, WHITE
)


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas for dynamic 'Page X of Y' and professional running headers & footers."""
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count: int):
        self.saveState()
        # Suppress header & footer on cover page
        if self._pageNumber > 1:
            # Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(NAVY_PRIMARY)
            self.drawString(40, 755, "DNAura — AI-Powered DNA Classification & Healthcare System")
            self.setFont("Helvetica", 8)
            self.setFillColor(MUTED_SLATE)
            self.drawRightString(572, 755, "Complete Project Technical Documentation")
            
            self.setStrokeColor(BORDER_LIGHT)
            self.setLineWidth(0.6)
            self.line(40, 747, 572, 747)

            # Footer
            self.setStrokeColor(BORDER_LIGHT)
            self.setLineWidth(0.6)
            self.line(40, 42, 572, 42)

            self.setFont("Helvetica", 8)
            self.setFillColor(MUTED_SLATE)
            self.drawString(40, 30, "Confidential — Educational & Research Reference")
            self.drawRightString(572, 30, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def build_pdf_documentation(output_filename: str = "DNAura_Complete_Project_Documentation.pdf"):
    styles = get_biotech_report_styles()
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=50,
        bottomMargin=50
    )

    story = []

    # =========================================================================
    # COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 40))
    story.append(Paragraph("DNAura — Genomic Intelligence Platform", styles['CoverTagline']))
    story.append(Spacer(1, 10))
    story.append(Paragraph("AI-Powered DNA Sequence Classification,<br/>Genomic Risk Assessment &amp; Healthcare Recommendation System", styles['CoverTitle']))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Complete Technical Architecture &amp; Comprehensive Module Documentation", styles['CoverSubtitle']))
    story.append(HRFlowable(width="80%", thickness=2, color=TEAL_SECONDARY, spaceAfter=25, spaceBefore=10))

    meta_table_data = [
        [Paragraph("<b>Document Purpose:</b>", styles['TableCellBold']), Paragraph("End-to-End System Architecture, Module Breakdown &amp; Engineering Specifications", styles['TableCell'])],
        [Paragraph("<b>Target Audience:</b>", styles['TableCellBold']), Paragraph("Engineers, Data Scientists, Bioinformaticians, Project Evaluators &amp; Medical Researchers", styles['TableCell'])],
        [Paragraph("<b>Date of Compilation:</b>", styles['TableCellBold']), Paragraph(datetime.now().strftime("%B %d, %Y"), styles['TableCell'])],
        [Paragraph("<b>Core Technology Stack:</b>", styles['TableCellBold']), Paragraph("Python 3.11+, Flask 3.1, MySQL 8.0 (Pooled), Scikit-Learn, Biopython, SAS JMP, ReportLab, Leaflet.js, Chart.js", styles['TableCell'])],
        [Paragraph("<b>System Version:</b>", styles['TableCellBold']), Paragraph("Release 2.5 (Production Ready with Genomic Specialist Matching)", styles['TableCell'])],
    ]
    meta_table = Table(meta_table_data, colWidths=[150, 380])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_SLATE_LIGHT),
        ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 7),
        ('BOTTOMPADDING', (0,0), (-1,-1), 7),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('LINEBELOW', (0,0), (-1,-2), 0.5, BORDER_LIGHT),
    ]))
    story.append(meta_table)

    story.append(Spacer(1, 40))

    # Executive Summary Card on Cover
    exec_card = [
        [Paragraph("<b>EXECUTIVE SUMMARY</b>", styles['TableCellBold'])],
        [Paragraph(
            "<b>DNAura</b> is an integrated biotechnology and medical web application that bridges computational genomics, "
            "machine learning classification, predictive disease analytics, and clinical healthcare delivery. "
            "Users upload raw FASTA/TXT genomic sequences to compute biophysical metrics, calculate alignment similarities, "
            "detect pathogenic mutations, predict genetic diseases (such as Cancer, Sickle Cell, Huntington's, and Cystic Fibrosis), "
            "generate SAS JMP statistical discovery charts, export publication-quality PDF dossiers, "
            "and automatically connect with verified medical specialists matching their specific genetic risk profiles for real-time appointment booking.",
            styles['TableCell']
        )]
    ]
    exec_table = Table(exec_card, colWidths=[530])
    exec_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_HIGHLIGHT),
        ('BOX', (0,0), (-1,-1), 1, TEAL_SECONDARY),
        ('PADDING', (0,0), (-1,-1), 12),
    ]))
    story.append(exec_table)

    story.append(PageBreak())

    # =========================================================================
    # SECTION 1: ARCHITECTURE OVERVIEW & TECH STACK
    # =========================================================================
    story.append(Paragraph("1. High-Level Architecture &amp; Technology Stack", styles['ReportHeader']))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_LIGHT, spaceAfter=14))

    story.append(Paragraph(
        "DNAura is built using a decoupled, production-grade <b>3-Tier Architecture</b> consisting of a responsive "
        "biotechnology frontend, a modular service-oriented Flask backend, and a high-performance pooled MySQL database.",
        styles['BodyTextCustom']
    ))
    story.append(Spacer(1, 8))

    tech_data = [
        [Paragraph("<b>Layer / Component</b>", styles['TableHeader']), Paragraph("<b>Technology &amp; Version</b>", styles['TableHeader']), Paragraph("<b>Architectural Responsibility</b>", styles['TableHeader'])],
        [Paragraph("<b>Frontend Framework</b>", styles['TableCellBold']), Paragraph("HTML5, Jinja2, Bootstrap 5.3, Custom Biotech CSS", styles['TableCell']), Paragraph("Responsive layout, Dark/Light theme switching, multi-step wizards", styles['TableCell'])],
        [Paragraph("<b>Client Analytics</b>", styles['TableCellBold']), Paragraph("Chart.js 4.4, Leaflet.js 1.9, Web Speech API", styles['TableCell']), Paragraph("Interactive nucleotide charts, dynamic hospital maps, multi-lingual voice commands", styles['TableCell'])],
        [Paragraph("<b>Backend Web Server</b>", styles['TableCellBold']), Paragraph("Python 3.11+, Flask 3.1.2, Werkzeug 3.1", styles['TableCell']), Paragraph("RESTful APIs, Blueprint modularization, session management, PBKDF2 security", styles['TableCell'])],
        [Paragraph("<b>Machine Learning</b>", styles['TableCellBold']), Paragraph("Scikit-Learn 1.6, BioPython 1.85, NumPy, Pandas", styles['TableCell']), Paragraph("k-mer frequency tokenization, gene classification, disease risk inference", styles['TableCell'])],
        [Paragraph("<b>Database Engine</b>", styles['TableCellBold']), Paragraph("MySQL 8.0+ with MySQLConnectionPool (16 conns)", styles['TableCell']), Paragraph("ACID transactions, persistent user records, doctor catalog, appointment scheduling", styles['TableCell'])],
        [Paragraph("<b>Statistical Charts</b>", styles['TableCellBold']), Paragraph("SAS JMP Statistical Platform (JSL / COM Automation)", styles['TableCell']), Paragraph("Publication-grade categorical Bubble Plots for multi-dimensional nucleotide distribution", styles['TableCell'])],
        [Paragraph("<b>PDF Report Engine</b>", styles['TableCellBold']), Paragraph("ReportLab 4.x with NumberedCanvas", styles['TableCell']), Paragraph("Dynamic 'Page X of Y' generation, vector charts, clinical diagnostic summaries", styles['TableCell'])],
        [Paragraph("<b>Conversational AI</b>", styles['TableCellBold']), Paragraph("Local Ollama LLM Daemon (Llama / Med-model)", styles['TableCell']), Paragraph("Context-aware clinical medical assistance with strict non-diagnostic guardrails", styles['TableCell'])],
    ]
    tech_table = Table(tech_data, colWidths=[120, 150, 260])
    tech_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NAVY_PRIMARY),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, BG_SLATE_LIGHT]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(tech_table)

    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 2: MODULE-BY-MODULE DETAILED BREAKDOWN
    # =========================================================================
    story.append(Paragraph("2. Detailed Module Walkthrough (Each &amp; Every Module)", styles['ReportHeader']))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_LIGHT, spaceAfter=14))

    modules = [
        {
            "num": "Module 1",
            "name": "Authentication & User Profile Management",
            "route": "/auth (register, login, profile, logout)",
            "purpose": "Manages researcher and patient onboarding, identity authentication, and secure session management.",
            "details": "Features a modern 3-step registration wizard (Account Credentials -> Personal Details -> Health Info & Theme Preference). Passwords are encrypted using Werkzeug PBKDF2/SHA-256 password hashing. User addresses are automatically geocoded into geographic coordinates (latitude and longitude) using the Google Maps Geocoding API to empower proximity-based hospital discovery."
        },
        {
            "num": "Module 2",
            "name": "DNA Sequence Upload & Biophysical Metrics",
            "route": "/sequence (index, analyze, detail)",
            "purpose": "Parses raw nucleotide sequences and computes foundational biophysical and molecular statistics.",
            "details": "Accepts raw FASTA, .TXT, or text paste sequences. Automatically sanitizes and cleans inputs by stripping headers, whitespace, and invalid characters. Computes exact counts and percentages for Adenine (A), Thymine (T), Guanine (G), and Cytosine (C). Computes GC-content %, AT-content %, GC/AT ratio, total base pairs, and molecular weight in Daltons (g/mol)."
        },
        {
            "num": "Module 3",
            "name": "Sequence Similarity & Global/Local Alignment",
            "route": "/similarity (index, align, compare)",
            "purpose": "Compares an unknown DNA sequence against reference genomes or patient baseline sequences.",
            "details": "Implements bioinformatics dynamic programming alignment algorithms (Needleman-Wunsch global alignment and Smith-Waterman local alignment). Calculates BLAST-like similarity scores, identical matches, mismatch count, gaps, and overall alignment percentage identity. Generates visual alignment match strings highlighting matching nucleotides and gap insertions."
        },
        {
            "num": "Module 4",
            "name": "Mutation Analysis & Variant Calling",
            "route": "/mutation (index, analyze)",
            "purpose": "Detects genetic mutations, point variations, and structural alterations against a reference sequence.",
            "details": "Pinpoints exact nucleotide variants across the genetic strand. Classifies mutations into three standard clinical types: Single Nucleotide Substitutions (e.g. A->G), Insertions, and Deletions. Computes the total mutation count, overall mutation rate (%), and catalogs exact coordinate positions, reference bases, and observed bases for clinical review."
        },
        {
            "num": "Module 5",
            "name": "Gene Sequence Classification (Machine Learning)",
            "route": "/classification (index, predict)",
            "purpose": "Classifies unknown DNA fragments into functional gene families using machine learning models.",
            "details": "Converts raw nucleotide strings into numeric feature vectors using k-mer frequency counting (overlapping k-mers of length 3, 4, and 6). Uses trained scikit-learn models (Random Forest, Support Vector Machines, and Multinomial Naive Bayes) pre-trained on genomic datasets to classify genes into functional categories with model confidence scores."
        },
        {
            "num": "Module 6",
            "name": "Disease Risk Prediction & Diagnostic Assessment",
            "route": "/disease (index, predict)",
            "purpose": "Predicts genetic disease predisposition and risk tiers based on genetic biomarkers.",
            "details": "Evaluates genetic sequences against trained diagnostic classifiers. Classifies sequences into target disease categories: Cancer (Oncogenic variants), Sickle Cell Anemia (HBB hemoglobinopathy markers), Huntington's Disease (HTT neurogenetic repeat markers), Cystic Fibrosis (CFTR mutations), or Healthy/Baseline. Outputs a probability percentage (0-100%) and categorizes risk into Low, Moderate, or High risk tiers."
        },
        {
            "num": "Module 7",
            "name": "Complete DNA Analysis (Composite Master Pipeline)",
            "route": "/complete-analysis (index, analyze, export)",
            "purpose": "Chains all genetic pipelines into one comprehensive, end-to-end multi-stage diagnostic suite.",
            "details": "Executes sequence sanitization, nucleotide distribution, mutation detection, gene classification, and disease prediction in a single execution pass. Stores the combined results in the complete_analyses table and generates an all-inclusive visual dashboard featuring SAS JMP statistical discovery charts, risk badges, and direct links to generate full PDF dossiers or find suitable specialists."
        },
        {
            "num": "Module 8",
            "name": "Interactive Visualizations & SAS JMP Integration",
            "route": "/visualization (index, charts)",
            "purpose": "Transforms genomic data into intuitive visual analytics for researchers and clinicians.",
            "details": "Generates interactive Chart.js visualizations including base distribution bar charts, percentage doughnuts, GC vs AT gauges, k-mer frequency histograms, and mutation scatter plots. Seamlessly integrates with the SAS JMP Statistical Platform via JSL scripting and COM automation (with built-in high-fidelity scientific renderer fallback) to produce publication-grade categorical JMP Bubble Plots."
        },
        {
            "num": "Module 9",
            "name": "Comprehensive PDF Reporting Engine",
            "route": "/reports (index, download, preview, delete)",
            "purpose": "Generates and catalogs publication-grade, printable diagnostic PDF reports.",
            "details": "Powered by ReportLab with a custom NumberedCanvas implementing dynamic 'Page X of Y' pagination, running headers, and biotech color palettes. Generates specialized PDFs for every analysis type (Complete Analysis, Disease Prediction, Mutation Analysis, Similarity, Classification). Embeds high-resolution charts, metrics tables, and clinical recommendations. Files are saved in generated_reports/ and tracked in the MySQL reports table."
        },
        {
            "num": "Module 10",
            "name": "Hospital Module & 'Find Suitable Doctor from My DNA Report'",
            "route": "/hospitals (index, search_api, ai_search, upload_pdf, api/dna-doctor-recommendations)",
            "purpose": "Connects genetic analysis directly to verified medical healthcare providers and specialists.",
            "details": "Features the brand new 'Find Suitable Doctor from My DNA Report' section: automatically analyzes the patient's generated DNA report, maps identified diseases to medical specialties (e.g., Cancer -> Medical, Surgical & Radiation Oncology; Sickle Cell -> Clinical Hematology; Huntington's -> Neurology), and fetches verified doctors from the database ranked by specialty and experience. Also includes multi-lingual Voice Search, Medical PDF report parsing, strict location intent filtering across Indian cities, and Leaflet.js interactive maps."
        },
        {
            "num": "Module 11",
            "name": "Doctor Appointment Booking System",
            "route": "/appointments (book, my_appointments, api/doctor-availability, cancel)",
            "purpose": "Enables end-to-end medical appointment scheduling with verified specialists.",
            "details": "Connects directly from doctor recommendation cards. Checks real-time doctor working days and available hours (available_slots_json). Automatically detects and filters out already-booked time slots for that doctor on the chosen date to avoid conflicts. Confirms bookings with patient contact details, logs them in the appointments table, and allows users to manage/cancel appointments in 'My Appointments'."
        },
        {
            "num": "Module 12",
            "name": "Multilingual Voice Assistant & Health Guidance",
            "route": "/health-guidance & static/js/voice.js",
            "purpose": "Provides hands-free voice-driven navigation and comprehensive preventative genomic health guidance.",
            "details": "Uses the Web Speech API supporting Indian English, Hindi, Tamil, Telugu, and Kannada. Employs a deterministic voice intent router that instantly executes commands (such as opening the health guide, navigating to hospitals, running analysis) without unnecessary conversational delays. Features disease-specific nutritional diet planning, lifestyle recommendations, and preventative healthcare guidance."
        },
        {
            "num": "Module 13",
            "name": "Local AI Medical Chatbot (Ollama Integration)",
            "route": "/chatbot (index, send_message, history)",
            "purpose": "Delivers private, local conversational AI assistance for genomic and clinical inquiries.",
            "details": "Connects to a locally running Ollama LLM daemon (listening on http://127.0.0.1:11434). Automatically checks daemon health and starts Ollama if offline. Pre-loaded with medical system prompts enforcing strict non-diagnostic, educational, and research safety guardrails. Operates completely locally to ensure zero patient genomic data leaves the user's infrastructure."
        },
        {
            "num": "Module 14",
            "name": "Administrative Governance & System Analytics",
            "route": "/admin (dashboard, users, settings, activity_logs, reports)",
            "purpose": "Provides administrative oversight, security monitoring, and system configuration controls.",
            "details": "Dedicated administrative portal with secure credentials. Provides real-time user management (activate/deactivate accounts, edit roles), system usage analytics, audit logs tracking user activity timestamps, and administrative settings toggles. Enables administrators to review system-wide reports and manage hospital/doctor directories."
        }
    ]

    for m in modules:
        mod_table_data = [
            [Paragraph(f"<b>{m['num']}: {m['name']}</b>", styles['TableCellBold']), Paragraph(f"<i>Route: {m['route']}</i>", styles['TableCell'])],
            [Paragraph("<b>Primary Purpose:</b>", styles['TableCellBold']), Paragraph(m['purpose'], styles['TableCell'])],
            [Paragraph("<b>Technical &amp; Architectural Details:</b>", styles['TableCellBold']), Paragraph(m['details'], styles['TableCell'])],
        ]
        mod_table = Table(mod_table_data, colWidths=[130, 400])
        mod_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), BG_SLATE_LIGHT),
            ('BOX', (0,0), (-1,-1), 1, BORDER_LIGHT),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('LINEBELOW', (0,0), (-1,-2), 0.5, BORDER_LIGHT),
            ('LINEAFTER', (0,0), (0,-1), 0.5, BORDER_LIGHT),
        ]))
        story.append(mod_table)
        story.append(Spacer(1, 10))

    story.append(PageBreak())

    # =========================================================================
    # SECTION 3: DATABASE ARCHITECTURE & PERSISTENCE
    # =========================================================================
    story.append(Paragraph("3. Relational Database Schema &amp; Data Models", styles['ReportHeader']))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_LIGHT, spaceAfter=14))

    story.append(Paragraph(
        "DNAura utilizes <b>MySQL 8.0+</b> with connection pooling (16 persistent connections) for high throughput "
        "and sub-millisecond query execution. The core entity relationships are structured as follows:",
        styles['BodyTextCustom']
    ))
    story.append(Spacer(1, 8))

    schema_data = [
        [Paragraph("<b>Table Name</b>", styles['TableHeader']), Paragraph("<b>Key Columns &amp; Data Types</b>", styles['TableHeader']), Paragraph("<b>Relationships &amp; Purpose</b>", styles['TableHeader'])],
        [Paragraph("<b>users</b>", styles['TableCellBold']), Paragraph("id (PK), username, email, password_hash, full_name, address, city, state, latitude, longitude, role", styles['TableCell']), Paragraph("Core user entity; stores geocoded coordinates for nearby hospital searches.", styles['TableCell'])],
        [Paragraph("<b>dna_sequences</b>", styles['TableCellBold']), Paragraph("id (PK), user_id (FK), sequence_name, raw_sequence, cleaned_sequence, length, gc_content", styles['TableCell']), Paragraph("Linked to users; caches raw and sanitized nucleotide sequences.", styles['TableCell'])],
        [Paragraph("<b>complete_analyses</b>", styles['TableCellBold']), Paragraph("id (PK), user_id (FK), sequence_id (FK), summary_metrics_json, disease_prediction_id (FK), mutation_analysis_id (FK)", styles['TableCell']), Paragraph("Composite master entity linking sequence metrics, mutation records, and disease findings.", styles['TableCell'])],
        [Paragraph("<b>disease_predictions</b>", styles['TableCellBold']), Paragraph("id (PK), user_id (FK), predicted_category, risk_category, probability, model_name", styles['TableCell']), Paragraph("Stores ML disease diagnostic predictions (Cancer, Sickle Cell, Huntington's, CF).", styles['TableCell'])],
        [Paragraph("<b>hospitals</b>", styles['TableCellBold']), Paragraph("id (PK), external_place_id, name, address, city, state, latitude, longitude, phone, opening_hours", styles['TableCell']), Paragraph("Verified healthcare centers across India; indexed by city, state, and coordinates.", styles['TableCell'])],
        [Paragraph("<b>doctors</b>", styles['TableCellBold']), Paragraph("id (PK), hospital_id (FK), full_name, specialty, qualification, experience_years, availability_days, schedule_json, consultation_fee", styles['TableCell']), Paragraph("Verified specialist doctors; linked to hospitals; powers DNA report matching and appointment bookings.", styles['TableCell'])],
        [Paragraph("<b>appointments</b>", styles['TableCellBold']), Paragraph("id (PK), user_id (FK), hospital_id (FK), doctor_id (FK), appointment_date, appointment_time, patient_name, phone, status", styles['TableCell']), Paragraph("Stores confirmed patient consultations; prevents double-booking conflicts.", styles['TableCell'])],
        [Paragraph("<b>reports</b>", styles['TableCellBold']), Paragraph("id (PK), user_id (FK), report_uuid, analysis_id, analysis_type, title, file_name, file_path, created_at", styles['TableCell']), Paragraph("Catalogs generated PDF files for instant user downloads and historical auditing.", styles['TableCell'])],
    ]
    schema_table = Table(schema_data, colWidths=[110, 220, 200])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), NAVY_PRIMARY),
        ('TEXTCOLOR', (0,0), (-1,0), WHITE),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_LIGHT),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, BG_SLATE_LIGHT]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(schema_table)

    story.append(Spacer(1, 14))

    # =========================================================================
    # SECTION 4: SECURITY & NON-DIAGNOSTIC SAFETY
    # =========================================================================
    story.append(Paragraph("4. Security, Compliance &amp; Non-Diagnostic Safety", styles['ReportHeader']))
    story.append(HRFlowable(width="100%", thickness=1, color=BORDER_LIGHT, spaceAfter=14))

    safety_card = [
        [Paragraph("<b>SECURITY &amp; COMPLIANCE HIGHLIGHTS</b>", styles['TableCellBold'])],
        [Paragraph(
            "• <b>Zero Data Leakage</b>: All Machine Learning models, SAS JMP chart generation, and the Ollama LLM run 100% locally. No patient genetic sequences are transmitted to third-party cloud APIs.<br/>"
            "• <b>Strict Input Sanitization</b>: File uploads strictly enforce FASTA/TXT and PDF magic byte verification with 10MB/16MB thresholds to protect against buffer overflows.<br/>"
            "• <b>SQL Injection Prevention</b>: 100% of database interactions utilize parameterized prepared queries via the MySQL connection pool.<br/>"
            "• <b>Non-Diagnostic Clinical Wording</b>: The system rigorously adheres to medical disclaimers; all ML outputs and doctor matches are framed as informational genomic risk indicators requiring professional clinical consultation.",
            styles['TableCell']
        )]
    ]
    safety_table = Table(safety_card, colWidths=[530])
    safety_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_HIGHLIGHT),
        ('BOX', (0,0), (-1,-1), 1, TEAL_SECONDARY),
        ('PADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(safety_table)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    return output_filename


if __name__ == "__main__":
    out_file = build_pdf_documentation()
    print(f"Documentation PDF successfully created: {os.path.abspath(out_file)}")
