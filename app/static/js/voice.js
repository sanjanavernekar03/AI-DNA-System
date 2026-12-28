/**
 * DNAura Multilingual Voice Assistant Engine
 * Siri & Zomato Style Conversational Voice Controller
 * 
 * Capabilities:
 * - Instant activation with live visual feedback & animated soundwave
 * - Continuous Speech Recognition with Smart Silence Detection
 * - Multi-turn conversational context & follow-up memory
 * - Intelligent response generation connected to local AI backend
 * - Natural Text-to-Speech with sentence chunking & keep-alive
 * - Real-time text display of recognized speech and assistant response
 * - End-to-end task execution across analysis pipelines (?autorun=1)
 * - Safe action confirmations and complete resource cleanup
 */

window.VoiceAssistant = {
    speechRecognition: null,
    speechSynth: typeof window !== 'undefined' ? window.speechSynthesis : null,
    isListening: false,
    isSpeaking: false,
    isProcessingCommand: false,
    autoSpeakEnabled: true,
    pendingAction: null,
    userCoords: null,

    // Multi-turn conversational memory (keeps context for follow-up questions)
    conversationHistory: [],

    // Timing and watchdogs
    silenceTimer: null,
    initialSilenceTimer: null,
    autoHideTimer: null,
    keepAliveInterval: null,
    voicesCache: [],
    finalTranscript: '',

    // Language BCP47 Mapping
    langCodes: {
        'en': 'en-US',
        'hi': 'hi-IN',
        'kn': 'kn-IN',
        'te': 'te-IN',
        'ta': 'ta-IN'
    },

    // -------------------------------------------------------------
    // INITIALIZATION & VOICE PRE-WARMING
    // -------------------------------------------------------------

    init: function() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            console.warn("Web Speech Recognition API is not supported in this browser.");
        }

        // Pre-warm and cache speech synthesis voices
        this.loadVoices();
        if (typeof window !== 'undefined' && window.speechSynthesis) {
            window.speechSynthesis.onvoiceschanged = () => {
                this.loadVoices();
            };
        }

        // Get user location for GPS-based hospital requests if available
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                (pos) => {
                    this.userCoords = { lat: pos.coords.latitude, lng: pos.coords.longitude };
                },
                () => {},
                { timeout: 5000 }
            );
        }

        // Clean up any legacy or duplicate elements
        const oldOverlay = document.getElementById('voiceAssistantOverlay');
        if (oldOverlay) oldOverlay.remove();
        const oldToast = document.getElementById('voiceTranscriptContainer');
        if (oldToast) oldToast.remove();

        // Check for cross-page task execution (autorun from voice assistant)
        if (typeof window !== 'undefined' && window.location.search) {
            const params = new URLSearchParams(window.location.search);
            if (params.get('upload')) {
                setTimeout(() => {
                    const fileInput = document.querySelector('input[type="file"][name="dna_file"]') || document.querySelector('input[type="file"]');
                    if (fileInput) fileInput.click();
                }, 800);
            }
            if (params.get('focus')) {
                setTimeout(() => {
                    const focusTarget = params.get('focus');
                    let targetEl = null;
                    if (focusTarget === 'chartGCvsAT') targetEl = document.getElementById('chartGCvsAT');
                    else if (focusTarget === 'chartNucleotideBar') targetEl = document.getElementById('chartNucleotideBar');
                    else if (focusTarget === 'confusion') targetEl = document.querySelector('.table-custom');
                    else if (focusTarget === 'metrics') targetEl = document.querySelector('.font-mono') || document.querySelector('.table-custom');
                    if (targetEl) {
                        targetEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
                        targetEl.classList.add('highlight-element-pulse');
                        setTimeout(() => targetEl.classList.remove('highlight-element-pulse'), 3000);
                    }
                }, 800);
            }
            if (params.get('autorun')) {
                this.handleAutoRunTask();
            }
        }
    },

    loadVoices: function() {
        if (typeof window !== 'undefined' && window.speechSynthesis) {
            this.speechSynth = window.speechSynthesis;
            this.voicesCache = window.speechSynthesis.getVoices() || [];
        }
    },

    getBestVoice: function(lang) {
        if (!this.voicesCache || this.voicesCache.length === 0) {
            this.loadVoices();
        }
        const currentLang = (lang || this.getCurrentLanguage() || 'en').toLowerCase();
        const bcp47 = (this.langCodes[currentLang] || 'en-US').toLowerCase();
        const voices = this.voicesCache;
        if (!voices || voices.length === 0) return null;

        // 1. High-quality / Natural / Neural voices prioritized for English
        const qualityKeywords = ['natural', 'online', 'aria', 'jenny', 'guy', 'google us', 'neural', 'indian', 'india', 'en-in'];
        if (currentLang === 'en') {
            for (const kw of qualityKeywords) {
                const matchedQuality = voices.find(v => (v.name && v.name.toLowerCase().includes(kw)) && v.lang && v.lang.toLowerCase().startsWith('en'));
                if (matchedQuality) return matchedQuality;
            }
        }

        // 2. Exact BCP47 match (e.g. kn-IN, hi-IN, en-US)
        let matched = voices.find(v => v.lang && v.lang.toLowerCase() === bcp47);
        if (matched) return matched;

        // 3. Language prefix match (e.g. kn, hi, te, ta)
        matched = voices.find(v => v.lang && v.lang.toLowerCase().startsWith(currentLang));
        if (matched) return matched;

        // 4. Name match for language
        const nameMap = {
            'kn': ['kannada', 'ಕನ್ನಡ', 'kn-in', 'sapna', 'gagan'],
            'hi': ['hindi', 'हिन्दी', 'hi-in', 'kalpana', 'hemant', 'geeta', 'swara', 'madhur'],
            'ta': ['tamil', 'தமிழ்', 'ta-in', 'valluvar', 'pallavi'],
            'te': ['telugu', 'తెలుగు', 'te-in', 'chitra', 'mohan', 'shruti'],
            'en': ['natural', 'online', 'aria', 'jenny', 'guy', 'google us', 'india', 'indian', 'en-in', 'zira', 'david']
        };
        const keywords = nameMap[currentLang] || [];
        for (const kw of keywords) {
            matched = voices.find(v => (v.name && v.name.toLowerCase().includes(kw)) || (v.lang && v.lang.toLowerCase().includes(kw)));
            if (matched) return matched;
        }

        // 5. For non-English languages, never force an English voice, return null so browser synthesizes native regional script
        if (currentLang !== 'en') {
            return null;
        }

        // 6. English default voice
        return voices.find(v => v.lang && v.lang.toLowerCase().startsWith('en')) || voices.find(v => v.default) || voices[0] || null;
    },

    getCurrentLanguage: function() {
        if (window.LanguageManager && typeof window.LanguageManager.getLanguage === 'function') {
            const l = window.LanguageManager.getLanguage();
            if (l) return l;
        }
        try {
            const stored = localStorage.getItem("genomix_language_preference");
            if (stored) return stored;
        } catch (e) {}
        return 'en';
    },

    getActivePageSequence: function() {
        const selectors = [
            '#sequence_input',
            '#smp_seq_input',
            '#qry_seq_input',
            'textarea[name="sequence"]',
            'textarea[name="sample_sequence"]',
            'input[name="sequence"]'
        ];
        for (const sel of selectors) {
            const el = document.querySelector(sel);
            if (el && el.value && el.value.trim().length > 0) {
                return el.value.trim();
            }
        }
        return null;
    },

    playActivationChime: function() {
        try {
            const AudioContext = window.AudioContext || window.webkitAudioContext;
            if (!AudioContext) return;
            const ctx = new AudioContext();
            const now = ctx.currentTime;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(587.33, now); // D5
            osc.frequency.exponentialRampToValueAtTime(880.00, now + 0.12); // A5
            gain.gain.setValueAtTime(0.08, now);
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now);
            osc.stop(now + 0.25);
        } catch (e) {}
    },

    // -------------------------------------------------------------
    // SIRI & ZOMATO DYNAMIC CAPSULE COMPONENT
    // -------------------------------------------------------------

    getOrCreateCapsule: function() {
        let capsule = document.getElementById('voice-siri-capsule');
        if (!capsule) {
            capsule = document.createElement('div');
            capsule.id = 'voice-siri-capsule';
            capsule.className = 'voice-siri-capsule d-none';
            capsule.setAttribute('role', 'region');
            capsule.setAttribute('aria-live', 'polite');
            capsule.innerHTML = `
                <div class="voice-siri-card shadow-lg">
                    <div class="voice-siri-header">
                        <div class="d-flex align-items-center gap-2">
                            <div class="siri-soundwave" id="siri-soundwave-anim">
                                <span></span><span></span><span></span><span></span><span></span>
                            </div>
                            <span class="voice-siri-state fw-semibold" id="voice-siri-state">Listening...</span>
                        </div>
                        <button type="button" class="btn-close btn-close-sm" id="voice-siri-close-btn" aria-label="Close" title="Close Voice Assistant"></button>
                    </div>
                    <div class="voice-siri-body">
                        <div class="voice-siri-user-row d-none" id="voice-siri-user-row">
                            <span class="badge bg-light text-dark me-1 border">You</span>
                            <span class="voice-siri-user-text" id="voice-siri-user-text"></span>
                        </div>
                        <div class="voice-siri-response-row d-none" id="voice-siri-response-row">
                            <div class="voice-siri-response-text" id="voice-siri-response-text"></div>
                        </div>
                        <div class="voice-siri-error-row d-none text-danger small mt-1" id="voice-siri-error-row"></div>
                    </div>
                    <div class="voice-siri-footer text-muted small d-none" id="voice-siri-footer">
                        <i class="bi bi-mic me-1"></i>Tap microphone to ask a follow-up question
                    </div>
                </div>
            `;
            document.body.appendChild(capsule);

            const closeBtn = document.getElementById('voice-siri-close-btn');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => {
                    this.closeCapsule();
                });
            }
        }
        return capsule;
    },

    showCapsule: function(opts) {
        const capsule = this.getOrCreateCapsule();
        if (this.autoHideTimer) {
            clearTimeout(this.autoHideTimer);
            this.autoHideTimer = null;
        }

        const stateEl = document.getElementById('voice-siri-state');
        const userRow = document.getElementById('voice-siri-user-row');
        const userText = document.getElementById('voice-siri-user-text');
        const respRow = document.getElementById('voice-siri-response-row');
        const respText = document.getElementById('voice-siri-response-text');
        const errorRow = document.getElementById('voice-siri-error-row');
        const footerEl = document.getElementById('voice-siri-footer');
        const soundwave = document.getElementById('siri-soundwave-anim');

        if (stateEl && opts.state) stateEl.textContent = opts.state;

        if (userRow && userText) {
            if (opts.userText) {
                userText.textContent = `"${opts.userText}"`;
                userRow.classList.remove('d-none');
            } else {
                userRow.classList.add('d-none');
            }
        }

        if (respRow && respText) {
            if (opts.responseText) {
                respText.innerHTML = opts.responseText;
                respRow.classList.remove('d-none');
            } else {
                respRow.classList.add('d-none');
            }
        }

        if (errorRow) {
            if (opts.errorText) {
                errorRow.innerHTML = opts.errorText;
                errorRow.classList.remove('d-none');
            } else {
                errorRow.classList.add('d-none');
            }
        }

        if (footerEl) {
            if (opts.showFooter) {
                footerEl.classList.remove('d-none');
            } else {
                footerEl.classList.add('d-none');
            }
        }

        if (soundwave) {
            if (opts.activeSoundwave) {
                soundwave.classList.remove('d-none');
            } else {
                soundwave.classList.add('d-none');
            }
        }

        capsule.classList.remove('d-none');
    },

    closeCapsule: function() {
        if (this.autoHideTimer) {
            clearTimeout(this.autoHideTimer);
            this.autoHideTimer = null;
        }
        if (this.silenceTimer) {
            clearTimeout(this.silenceTimer);
            this.silenceTimer = null;
        }
        if (this.initialSilenceTimer) {
            clearTimeout(this.initialSilenceTimer);
            this.initialSilenceTimer = null;
        }
        this.stopListening();
        this.stopSpeaking();
        this.isProcessingCommand = false;
        this.updateVoiceStatusUI('idle', 'Voice Assistant');

        const capsule = document.getElementById('voice-siri-capsule');
        if (capsule) {
            capsule.classList.add('d-none');
        }
    },

    // -------------------------------------------------------------
    // TEXT-TO-SPEECH WITH FLUENT CHUNKING & HEARTBEAT
    // -------------------------------------------------------------

    splitIntoFluentChunks: function(rawText) {
        if (!rawText) return [];
        let clean = String(rawText)
            .replace(/<[^>]*>/g, ' ')
            .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
            .replace(/https?:\/\/\S+/g, '')
            .replace(/[\*_#`~]/g, '')
            .replace(/\s+/g, ' ')
            .trim();

        if (!clean) return [];

        const rawSentences = clean.match(/[^.!?\n|;]+[.!?\n|;]+|[^.!?\n|;]+$/g) || [clean];
        const chunks = [];
        let currentChunk = "";

        for (let i = 0; i < rawSentences.length; i++) {
            const s = rawSentences[i].trim();
            if (!s) continue;

            if (s.length > 160) {
                const subParts = s.split(/(?<=[,،:–—])\s+/);
                for (let j = 0; j < subParts.length; j++) {
                    const sp = subParts[j].trim();
                    if (!sp) continue;
                    if ((currentChunk + " " + sp).trim().length > 160) {
                        if (currentChunk.trim()) chunks.push(currentChunk.trim());
                        currentChunk = sp;
                    } else {
                        currentChunk = (currentChunk + " " + sp).trim();
                    }
                }
            } else {
                if ((currentChunk + " " + s).trim().length > 160) {
                    if (currentChunk.trim()) chunks.push(currentChunk.trim());
                    currentChunk = s;
                } else {
                    currentChunk = (currentChunk + " " + s).trim();
                }
            }
        }

        if (currentChunk.trim()) {
            chunks.push(currentChunk.trim());
        }

        return chunks.length > 0 ? chunks : [clean];
    },

    speak: function(text, lang) {
        this.speakWithCallback(text, lang, null);
    },

    speakWithCallback: function(text, lang, onEndCallback) {
        if (!this.speechSynth || !text) {
            this.isSpeaking = false;
            if (onEndCallback) onEndCallback();
            return;
        }

        // Stop any running utterance immediately before starting new one
        this.stopSpeaking();
        if (this.speechSynth.paused) {
            try { this.speechSynth.resume(); } catch (e) {}
        }

        const currentLang = (lang || this.getCurrentLanguage() || 'en').toLowerCase();
        const bcp47 = this.langCodes[currentLang] || 'en-US';
        const matchedVoice = this.getBestVoice(currentLang);
        const chunks = this.splitIntoFluentChunks(text);

        if (!chunks || chunks.length === 0) {
            this.isSpeaking = false;
            if (onEndCallback) onEndCallback();
            return;
        }

        this.isSpeaking = true;
        let chunkIndex = 0;
        let isDone = false;

        const notifyDone = () => {
            if (isDone) return;
            isDone = true;
            this.isSpeaking = false;
            clearInterval(this.keepAliveInterval);
            if (safetyTimer) clearTimeout(safetyTimer);
            if (onEndCallback) {
                try { onEndCallback(); } catch(e) { console.warn("TTS onEnd error:", e); }
            }
        };

        // Watchdog timer: estimated reading time + safety margin (max 25 seconds)
        const totalChars = chunks.join(' ').length;
        const maxWaitMs = Math.min(25000, Math.max(2500, totalChars * 80));
        const safetyTimer = setTimeout(notifyDone, maxWaitMs);

        // Chrome keep-alive heartbeat to prevent silent pauses on longer passages
        clearInterval(this.keepAliveInterval);
        this.keepAliveInterval = setInterval(() => {
            if (this.speechSynth && this.speechSynth.speaking) {
                this.speechSynth.pause();
                this.speechSynth.resume();
            } else {
                clearInterval(this.keepAliveInterval);
            }
        }, 6000);

        const speakNextChunk = () => {
            if (!this.isSpeaking || isDone) return;

            if (chunkIndex >= chunks.length) {
                notifyDone();
                return;
            }

            const chunkText = chunks[chunkIndex].trim();
            chunkIndex++;

            if (!chunkText) {
                speakNextChunk();
                return;
            }

            const utterance = new SpeechSynthesisUtterance(chunkText);
            utterance.lang = bcp47;
            utterance.rate = 1.05;
            utterance.pitch = 1.0;
            if (matchedVoice) {
                utterance.voice = matchedVoice;
            }

            utterance.onend = () => {
                speakNextChunk();
            };

            utterance.onerror = (e) => {
                if (e.error === 'canceled' || e.error === 'interrupted') {
                    notifyDone();
                    return;
                }
                speakNextChunk();
            };

            try {
                this.speechSynth.speak(utterance);
            } catch (err) {
                console.warn("Speech synthesis invoke error:", err);
                notifyDone();
            }
        };

        // Kick off immediate playback
        speakNextChunk();
    },

    stopSpeaking: function() {
        this.isSpeaking = false;
        clearInterval(this.keepAliveInterval);
        if (this.speechSynth) {
            try {
                this.speechSynth.cancel();
                if (this.speechSynth.paused) {
                    this.speechSynth.resume();
                }
            } catch (e) {}
        }
    },

    stopListening: function() {
        if (this.silenceTimer) {
            clearTimeout(this.silenceTimer);
            this.silenceTimer = null;
        }
        if (this.initialSilenceTimer) {
            clearTimeout(this.initialSilenceTimer);
            this.initialSilenceTimer = null;
        }
        if (this.speechRecognition && this.isListening) {
            try { this.speechRecognition.stop(); } catch(e) {}
            this.isListening = false;
        }
    },

    // -------------------------------------------------------------
    // DEDICATED LIGHTWEIGHT LISTENER (Used by Chatbot & Guidance)
    // -------------------------------------------------------------
    startListening: function(lang, onTranscript, onError, onEnd) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            if (onError) onError("Voice recognition is not supported in this browser. Please use Chrome or Edge.");
            return;
        }

        this.stopSpeaking();
        if (this.speechRecognition) {
            try {
                this.speechRecognition.onstart = null;
                this.speechRecognition.onresult = null;
                this.speechRecognition.onerror = null;
                this.speechRecognition.onend = null;
                this.speechRecognition.abort();
            } catch (e) {}
            this.speechRecognition = null;
        }

        const targetLang = (lang || this.getCurrentLanguage() || 'en').toLowerCase();
        const bcp47 = this.langCodes[targetLang] || 'en-US';

        try {
            const rec = new SpeechRecognition();
            this.speechRecognition = rec;
            rec.lang = bcp47;
            rec.continuous = false;
            rec.interimResults = false;
            rec.maxAlternatives = 1;

            let captured = "";

            rec.onstart = () => {
                this.isListening = true;
            };

            rec.onresult = (ev) => {
                if (ev.results && ev.results[0] && ev.results[0][0]) {
                    captured = ev.results[0][0].transcript;
                }
            };

            rec.onerror = (ev) => {
                this.isListening = false;
                if (onError) onError(ev.error || "Speech error");
            };

            rec.onend = () => {
                this.isListening = false;
                if (captured && onTranscript) {
                    onTranscript(captured.trim());
                }
                if (onEnd) onEnd();
            };

            rec.start();
        } catch (err) {
            this.isListening = false;
            if (onError) onError(err.message || String(err));
            if (onEnd) onEnd();
        }
    },

    // -------------------------------------------------------------
    // UNIFIED VOICE CONTROL & CONVERSATION DISPATCHER
    // -------------------------------------------------------------

    triggerVoiceCommand: function(statusCallback) {
        const updateStatus = (state, label) => {
            if (statusCallback) statusCallback(state, label);
            this.updateVoiceStatusUI(state, label);
        };

        // 1. If currently listening, tapping again immediately stops and submits whatever was captured
        if (this.isListening) {
            this.stopListening();
            const captured = (this.finalTranscript || '').trim();
            if (captured.length > 0) {
                this.handleSpeechCompleted(captured, this.getCurrentLanguage(), updateStatus);
            } else {
                this.closeCapsule();
            }
            return;
        }

        // 2. If currently speaking a response (barge-in), tapping immediately interrupts speech and starts listening for next question
        if (this.isSpeaking) {
            this.stopSpeaking();
            this.finalTranscript = '';
            this.startListeningSession(this.getCurrentLanguage(), updateStatus);
            return;
        }

        // 3. If currently processing an API command, ignore rapid double clicks
        if (this.isProcessingCommand) return;

        // 4. Fresh click activation:
        const lang = this.getCurrentLanguage();
        this.finalTranscript = '';
        this.playActivationChime();

        const greetings = {
            'en': 'How can I help you?',
            'hi': 'मैं आपकी क्या मदद कर सकता हूँ?',
            'kn': 'ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?',
            'ta': 'நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?',
            'te': 'నేను మీకు ఎలా సహాయపడగలను?'
        };
        const greetingText = greetings[lang] || greetings['en'];

        // Show Siri capsule immediately:
        this.showCapsule({
            state: 'Listening...',
            userText: '',
            responseText: `<span class="fw-semibold text-primary"><i class="bi bi-mic-fill me-1"></i>${greetingText} Listening...</span>`,
            errorText: '',
            activeSoundwave: true,
            showFooter: false
        });
        updateStatus('listening', 'Listening...');

        // Start listening directly in user click gesture handler!
        this.startListeningSession(lang, updateStatus);

        // Speak "How can I help you?" via TTS in parallel
        try {
            if (this.speechSynth) {
                const bcp47 = this.langCodes[lang] || 'en-US';
                const matchedVoice = this.getBestVoice(lang);
                const greetingUtterance = new SpeechSynthesisUtterance(greetingText);
                greetingUtterance.lang = bcp47;
                greetingUtterance.rate = 1.1;
                if (matchedVoice) greetingUtterance.voice = matchedVoice;
                this.speechSynth.speak(greetingUtterance);
            }
        } catch (e) {
            console.warn("Greeting TTS notice:", e);
        }
    },

    startListeningSession: function(lang, updateStatus) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            this.showCapsule({
                state: 'Error',
                errorText: '<i class="bi bi-exclamation-triangle-fill me-1"></i> Voice recognition is not supported in this browser. Please use Chrome or Edge.',
                activeSoundwave: false
            });
            updateStatus('error', 'Voice not supported');
            return;
        }

        // Clean up previous states and speech safely
        this.stopSpeaking();
        if (this.speechRecognition) {
            try {
                this.speechRecognition.onstart = null;
                this.speechRecognition.onresult = null;
                this.speechRecognition.onerror = null;
                this.speechRecognition.onend = null;
                this.speechRecognition.abort();
            } catch(e) {}
            this.speechRecognition = null;
        }
        this.isListening = false;
        this.finalTranscript = '';

        const targetLang = (lang || this.getCurrentLanguage() || 'en').toLowerCase();
        const bcp47 = this.langCodes[targetLang] || 'en-US';

        try {
            const recognition = new SpeechRecognition();
            this.speechRecognition = recognition;
            recognition.lang = bcp47;
            recognition.continuous = true;
            recognition.interimResults = true;
            recognition.maxAlternatives = 1;

            let accumulatedFinal = '';
            let lastResult = '';
            let hasDispatched = false;

            // Show Siri capsule immediately with animated soundwave
            this.showCapsule({
                state: 'Listening...',
                userText: '',
                responseText: '<span class="text-muted"><i class="bi bi-mic me-1"></i>Listening... Say a command or question</span>',
                errorText: '',
                activeSoundwave: true,
                showFooter: false
            });
            updateStatus('listening', 'Listening...');

            recognition.onstart = () => {
                this.isListening = true;
            };

            // Initial silence watchdog: if no speech is heard within 8 seconds, close gracefully
            if (this.initialSilenceTimer) clearTimeout(this.initialSilenceTimer);
            this.initialSilenceTimer = setTimeout(() => {
                if (this.isListening && (!lastResult || !lastResult.trim())) {
                    this.stopListening();
                    this.showCapsule({
                        state: 'Ready',
                        errorText: '<i class="bi bi-info-circle me-1"></i> No speech detected. Tap microphone to speak.',
                        activeSoundwave: false,
                        showFooter: true
                    });
                    updateStatus('idle', 'Voice Assistant');
                    this.autoHideTimer = setTimeout(() => this.closeCapsule(), 3500);
                }
            }, 8000);

            recognition.onresult = (event) => {
                // Speech received, clear initial silence watchdog
                if (this.initialSilenceTimer) {
                    clearTimeout(this.initialSilenceTimer);
                    this.initialSilenceTimer = null;
                }

                let interim = '';
                let finalPiece = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    const text = event.results[i][0].transcript;
                    if (event.results[i].isFinal) {
                        finalPiece += text;
                    } else {
                        interim += text;
                    }
                }

                if (finalPiece) {
                    accumulatedFinal = (accumulatedFinal ? accumulatedFinal + ' ' : '') + finalPiece.trim();
                }

                const currentCombined = (accumulatedFinal + ' ' + interim).trim();
                lastResult = currentCombined || accumulatedFinal || finalPiece || interim;
                this.finalTranscript = lastResult;

                // Ignore assistant's own greeting echo if picked up by microphone
                const lower = lastResult.toLowerCase().trim();
                const echoPhrases = [
                    'how can i help you', 'how can i help', 'can i help you', 'help you',
                    'मैं आपकी क्या मदद कर सकता हूँ', 'मैं आपकी क्या मदद',
                    'ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು', 'ನಾನು ನಿಮಗೆ ಹೇಗೆ',
                    'நான் உங்களுக்கு எவ்வாறு உதவ முடியும்',
                    'నేను మీకు ఎలా సహాయపడగలను'
                ];
                if (echoPhrases.some(p => lower === p.toLowerCase())) {
                    return;
                }

                // Live visual feedback: Display user's words as they speak
                this.showCapsule({
                    state: 'Listening...',
                    userText: lastResult,
                    activeSoundwave: true
                });

                let shortText = lastResult.length > 20 ? "..." + lastResult.substring(lastResult.length - 20) : lastResult;
                updateStatus('listening', shortText);

                // Smart Silence Detection (Siri / Zomato style):
                // Reset silence detector on every word. When user pauses for 1.6s, automatically submit.
                if (this.silenceTimer) clearTimeout(this.silenceTimer);
                if (lastResult.trim().length > 0) {
                    this.silenceTimer = setTimeout(() => {
                        if (this.isListening && !hasDispatched) {
                            hasDispatched = true;
                            this.stopListening();
                            this.handleSpeechCompleted(lastResult.trim(), targetLang, updateStatus);
                        }
                    }, 1600);
                }
            };

            recognition.onerror = (event) => {
                const err = event.error || 'unknown';

                // If no-speech occurs but we already transcribed speech, proceed normally
                if (err === 'no-speech' && lastResult && lastResult.trim().length > 0) {
                    return;
                }

                // In Chrome, 'no-speech' fires on brief silence; do not kill the session prematurely
                if (err === 'no-speech') {
                    return;
                }

                this.isListening = false;
                let userMsg = 'Microphone error. Please try again.';
                if (err === 'not-allowed' || err === 'service-not-allowed') {
                    userMsg = 'Microphone permission blocked. Please allow microphone access in your browser and click Try Again.';
                } else if (err === 'network') {
                    userMsg = 'Speech network error. Please check your internet connection.';
                } else if (err === 'audio-capture') {
                    userMsg = 'Microphone hardware unavailable. Please verify your audio device.';
                }

                this.showCapsule({
                    state: 'Notice',
                    errorText: `<i class="bi bi-exclamation-circle me-1"></i> ${userMsg} <button type="button" class="btn btn-sm btn-outline-primary py-0 px-2 ms-2" onclick="window.VoiceAssistant.triggerVoiceCommand()">Try Again</button>`,
                    activeSoundwave: false,
                    showFooter: true
                });
                updateStatus('error', err === 'not-allowed' ? 'Mic access denied' : 'Speech error');
                this.autoHideTimer = setTimeout(() => this.closeCapsule(), 5000);
            };

            recognition.onend = () => {
                // If recognition ended naturally with captured text that was not yet dispatched, process it
                if (!hasDispatched && lastResult && lastResult.trim().length > 0 && !this.isProcessingCommand) {
                    hasDispatched = true;
                    this.isListening = false;
                    this.handleSpeechCompleted(lastResult.trim(), targetLang, updateStatus);
                } else if (this.isListening && !hasDispatched && !this.isProcessingCommand) {
                    // Chrome ended on silence pause, restart if still within listening session
                    try {
                        recognition.start();
                    } catch (e) {
                        this.isListening = false;
                        updateStatus('idle', 'Voice Assistant');
                    }
                } else {
                    this.isListening = false;
                    if (!this.isProcessingCommand) {
                        updateStatus('idle', 'Voice Assistant');
                    }
                }
            };

            recognition.start();
        } catch (err) {
            console.error("Speech recognition start failed:", err);
            this.isListening = false;
            this.showCapsule({
                state: 'Error',
                errorText: '<i class="bi bi-mic-mute me-1"></i> Failed to initialize microphone. Please check permissions.',
                activeSoundwave: false
            });
            updateStatus('error', 'Mic start error');
            this.autoHideTimer = setTimeout(() => this.closeCapsule(), 3500);
        }
    },

    handleSpeechCompleted: function(transcript, lang, updateStatus) {
        if (!transcript || !transcript.trim()) {
            this.closeCapsule();
            return;
        }

        const cleanTranscript = transcript.trim();
        this.stopListening();
        this.isProcessingCommand = true;

        // Show Understanding state with animated spinner
        this.showCapsule({
            state: 'Understanding...',
            userText: cleanTranscript,
            responseText: '<span class="text-muted"><i class="bi bi-arrow-repeat spin me-2 text-primary"></i>Generating response...</span>',
            activeSoundwave: false,
            showFooter: false
        });
        updateStatus('processing', 'Understanding...');

        this.sendVoiceCommandApi(cleanTranscript, lang, updateStatus);
    },

    sendVoiceCommandApi: function(transcript, lang, updateStatus) {
        const currentPath = window.location.pathname;
        const activeSeq = this.getActivePageSequence() || '';

        fetch("/api/chatbot/voice-command", {
            method: "POST",
            headers: { 
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify({
                message: transcript,
                current_page: currentPath,
                language: lang,
                conversation: this.conversationHistory, // Maintains multi-turn context
                user_location: this.userCoords,
                pending_action: this.pendingAction,
                active_sequence: activeSeq
            })
        })
        .then(async response => {
            if (response.status === 401) {
                const errData = await response.json().catch(() => ({}));
                throw new Error("AUTH_REQUIRED:" + (errData.error || "Please sign in to use the voice assistant."));
            }
            if (!response.ok) {
                const errBody = await response.text().catch(() => "");
                throw new Error(`Server returned status ${response.status}: ${errBody.substring(0, 100)}`);
            }
            return response.json();
        })
        .then(data => {
            this.handleControlledAction(data, transcript, updateStatus);
        })
        .catch(err => {
            this.isProcessingCommand = false;
            console.error("Voice Assistant API Error:", err);

            let errorMsg = 'Could not connect to assistant service. Please try again.';
            let spokenMsg = 'Sorry, I could not connect to the assistant server.';

            if (err.message && err.message.startsWith("AUTH_REQUIRED:")) {
                const msg = err.message.replace("AUTH_REQUIRED:", "");
                errorMsg = `<i class="bi bi-box-arrow-in-right me-1"></i> ${msg} <a href="/auth/login" class="alert-link text-primary fw-semibold ms-1">Sign In</a>`;
                spokenMsg = "Please sign in to access the voice assistant.";
            }

            this.showCapsule({
                state: 'Notice',
                userText: transcript,
                errorText: `<i class="bi bi-exclamation-circle me-1"></i> ${errorMsg}`,
                activeSoundwave: false,
                showFooter: true
            });
            updateStatus('error', 'Service notice');

            this.speak(spokenMsg, lang);
            this.autoHideTimer = setTimeout(() => {
                this.closeCapsule();
            }, 6000);
        });
    },

    handleControlledAction: function(data, userTranscript, updateStatus) {
        const lang = data.language || this.getCurrentLanguage();
        const action = data.action;
        const responseText = data.response || "";

        // Add exchange to conversation history for contextual follow-up questions
        if (userTranscript) {
            this.conversationHistory.push({ role: 'user', content: userTranscript });
            this.conversationHistory.push({ role: 'assistant', content: responseText });
            // Keep sliding window of last 8 turns (4 complete exchanges)
            if (this.conversationHistory.length > 8) {
                this.conversationHistory = this.conversationHistory.slice(-8);
            }
        }

        // Display recognized question and formatted assistant response
        this.showCapsule({
            state: 'Speaking...',
            userText: userTranscript,
            responseText: this.formatVoiceResponseText(responseText),
            errorText: '',
            activeSoundwave: true,
            showFooter: true
        });
        updateStatus('speaking', 'Speaking...');

        // Speak the assistant's voice response aloud
        if (this.autoSpeakEnabled && responseText) {
            this.speakWithCallback(responseText, lang, () => {
                this.isSpeaking = false;
                this.isProcessingCommand = false;

                // When speech completes, update capsule state to Ready with hint to ask next question
                this.showCapsule({
                    state: 'Ready',
                    userText: userTranscript,
                    responseText: this.formatVoiceResponseText(responseText),
                    activeSoundwave: false,
                    showFooter: true
                });
                updateStatus('idle', 'Voice Assistant');

                // Auto-dismiss capsule after 8 seconds of idle if user doesn't ask follow-up
                if (this.autoHideTimer) clearTimeout(this.autoHideTimer);
                this.autoHideTimer = setTimeout(() => {
                    this.closeCapsule();
                }, 8000);
            });
        } else {
            this.isProcessingCommand = false;
            updateStatus('idle', 'Voice Assistant');
            this.autoHideTimer = setTimeout(() => this.closeCapsule(), 7000);
        }

        // 1. PAGE NAVIGATION ACTION (with autorun task parameter if it's a RUN_ action)
        if (action === 'NAVIGATE' && data.navigate_url) {
            if (updateStatus) updateStatus('executing', 'Opening module...');
            this.pendingAction = null;
            
            let finalUrl = data.navigate_url;
            if (data.intent && data.intent.startsWith('RUN_') && !finalUrl.includes('autorun=')) {
                finalUrl += (finalUrl.includes('?') ? '&' : '?') + 'autorun=1';
            }

            setTimeout(() => {
                this.stopSpeaking();
                this.isProcessingCommand = false;
                window.location.href = finalUrl;
            }, 350);
            return;
        }

        // 2. THEME CONTROL ACTION
        if (action === 'CHANGE_THEME' && data.theme) {
            this.pendingAction = null;
            if (window.ThemeManager && window.ThemeManager.setTheme) {
                window.ThemeManager.setTheme(data.theme);
            }
            return;
        }

        // 3. LANGUAGE CONTROL ACTION
        if (action === 'CHANGE_LANGUAGE' && data.target_language) {
            this.pendingAction = null;
            if (window.LanguageManager && window.LanguageManager.setLanguage) {
                window.LanguageManager.setLanguage(data.target_language);
            }
            return;
        }

        // 4. ANALYSIS RUN ACTION ON ACTIVE PAGE
        if (action === 'RUN_PAGE_ANALYSIS') {
            this.pendingAction = null;
            this.handleAutoRunTask();
            return;
        }

        // 5. GO BACK IN HISTORY
        if (action === 'GO_BACK') {
            this.pendingAction = null;
            setTimeout(() => {
                this.isProcessingCommand = false;
                window.history.back();
            }, 1000);
            return;
        }

        // 6. TRIGGER FILE INPUT SELECTOR
        if (action === 'OPEN_FILE_PICKER') {
            this.pendingAction = null;
            const fileInput = document.querySelector('input[type="file"][name="dna_file"]') || document.querySelector('input[type="file"]');
            if (fileInput) {
                setTimeout(() => {
                    this.isProcessingCommand = false;
                    fileInput.click();
                }, 800);
            } else {
                setTimeout(() => {
                    this.isProcessingCommand = false;
                    window.location.href = '/analysis/sequence/?upload=1';
                }, 800);
            }
            return;
        }

        // 7. SCROLL TO TARGET VISUALIZATION OR METRIC ELEMENT
        if (action === 'SCROLL_TO_ELEMENT' && data.target_selector) {
            this.pendingAction = null;
            setTimeout(() => {
                this.isProcessingCommand = false;
                const targetEl = document.querySelector(data.target_selector);
                if (targetEl) {
                    targetEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    targetEl.classList.add('highlight-element-pulse');
                    setTimeout(() => targetEl.classList.remove('highlight-element-pulse'), 3000);
                }
            }, 800);
            return;
        }

        // 8. CONFIRMATION REQUIRED SENSITIVE ACTIONS
        if (action === 'ASK_CONFIRMATION') {
            this.pendingAction = data.pending_action || { action: 'NAVIGATE', navigate_url: data.navigate_url };
            this.showConfirmationModal(responseText, () => {
                this.confirmPendingAction(updateStatus);
            }, () => {
                this.cancelPendingAction(updateStatus);
            });
            return;
        }
    },

    formatVoiceResponseText: function(raw) {
        if (!raw) return '';
        let s = String(raw)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" class="fw-semibold text-primary text-decoration-underline" target="_blank">$1</a>')
            .replace(/\n\n/g, '<br/><br/>')
            .replace(/\n/g, '<br/>');
        return s;
    },

    // -------------------------------------------------------------
    // AUTOMATED TASK RUNNER (Cross-Page Execution)
    // -------------------------------------------------------------

    handleAutoRunTask: function() {
        setTimeout(() => {
            const path = window.location.pathname;

            // 1. Complete DNA Analysis module (/analysis/complete/)
            if (path.includes('/analysis/complete')) {
                const seqInput = document.getElementById('sequence_input');
                const runBtn = document.getElementById('btn-run-complete-analysis') || document.querySelector('button[type="submit"]');
                const benchmarkBtn = document.querySelector('button[onclick*="sequence_input"]');

                if (benchmarkBtn && (!seqInput || !seqInput.value || seqInput.value.trim().length === 0)) {
                    benchmarkBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 2. Sequence Processing module (/analysis/sequence/)
            if (path.includes('/analysis/sequence')) {
                const seqInput = document.getElementById('sequence_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const sampleBtn = document.querySelector('button[data-sample-key]') || document.querySelector('.btn-outline-custom');

                if (sampleBtn && (!seqInput || !seqInput.value || seqInput.value.trim().length === 0)) {
                    sampleBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 3. Similarity Alignment module (/analysis/similarity/)
            if (path.includes('/analysis/similarity')) {
                const qryInput = document.getElementById('qry_seq_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const benchBtn = document.querySelector('button[onclick*="ref_name_input"]');

                if (benchBtn && (!qryInput || !qryInput.value || qryInput.value.trim().length === 0)) {
                    benchBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 4. Mutation Detection module (/analysis/mutation/)
            if (path.includes('/analysis/mutation')) {
                const smpInput = document.getElementById('smp_seq_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const benchBtn = document.querySelector('button[onclick*="ref_name_input"]');

                if (benchBtn && (!smpInput || !smpInput.value || smpInput.value.trim().length === 0)) {
                    benchBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 5. Functional Classification module (/analysis/classification/)
            if (path.includes('/analysis/classification')) {
                const seqInput = document.getElementById('sequence_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const sampleBtn = document.querySelector('button[data-sample-key]') || document.querySelector('.btn-outline-custom');

                if (sampleBtn && (!seqInput || !seqInput.value || seqInput.value.trim().length === 0)) {
                    sampleBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 6. Disease Prediction module (/analysis/disease/)
            if (path.includes('/analysis/disease')) {
                const seqInput = document.getElementById('sequence_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const sampleBtn = document.querySelector('button[data-sample-key]') || document.querySelector('.btn-outline-custom');

                if (sampleBtn && (!seqInput || !seqInput.value || seqInput.value.trim().length === 0)) {
                    sampleBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }

            // 7. DNA Visualization module (/analysis/visualization/)
            if (path.includes('/analysis/visualization')) {
                const seqInput = document.getElementById('sequence_input');
                const runBtn = document.querySelector('button[type="submit"]');
                const sampleBtn = document.querySelector('button[data-sample-key]') || document.querySelector('.btn-outline-custom');

                if (sampleBtn && (!seqInput || !seqInput.value || seqInput.value.trim().length === 0)) {
                    sampleBtn.click();
                }

                setTimeout(() => {
                    if (runBtn) runBtn.click();
                }, 600);
                return;
            }
        }, 700);
    },

    confirmPendingAction: function(updateStatus) {
        if (!this.pendingAction) return;
        const pending = this.pendingAction;
        this.pendingAction = null;

        if (pending.navigate_url) {
            if (updateStatus) updateStatus('executing', 'Confirmed. Opening page...');
            window.location.href = pending.navigate_url;
        }
    },

    cancelPendingAction: function(updateStatus) {
        this.pendingAction = null;
        if (updateStatus) updateStatus('idle', 'Cancelled');
        this.speak("Action cancelled.", this.getCurrentLanguage());
        this.closeCapsule();
    },

    // -------------------------------------------------------------
    // UI FEEDBACK & CONFIRMATION MODAL
    // -------------------------------------------------------------

    updateVoiceStatusUI: function(state, label) {
        const badgeLabel = document.getElementById('header-voice-label');
        const badgeIcon = document.getElementById('header-voice-icon');
        const statusText = document.getElementById('voice-status-text');

        if (badgeLabel) badgeLabel.textContent = label;
        if (statusText) statusText.textContent = label;

        if (badgeIcon) {
            if (state === 'listening') {
                badgeIcon.className = 'bi bi-mic-fill text-danger animate-pulse';
            } else if (state === 'speaking') {
                badgeIcon.className = 'bi bi-volume-up-fill text-primary animate-pulse';
            } else if (state === 'processing') {
                badgeIcon.className = 'bi bi-arrow-repeat spin text-warning';
            } else if (state === 'executing') {
                badgeIcon.className = 'bi bi-gear-fill spin text-primary';
            } else if (state === 'success') {
                badgeIcon.className = 'bi bi-check-circle-fill text-success';
            } else if (state === 'error') {
                badgeIcon.className = 'bi bi-exclamation-triangle-fill text-danger';
            } else {
                badgeIcon.className = 'bi bi-mic-fill';
            }
        }
    },

    showConfirmationModal: function(promptText, onConfirm, onCancel) {
        let modalEl = document.getElementById('voiceConfirmationModal');
        if (!modalEl) {
            const modalHtml = `
            <div class="modal fade" id="voiceConfirmationModal" tabindex="-1" aria-hidden="true" style="z-index: 2600;">
              <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content shadow-lg border-0" style="border-radius: 16px; background: var(--bg-card, #fff);">
                  <div class="modal-header border-0 pb-0">
                    <h5 class="modal-title fw-bold" style="color: var(--primary, #6B46C1);">
                      <i class="bi bi-shield-lock-fill me-2"></i>Confirmation Required
                    </h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                  </div>
                  <div class="modal-body py-3" id="voiceConfirmBody" style="color: var(--text-main, #1E293B); font-size: 0.95rem;">
                  </div>
                  <div class="modal-footer border-0 pt-0">
                    <button type="button" class="btn btn-outline-secondary px-4" id="btnVoiceCancel" data-bs-dismiss="modal">Cancel</button>
                    <button type="button" class="btn btn-primary px-4 text-white" id="btnVoiceConfirm" style="background: var(--primary, #6B46C1); border: none;">Confirm</button>
                  </div>
                </div>
              </div>
            </div>`;
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            modalEl = document.getElementById('voiceConfirmationModal');
        }

        document.getElementById('voiceConfirmBody').textContent = promptText;
        const confirmBtn = document.getElementById('btnVoiceConfirm');
        const cancelBtn = document.getElementById('btnVoiceCancel');

        const bsModal = new bootstrap.Modal(modalEl);

        const handleConfirm = () => {
            bsModal.hide();
            confirmBtn.removeEventListener('click', handleConfirm);
            if (onConfirm) onConfirm();
        };

        const handleCancel = () => {
            bsModal.hide();
            cancelBtn.removeEventListener('click', handleCancel);
            if (onCancel) onCancel();
        };

        confirmBtn.onclick = handleConfirm;
        cancelBtn.onclick = handleCancel;
        bsModal.show();
    }
};

// Auto-initialize on DOM load
document.addEventListener("DOMContentLoaded", () => {
    window.VoiceAssistant.init();
});
