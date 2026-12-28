import pytest
from app import create_app
from app.services.voice_assistant_service import process_voice_assistant_command, _match_deterministic_rules

@pytest.fixture
def app_ctx():
    app = create_app()
    with app.app_context():
        yield app

def test_navigation_intents(app_ctx):
    assert _match_deterministic_rules("open dashboard") == 'OPEN_DASHBOARD'
    assert _match_deterministic_rules("open complete analysis") == 'OPEN_COMPLETE_ANALYSIS'
    assert _match_deterministic_rules("कम्प्लीट एनालिसिस खोलो") in ['OPEN_COMPLETE_ANALYSIS', 'RUN_COMPLETE_ANALYSIS']
    assert _match_deterministic_rules("ಕಂಪ್ಲೀಟ್ ಅನಾಲಿಸಿಸ್ ತೆರೆಯಿರಿ") in ['OPEN_COMPLETE_ANALYSIS', 'RUN_COMPLETE_ANALYSIS']
    assert _match_deterministic_rules("open similarity analysis") == 'OPEN_SIMILARITY'
    assert _match_deterministic_rules("open mutation analysis") == 'OPEN_MUTATION'
    assert _match_deterministic_rules("open disease prediction") == 'OPEN_DISEASE_PREDICTION'
    assert _match_deterministic_rules("open health guide") == 'OPEN_HEALTH_GUIDANCE'
    assert _match_deterministic_rules("open diet planner") in ['OPEN_DIET_PLANNER', 'CREATE_DIET_PLAN']
    assert _match_deterministic_rules("open hospitals") in ['OPEN_HOSPITALS', 'FIND_HOSPITAL']
    assert _match_deterministic_rules("open my appointments") == 'OPEN_APPOINTMENTS'
    assert _match_deterministic_rules("open reports") == 'OPEN_REPORTS'

def test_action_intents(app_ctx):
    res = process_voice_assistant_command("perform complete dna analysis", current_page="/dashboard/", language="en")
    assert res['intent'] == 'RUN_COMPLETE_ANALYSIS'
    assert res['action'] == 'NAVIGATE'
    assert res['navigate_url'] == '/analysis/complete/'

    res_on_page = process_voice_assistant_command("perform complete dna analysis", current_page="/analysis/complete/", language="en")
    assert res_on_page['intent'] == 'RUN_COMPLETE_ANALYSIS'
    assert res_on_page['action'] == 'RUN_PAGE_ANALYSIS'

def test_confirmation_sensitive_actions(app_ctx):
    res_book = process_voice_assistant_command("book an appointment with Dr. Alexander Wright at Manipal Hospital", language="en")
    assert res_book['intent'] == 'BOOK_APPOINTMENT'
    assert res_book['action'] == 'ASK_CONFIRMATION'
    assert res_book['requires_confirmation'] is True

    res_logout = process_voice_assistant_command("logout of my account", language="en")
    assert res_logout['intent'] == 'LOGOUT'
    assert res_logout['action'] == 'ASK_CONFIRMATION'
    assert res_logout['requires_confirmation'] is True

def test_theme_and_language_intents(app_ctx):
    res_theme = process_voice_assistant_command("switch to dark mode", language="en")
    assert res_theme['intent'] == 'CHANGE_THEME'
    assert res_theme['action'] == 'CHANGE_THEME'
    assert res_theme['theme'] == 'dark'

    res_lang = process_voice_assistant_command("change language to hindi", language="en")
    assert res_lang['intent'] == 'CHANGE_LANGUAGE'
    assert res_lang['action'] == 'CHANGE_LANGUAGE'
    assert res_lang['target_language'] == 'hi'

def test_settings_and_profile_intents(app_ctx):
    res_prof = process_voice_assistant_command("open my profile", language="en")
    assert res_prof['intent'] == 'OPEN_PROFILE'
    assert res_prof['action'] == 'NAVIGATE'
    assert res_prof['navigate_url'] == '/auth/profile'

