import json
import logging
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Generator, List, Optional

from flask import current_app

logger = logging.getLogger(__name__)

class ChatbotServiceError(RuntimeError):
    """Raised when the local chatbot service cannot answer a request."""


def ensure_ollama_running(base_url: str = "http://127.0.0.1:11434") -> bool:
    """
    Check if the local Ollama daemon is running.
    If not running, attempt to automatically start 'ollama serve' in the background.
    """
    clean_url = (base_url or "http://127.0.0.1:11434").rstrip("/")
    try:
        req = urllib.request.Request(f"{clean_url}/api/version", method="GET")
        with urllib.request.urlopen(req, timeout=1.0) as resp:
            if resp.status == 200:
                return True
    except Exception:
        pass

    # Find ollama binary
    ollama_path = shutil.which("ollama")
    if not ollama_path:
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidate = os.path.join(local_app, "Programs", "Ollama", "ollama.exe")
        if os.path.exists(candidate):
            ollama_path = candidate

    if not ollama_path:
        logger.warning("Ollama executable not found in PATH or standard directories.")
        return False

    try:
        logger.info("Attempting to auto-start Ollama daemon (%s serve)...", ollama_path)
        creationflags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW
        subprocess.Popen(
            [ollama_path, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creationflags
        )
        for _ in range(12):
            time.sleep(0.5)
            try:
                req = urllib.request.Request(f"{clean_url}/api/version", method="GET")
                with urllib.request.urlopen(req, timeout=1.0) as resp:
                    if resp.status == 200:
                        logger.info("Ollama daemon successfully started and listening on %s.", clean_url)
                        return True
            except Exception:
                pass
    except Exception as exc:
        logger.warning("Failed to auto-start Ollama process: %s", exc)

    return False


FALLBACK_KNOWLEDGE_BASE = {
    'en': {
        'dna': (
            "**DNA (Deoxyribonucleic acid)** is the hereditary material in humans and almost all living organisms. "
            "It consists of two strands wrapped in a double helix made of four nucleotide bases: "
            "Adenine (A) pairs with Thymine (T), and Guanine (G) pairs with Cytosine (C). "
            "The precise sequence of these base pairs directs all cellular functions, reproduction, and protein synthesis."
        ),
        'mutation': (
            "A **genetic mutation** is an alteration in the nucleotide sequence of the genome. "
            "Mutations range from single-nucleotide point substitutions (missense, nonsense, silent) to insertions and deletions (indels). "
            "While many mutations are benign polymorphisms, pathogenic variants can disrupt essential protein folding and lead to diseases or cancer."
        ),
        'gc': (
            "**GC Content** is the percentage of nitrogenous bases in a DNA molecule that are Guanine (G) or Cytosine (C). "
            "Because G-C pairs are bonded by three hydrogen bonds (compared to two in A-T pairs), sequences with higher GC content "
            "exhibit significantly higher thermal and structural stability."
        ),
        'classification': (
            "In **DNA sequence classification**, machine learning algorithms analyze bio-kmer frequency vectors to classify genomic sequences "
            "into biological categories: Coding Sequences (CDS), Enhancers, Introns, non-coding RNA (ncRNA), Promoters, and Terminators."
        ),
        'disease': (
            "**Genomic disease risk prediction** uses machine learning models trained on curated clinical databases (such as ClinVar / NCBI) "
            "to calculate susceptibility risks for hereditary disorders including Cystic Fibrosis, Sickle Cell Disease, Huntington's Disease, and familial cancers."
        ),
        'diet': (
            "A nutritionally sound diet supporting genomic and metabolic health includes polyphenol-rich fruits, cruciferous vegetables, "
            "omega-3 rich seeds and fish, and complex whole grains. You can generate a tailored nutrition plan in the **Health Guidance** section."
        ),
        'default': (
            "Hello! I am the **DNAura Health & Genomic AI Assistant**. I can help you with DNA sequence analysis, mutation detection, "
            "functional region classification, genomic disease risk prediction, diet planning, and locating specialized cancer hospitals. "
            "What would you like to explore?"
        )
    },
    'hi': {
        'dna': "डीएनए (Deoxyribonucleic Acid) सभी जीवों में पाया जाने वाला आनुवंशिक पदार्थ है जो जीवन के विकास, वृद्धि और कार्यों के लिए आवश्यक निर्देश प्रदान करता है।",
        'mutation': "उत्परिवर्तन (Mutation) डीएनए अनुक्रम में होने वाला स्थायी परिवर्तन है, जो प्रोटीन संरचना और आनुवंशिक रोगों को प्रभावित कर सकता है।",
        'default': "नमस्ते! मैं डीएनएउरा एआई सहायक हूँ। मैं डीएनए विश्लेषण, उत्परिवर्तन, स्वास्थ्य मार्गदर्शन और अस्पताल खोजने में आपकी सहायता कर सकता हूँ।"
    },
    'kn': {
        'dna': "ಡಿಎನ್‌ಎ (Deoxyribonucleic Acid) ಎಲ್ಲಾ ಜೀವಿಗಳಲ್ಲಿರುವ ಅನುವಂಶಿಕ ಅಂಶವಾಗಿದ್ದು, ಜೈವಿಕ ಕಾರ್ಯಗಳಿಗೆ ಅಗತ್ಯವಾದ ಮಾಹಿತಿಯನ್ನು ಒದಗಿಸುತ್ತದೆ.",
        'mutation': "ರೂಪಾಂತರ (Mutation) ಎಂಬುದು ಡಿಎನ್‌ಎ ಅನುಕ್ರಮದಲ್ಲಿ ಉಂಟಾಗುವ ಶಾಶ್ವತ ಬದಲಾವಣೆಯಾಗಿದೆ.",
        'default': "ನಮಸ್ಕಾರ! ನಾನು ಡಿಎನ್ಎಯುರಾ ಎಐ ಸಹಾಯಕ. ಡಿಎನ್‌ಎ ವಿಶ್ಲೇಷಣೆ, ರೂಪಾಂತರ ಪತ್ತೆ ಮತ್ತು ಆಸ್ಪತ್ರೆಗಳ ಮಾಹಿತಿಗಾಗಿ ನಾನು ನಿಮಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."
    },
    'te': {
        'dna': "డీఎన్‌ఏ (DNA) అన్ని జీవులలోని జన్యు సమాచారాన్ని మోసే ప్రాథమిక జీవ అణువు.",
        'mutation': "మ్యుటేషన్ అనేది డీఎన్‌ఏ శ్రేణిలో సంభవించే శాశ్వత మార్పు.",
        'default': "నమస్కారం! నేను DNAura AI సహాయకుడిని. జన్యు విశ్లేషణ మరియు ఆరోగ్య మార్గదర్శకత్వం కోసం నేను మీకు సహాయం చేయగలను."
    },
    'ta': {
        'dna': "டி.என்.ஏ (DNA) என்பது அனைத்து உயிரினங்களின் மரபணு தகவல்களை உள்ளடக்கிய முதன்மை மூலக்கூறாகும்.",
        'mutation': "மரபணு மாற்றம் (Mutation) என்பது டி.என்.ஏ தொடரில் ஏற்படும் நிரந்தர மாற்றமாகும்.",
        'default': "வணக்கம்! நான் DNAura AI உதவியாளர். மரபணு பகுப்பாய்வு மற்றும் சுகாதார வழிகாட்டலுக்கு உதவ நான் தயாராக உள்ளேன்."
    }
}


def get_genomic_fallback_answer(query: str, language: str = "en") -> str:
    """Generate an informative, accurate fallback response when the LLM service is offline or warming up."""
    q = (query or "").lower().strip()
    lang_kb = FALLBACK_KNOWLEDGE_BASE.get(language, FALLBACK_KNOWLEDGE_BASE['en'])
    en_kb = FALLBACK_KNOWLEDGE_BASE['en']

    if any(k in q for k in ["dna", "deoxyribonucleic", "genetic code", "double helix", "वाट इस डीएनए"]):
        return lang_kb.get('dna', en_kb['dna'])
    elif any(k in q for k in ["mutation", "variant", "snp", "alteration", "उत्परिवर्तन", "ರೂಪಾಂತರ"]):
        return lang_kb.get('mutation', en_kb['mutation'])
    elif any(k in q for k in ["gc", "gc content", "ratio", "base pair"]):
        return lang_kb.get('gc', en_kb['gc'])
    elif any(k in q for k in ["classif", "cds", "promoter", "intron", "kmer"]):
        return lang_kb.get('classification', en_kb['classification'])
    elif any(k in q for k in ["disease", "cancer", "risk", "sickle", "cystic", "huntington"]):
        return lang_kb.get('disease', en_kb['disease'])
    elif any(k in q for k in ["diet", "food", "nutrition", "meal", "डाइट"]):
        return lang_kb.get('diet', en_kb['diet'])
    else:
        return lang_kb.get('default', en_kb['default'])



def _build_ollama_messages(
    message: str,
    language: str,
    conversation: List[Dict[str, str]] | None = None,
) -> List[Dict[str, str]]:
    lang_map = {'en': 'English', 'hi': 'Hindi', 'kn': 'Kannada', 'te': 'Telugu', 'ta': 'Tamil'}
    full_lang = lang_map.get(language, 'English')
    
    system_prompt = (
        "You are DNAura Health & DNA Assistant. Answer questions clearly, accurately, "
        "and concisely. Help users understand DNA, mutations, health, diet, and wellness. "
        "Keep answers crisp and direct unless the user asks for deep detail. "
        "Never provide a clinical medical diagnosis; recommend a qualified professional when appropriate. "
        f"CRITICAL REQUIREMENT: The user has selected the language: {full_lang}. "
        f"You MUST write your entire response strictly in {full_lang} (using {full_lang} script). "
        f"Do not respond in English when {full_lang} is selected."
    )
    messages = [{"role": "system", "content": system_prompt}]
    if conversation:
        # Keep only the last 4 turns to avoid token bloat
        for item in conversation[-4:]:
            if (
                item.get("role") in {"user", "assistant"}
                and isinstance(item.get("content"), str)
                and item["content"].strip()
            ):
                messages.append({"role": item["role"], "content": item["content"].strip()})
    messages.append({"role": "user", "content": message.strip()})
    return messages


def stream_chatbot_tokens(
    user_message: str,
    language: str = "en",
    conversation: List[Dict[str, str]] | None = None,
) -> Generator[str, None, None]:
    """
    Stream tokens in real-time from the local Ollama LLM.
    Allows frontend to render progressively with sub-second time-to-first-token.
    """
    message = user_message.strip()
    if not message:
        raise ChatbotServiceError("Message cannot be empty.")

    model = current_app.config.get("OLLAMA_MODEL", "llama3.2")
    base_url = current_app.config.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    ensure_ollama_running(base_url)
    messages = _build_ollama_messages(message, language, conversation)

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": True,
        "keep_alive": "24h",
        "options": {
            "num_predict": 250,
            "temperature": 0.3,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{base_url}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    token_count = 0
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            for line in response:
                if not line:
                    continue
                try:
                    chunk = json.loads(line.decode("utf-8"))
                    content = chunk.get("message", {}).get("content", "")
                    if content:
                        token_count += 1
                        yield content
                except json.JSONDecodeError:
                    continue
    except urllib.error.HTTPError as exc:
        if exc.code == 404 and not model.endswith(":latest"):
            # Try fallback to model:latest
            fallback_payload = json.dumps({
                "model": f"{model}:latest",
                "messages": messages,
                "stream": True,
                "keep_alive": "24h",
                "options": {
                    "num_predict": 250,
                    "temperature": 0.3,
                },
            }).encode("utf-8")
            fallback_req = urllib.request.Request(
                f"{base_url}/api/chat",
                data=fallback_payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(fallback_req, timeout=90) as fallback_resp:
                    for line in fallback_resp:
                        if not line:
                            continue
                        chunk = json.loads(line.decode("utf-8"))
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            token_count += 1
                            yield content
                return
            except Exception:
                pass
        if token_count == 0:
            for word in get_genomic_fallback_answer(message, language).split(" "):
                yield word + " "
            return
        raise ChatbotServiceError(f"Model error or '{model}' not found in Ollama.") from exc
    except Exception as exc:
        logger.warning("Error streaming chatbot tokens: %s", exc)
        if token_count == 0:
            for word in get_genomic_fallback_answer(message, language).split(" "):
                yield word + " "
            return
        raise ChatbotServiceError(f"Streaming error: {exc}") from exc


def get_chatbot_response(
    user_message: str,
    current_page: str = "",
    language: str = "en",
    conversation: List[Dict[str, str]] | None = None,
) -> Dict[str, Any]:
    """Generate a complete response from the local Ollama model."""
    message = user_message.strip()
    if not message:
        raise ChatbotServiceError("Message cannot be empty.")

    model = current_app.config.get("OLLAMA_MODEL", "llama3.2")
    base_url = current_app.config.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    ensure_ollama_running(base_url)

    try:
        response_text = _call_ollama(
            message,
            language,
            conversation or [],
            model,
            base_url,
        )
    except TimeoutError as exc:
        logger.warning("Ollama connection timed out: %s", exc)
        return {
            "response": get_genomic_fallback_answer(message, language),
            "language": language,
            "intent": "CHATBOT_QUERY",
        }
    except urllib.error.HTTPError as exc:
        logger.warning("Ollama returned HTTP status %s", exc.code)
        if exc.code == 404:
            if not model.endswith(":latest"):
                try:
                    response_text = _call_ollama(
                        message,
                        language,
                        conversation or [],
                        f"{model}:latest",
                        base_url,
                    )
                    return {"response": response_text, "language": language}
                except Exception:
                    pass
            return {
                "response": get_genomic_fallback_answer(message, language),
                "language": language,
                "intent": "CHATBOT_QUERY",
            }
        return {
            "response": get_genomic_fallback_answer(message, language),
            "language": language,
            "intent": "CHATBOT_QUERY",
        }
    except urllib.error.URLError as exc:
        logger.warning("Ollama connection failed (%s), returning intelligent fallback", exc)
        return {
            "response": get_genomic_fallback_answer(message, language),
            "language": language,
            "intent": "CHATBOT_QUERY",
        }
    except json.JSONDecodeError as exc:
        logger.warning("Ollama returned invalid JSON")
        return {
            "response": get_genomic_fallback_answer(message, language),
            "language": language,
            "intent": "CHATBOT_QUERY",
        }

    return {
        "response": response_text,
        "language": language,
        "intent": "CHATBOT_QUERY",
    }


def _call_ollama(
    message: str,
    language: str,
    conversation: List[Dict[str, str]],
    model: str,
    base_url: str,
) -> str:
    messages = _build_ollama_messages(message, language, conversation)

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
        "keep_alive": "24h",
        "options": {
            "num_predict": 250,
            "temperature": 0.3,
        },
    }).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))

    response_text = result.get("message", {}).get("content", "").strip()
    if not response_text:
        raise ChatbotServiceError("The local chatbot returned an empty response.")
    return response_text