def test_recommendation_intents(app_ctx):
    res_hosp = process_voice_assistant_command("find a hospital for diabetes in Bangalore", language="en")
    assert res_hosp['intent'] == 'FIND_HOSPITAL'
    assert res_hosp['action'] == 'SHOW_RECOMMENDATION'
    assert "Apollo Hospital" in res_hosp['response'] or "Manipal" in res_hosp['response'] or "Diabetes" in res_hosp['response'] or "Bangalore" in res_hosp['response'] or "Bengaluru" in res_hosp['response']

def test_multilingual_commands(app_ctx):
    for lang in ['en', 'hi', 'kn', 'ta', 'te']:
        res = process_voice_assistant_command("open complete analysis", language=lang)
        assert res['intent'] == 'OPEN_COMPLETE_ANALYSIS'
        assert res['action'] == 'NAVIGATE'
        assert res['navigate_url'] == '/analysis/complete/'


def test_siri_navigation_and_browser_controls(app_ctx):
    # Complete navigation commands
    r_dash = process_voice_assistant_command("Open Dashboard")
    assert r_dash['action'] == 'NAVIGATE'
    assert r_dash['navigate_url'] == '/dashboard/'

    r_clf = process_voice_assistant_command("Open Sequence Classification")
    assert r_clf['action'] == 'NAVIGATE'
    assert r_clf['navigate_url'] == '/analysis/classification/'

    r_dis = process_voice_assistant_command("Take me to DNA Prediction")
    assert r_dis['action'] == 'NAVIGATE'
    assert r_dis['navigate_url'] == '/analysis/disease/'

    r_viz = process_voice_assistant_command("Open Data Visualization")
    assert r_viz['action'] == 'NAVIGATE'
    assert r_viz['navigate_url'] == '/analysis/visualization/'

    r_hist = process_voice_assistant_command("Open Prediction History")
    assert r_hist['action'] == 'NAVIGATE'
    assert r_hist['navigate_url'] == '/history/'

    r_rep = process_voice_assistant_command("Take me to the Reports section")
    assert r_rep['action'] == 'NAVIGATE'
    assert r_rep['navigate_url'] == '/reports/'

    r_back = process_voice_assistant_command("Go back to the previous page")
    assert r_back['intent'] == 'GO_BACK'
    assert r_back['action'] == 'GO_BACK'


def test_siri_file_upload_and_formats(app_ctx):
    r_fmt = process_voice_assistant_command("Show me the supported file formats")
    assert r_fmt['intent'] == 'SHOW_FORMATS'
    assert "FASTA" in r_fmt['response']

    r_up_dash = process_voice_assistant_command("Open DNA Sequence Upload", current_page="/dashboard/")
    assert r_up_dash['intent'] == 'OPEN_UPLOAD'
    assert r_up_dash['action'] == 'NAVIGATE'
    assert "/analysis/sequence/?upload=1" in r_up_dash['navigate_url']

    r_up_page = process_voice_assistant_command("Open the file selection option", current_page="/analysis/classification/")
    assert r_up_page['intent'] == 'OPEN_UPLOAD'
    assert r_up_page['action'] == 'OPEN_FILE_PICKER'

    r_start = process_voice_assistant_command("Start analyzing the uploaded sequence")
    assert r_start['intent'] == 'START_ANALYSIS_ON_PAGE'
    assert r_start['action'] == 'RUN_PAGE_ANALYSIS'


def test_siri_dna_sequence_metrics_calculation(app_ctx):
    sample_seq = "ATGCGATCGATCGATCGATCGATCGATCGATCGATC"
    # Calculate length
    r_len = process_voice_assistant_command("Calculate the sequence length", active_sequence=sample_seq)
    assert r_len['intent'] == 'CALCULATE_METRICS'
    assert "length is 36 base pairs" in r_len['response']

    # Calculate GC content
    r_gc = process_voice_assistant_command("Calculate the GC content", active_sequence=sample_seq)
    assert r_gc['intent'] == 'CALCULATE_METRICS'
    assert "GC content" in r_gc['response']

    # Nucleotide breakdown
    r_comp = process_voice_assistant_command("Show the percentage of A, T, G, and C", active_sequence=sample_seq)
    assert r_comp['intent'] == 'CALCULATE_METRICS'
    assert "Adenine" in r_comp['response'] and "Thymine" in r_comp['response']


def test_siri_classification_real_model(app_ctx):
    sample_seq = "ATGCGTACGTTAGCTAGCTAGCTAGCTAGCTAGCTA"
    r_clf = process_voice_assistant_command("Classify my DNA sequence", active_sequence=sample_seq, current_page="/analysis/classification/")
    assert r_clf['intent'] == 'RUN_CLASSIFICATION'
    assert 'classified as' in r_clf['response']
    assert 'result' in r_clf
    assert any(c in r_clf['result']['predicted_class'] for c in ['CDS', 'Promoter', 'Enhancer', 'Intron', 'ncRNA', 'Terminator'])

    r_expl = process_voice_assistant_command("Explain the classification result")
    assert r_expl['intent'] == 'EXPLAIN_CLASSIFICATION'
    assert 'CDS' in r_expl['response'] or 'Promoter' in r_expl['response']


def test_siri_disease_prediction_real_model(app_ctx):
    sample_seq = "ACTCCTGTGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAACGTGGATGAAGTTGGTGGTGAGGCCCTGGGCAGGCTGCTGGTGGTCTACCCTTGGACCCAGAGGTTCTTTGAGTCCTTTGGGGATCTGTCCACTCCTGATGCTGTTATGGGCAACCCTAAGGTGAAGGCTCATGGCAAGAAAGTGCTCGGTGCCTTTAGTGATGGCCTGGCT"
    r_dis = process_voice_assistant_command("Predict this DNA sequence", active_sequence=sample_seq, current_page="/analysis/disease/")
    assert r_dis['intent'] == 'RUN_DISEASE_PREDICTION'
    assert 'result' in r_dis
    assert r_dis['result']['predicted_category'] in ["Healthy", "Cancer", "Sickle Cell Disease", "Cystic Fibrosis", "Huntington's Disease"]

    r_expl = process_voice_assistant_command("Explain the prediction")
    assert r_expl['intent'] == 'EXPLAIN_PREDICTION'
    assert 'Disease Prediction' in r_expl['response'] or 'Random Forest' in r_expl['response']


def test_siri_visualizations_and_confusion_matrix(app_ctx):
    # Confusion matrix
    r_cm = process_voice_assistant_command("Display the confusion matrix", current_page="/analysis/disease/")
    assert r_cm['intent'] == 'SHOW_CONFUSION_MATRIX'
    assert r_cm['action'] == 'SCROLL_TO_ELEMENT'

    r_cm_nav = process_voice_assistant_command("Display the confusion matrix", current_page="/dashboard/")
    assert r_cm_nav['action'] == 'NAVIGATE'
    assert '/analysis/disease/?focus=confusion' in r_cm_nav['navigate_url']

    # GC chart
    r_gc_chart = process_voice_assistant_command("Show the GC content chart", current_page="/analysis/visualization/")
    assert r_gc_chart['intent'] == 'SHOW_GC_CHART'
    assert r_gc_chart['action'] == 'SCROLL_TO_ELEMENT'

    # Nucleotide chart
    r_nuc_chart = process_voice_assistant_command("Display nucleotide distribution", current_page="/dashboard/")
    assert r_nuc_chart['action'] == 'NAVIGATE'
    assert '/analysis/visualization/?focus=chartNucleotideBar' in r_nuc_chart['navigate_url']


def test_voice_command_api_endpoint_with_null_active_sequence(app_ctx):
    client = app_ctx.test_client()
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['role'] = 'user'

    res = client.post(
        '/api/chatbot/voice-command',
        json={
            'message': 'open similarity analysis',
            'current_page': '/dashboard',
            'language': 'en',
            'conversation': [],
            'active_sequence': None,
            'pending_action': None
        }
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data['intent'] == 'OPEN_SIMILARITY'
    assert data['action'] == 'NAVIGATE'
    assert data['navigate_url'] == '/analysis/similarity/'




