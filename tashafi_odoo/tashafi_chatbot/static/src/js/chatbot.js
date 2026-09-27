/** @odoo-module **/
/**
 * Tashafi AI Chat – ChatGPT-Style Embedded Section
 * Renders in #tashafi-ai-chat-section on the home page
 */

function initTashafiChatbot() {
    'use strict';

    var section = document.getElementById('tashafi-ai-chat-section');
    var toggleBtn = document.getElementById('tashafi-chatbot-toggle');
    
    // If not found, do nothing
    if (!section) return;

    var SESSION_KEY = 'tashafi_chatbot_session_id';
    var SESSION_COOKIE = 'tashafi_chatbot_sid';
    var LANG_KEY = 'tashafi_chatbot_lang';
    var sessionId = null;
    var currentLang = 'en';

    // Toggle Chat visibility
    if (toggleBtn) {
        toggleBtn.addEventListener('click', function() {
            if (section.style.display === 'none' || section.style.display === '') {
                section.style.display = 'block';
                toggleBtn.innerHTML = '<i class="fa fa-times"></i>';
                // First open, initialize session
                ensureSession();
            } else {
                section.style.display = 'none';
                toggleBtn.innerHTML = '<i class="fa fa-comments"></i>';
            }
        });
    }

    // ── Build the chat UI ──
    var chatHTML = ''
        + '<div class="tashafi-chat-container">'
        +   '<div class="tashafi-ai-header" style="background: rgba(0,0,0,0.2); padding: 16px; margin: 0; text-align: left; display: flex; align-items: center; justify-content: space-between;">'
        +     '<div>'
        +       '<h2 style="font-size: 1.2rem; margin: 0;">Tashafi <span>AI</span></h2>'
        +       '<p style="font-size: 0.8rem; margin: 0;">Instant Assistant</p>'
        +     '</div>'
        +     '<div class="tashafi-ai-badge" style="margin: 0;"><i class="fa fa-bolt"></i></div>'
        +   '</div>'
        +   '<div class="tashafi-chat-box" id="tashafi-chat-box" style="border-radius: 0; border: none;">'
        +     '<div class="tashafi-chat-toolbar">'
        +       '<div class="tashafi-chat-toolbar-left">'
        +         '<div class="tashafi-chat-status-dot"></div>'
        +         '<span>Online</span>'
        +       '</div>'
        +       '<div class="tashafi-chat-toolbar-right">'
        +         '<button type="button" class="tashafi-chat-new-btn" id="tashafi-chat-new" title="New chat">'
        +           '<i class="fa fa-refresh"></i>'
        +         '</button>'
        +         '<div class="tashafi-chat-lang-toggle">'
        +           '<button class="active" data-lang="en">EN</button>'
        +           '<button data-lang="ar">AR</button>'
        +         '</div>'
        +       '</div>'
        +     '</div>'
        +     '<div class="tashafi-chat-messages" id="tashafi-chat-messages" style="height: 350px;">'
        +       '<div class="tashafi-chat-empty">'
        +         '<div class="tashafi-chat-empty-icon"><i class="fa fa-comment-o"></i></div>'
        +         '<h3>How can we help you?</h3>'
        +         '<p>Ask about clinics, hours, or booking a visit in Abha.</p>'
        +       '</div>'
        +     '</div>'
        +     '<div class="tashafi-chat-suggestions" id="tashafi-chat-suggestions">'
        +       '<button data-q="What clinics does Tashafi offer?">Clinics</button>'
        +       '<button data-q="How do I book an appointment in Abha?">Book a visit</button>'
        +     '</div>'
        +     '<div class="tashafi-chat-input-area">'
        +       '<input type="text" id="tashafi-chat-input" placeholder="Type..." autocomplete="off"/>'
        +       '<button class="tashafi-chat-send-btn" id="tashafi-chat-send" aria-label="Send message">'
        +         '<i class="fa fa-paper-plane"></i>'
        +       '</button>'
        +     '</div>'
        +   '</div>'
        + '</div>';

    section.innerHTML = chatHTML;

    // ── DOM refs ──
    var chatBox = document.getElementById('tashafi-chat-box');
    var messagesEl = document.getElementById('tashafi-chat-messages');
    var inputEl = document.getElementById('tashafi-chat-input');
    var sendBtn = document.getElementById('tashafi-chat-send');
    var suggestionsEl = document.getElementById('tashafi-chat-suggestions');
    var langBtns = chatBox.querySelectorAll('.tashafi-chat-lang-toggle button');
    var newChatBtn = document.getElementById('tashafi-chat-new');

    function getCookie(name) {
        var parts = ('; ' + document.cookie).split('; ' + name + '=');
        if (parts.length < 2) return null;
        return decodeURIComponent(parts.pop().split(';').shift() || '');
    }

    function setSessionCookie(value) {
        var maxAge = 60 * 60 * 24 * 30; // 30 days
        document.cookie = SESSION_COOKIE + '=' + encodeURIComponent(value || '') + '; path=/; max-age=' + maxAge + '; SameSite=Lax';
    }

    function clearSessionCookie() {
        document.cookie = SESSION_COOKIE + '=; path=/; max-age=0; SameSite=Lax';
    }

    function readStorageSafe(key) {
        try {
            return window.localStorage.getItem(key);
        } catch (e) {
            return null;
        }
    }

    function writeStorageSafe(key, value) {
        try {
            if (value === null || value === undefined || value === '') {
                window.localStorage.removeItem(key);
            } else {
                window.localStorage.setItem(key, value);
            }
        } catch (e) {
            // Ignore storage errors (privacy mode / blocked storage).
        }
    }

    function saveClientState() {
        if (sessionId) {
            writeStorageSafe(SESSION_KEY, sessionId);
            setSessionCookie(sessionId);
        } else {
            writeStorageSafe(SESSION_KEY, null);
            clearSessionCookie();
        }
        writeStorageSafe(LANG_KEY, currentLang);
    }

    function clearStoredSession() {
        sessionId = null;
        writeStorageSafe(SESSION_KEY, null);
        clearSessionCookie();
    }

    function emptyStateHTML() {
        return ''
            + '<div class="tashafi-chat-empty">'
            +   '<div class="tashafi-chat-empty-icon"><i class="fa fa-comment-o"></i></div>'
            +   '<h3>How can we help you?</h3>'
            +   '<p>Ask about clinics, hours, or booking a visit in Abha.</p>'
            + '</div>';
    }

    function emptyStateHTMLAr() {
        return ''
            + '<div class="tashafi-chat-empty">'
            +   '<div class="tashafi-chat-empty-icon"><i class="fa fa-comment-o"></i></div>'
            +   '<h3>كيف يمكننا مساعدتك؟</h3>'
            +   '<p>اسأل عن العيادات أو المواعيد أو الطوارئ في أبها.</p>'
            + '</div>';
    }

    function resetChatUI() {
        hideTyping();
        messagesEl.innerHTML = currentLang === 'ar' ? emptyStateHTMLAr() : emptyStateHTML();
        suggestionsEl.style.display = '';
        if (currentLang === 'ar') {
            updateSuggestionsAr();
        } else {
            updateSuggestionsEn();
        }
        inputEl.value = '';
    }

    function startNewConversation() {
        clearStoredSession();
        resetChatUI();
        saveClientState();
        inputEl.focus();
    }

    if (newChatBtn) {
        newChatBtn.addEventListener('click', function () {
            startNewConversation();
        });
    }

    function updateNewChatLabels() {
        if (!newChatBtn) return;
        var label = newChatBtn.querySelector('.tashafi-chat-new-label');
        if (currentLang === 'ar') {
            newChatBtn.setAttribute('title', 'بدء محادثة جديدة');
            if (label) label.textContent = 'محادثة جديدة';
        } else {
            newChatBtn.setAttribute('title', 'Start a new conversation');
            if (label) label.textContent = 'New chat';
        }
    }

    function loadClientState() {
        var savedSession = readStorageSafe(SESSION_KEY) || getCookie(SESSION_COOKIE);
        var savedLang = readStorageSafe(LANG_KEY);
        if (savedSession) {
            sessionId = savedSession;
            setSessionCookie(savedSession);
        }
        if (savedLang === 'ar' || savedLang === 'en') {
            currentLang = savedLang;
        }
    }

    // ── Language toggle ──
    langBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            currentLang = this.dataset.lang;
            langBtns.forEach(function (b) { b.classList.remove('active'); });
            this.classList.add('active');

            if (currentLang === 'ar') {
                chatBox.classList.add('rtl');
                inputEl.placeholder = 'اكتب سؤالك...';
                updateSuggestionsAr();
            } else {
                chatBox.classList.remove('rtl');
                inputEl.placeholder = 'Type your question...';
                updateSuggestionsEn();
            }
            updateNewChatLabels();
            saveClientState();
        });
    });

    function updateSuggestionsAr() {
        suggestionsEl.innerHTML = ''
            + '<button data-q="ما هي عيادات تشافي؟">العيادات</button>'
            + '<button data-q="كيف أحجز موعداً في أبها؟">حجز زيارة</button>'
            + '<button data-q="أين يقع مجمع تشافي؟">العنوان</button>'
            + '<button data-q="ما رقم الطوارئ؟">الطوارئ</button>';
        bindSuggestions();
    }

    function updateSuggestionsEn() {
        suggestionsEl.innerHTML = ''
            + '<button data-q="What clinics does Tashafi offer?">Clinics</button>'
            + '<button data-q="How do I book an appointment in Abha?">Book a visit</button>'
            + '<button data-q="Where is Tashafi located?">Location</button>'
            + '<button data-q="What is the emergency number?">Emergency</button>';
        bindSuggestions();
    }

    // ── Suggestion chips ──
    function bindSuggestions() {
        suggestionsEl.querySelectorAll('button').forEach(function (btn) {
            btn.addEventListener('click', function () {
                inputEl.value = this.dataset.q;
                sendMessage();
            });
        });
    }
    bindSuggestions();

    // ── Send message ──
    sendBtn.addEventListener('click', sendMessage);
    inputEl.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') sendMessage();
    });

    // ── Init session on first interaction ──
    async function ensureSession() {
        if (sessionId) return true;
        try {
            var response = await jsonRpc('/chatbot/init', {
                lang: currentLang
            });
            if (response.error) {
                addMessage('Service temporarily unavailable.', 'bot');
                return false;
            }
            sessionId = response.session_id;
            currentLang = response.language;
            saveClientState();

            // Clear empty state
            var emptyState = messagesEl.querySelector('.tashafi-chat-empty');
            if (emptyState) emptyState.remove();

            // Show welcome message
            addMessage(response.welcome_message, 'bot');

            if (currentLang === 'ar') {
                chatBox.classList.add('rtl');
                inputEl.placeholder = 'اكتب سؤالك...';
                langBtns.forEach(function (b) {
                    b.classList.toggle('active', b.dataset.lang === 'ar');
                });
                updateSuggestionsAr();
            }
            updateNewChatLabels();
            return true;
        } catch (err) {
            console.error('Chatbot init error:', err);
            addMessage('Unable to connect. Please try again later.', 'bot');
            return false;
        }
    }

    function applyLanguageUI() {
        langBtns.forEach(function (b) {
            b.classList.toggle('active', b.dataset.lang === currentLang);
        });

        if (currentLang === 'ar') {
            chatBox.classList.add('rtl');
            inputEl.placeholder = 'اكتب سؤالك...';
            updateSuggestionsAr();
            updateNewChatLabels();
            return;
        }

        chatBox.classList.remove('rtl');
        inputEl.placeholder = 'Type your question...';
        updateSuggestionsEn();
        updateNewChatLabels();
    }

    async function hydrateHistory() {
        loadClientState();
        applyLanguageUI();

        if (!sessionId) {
            return;
        }

        try {
            var history = await jsonRpc('/chatbot/history', {
                session_id: sessionId
            });

            if (history.error) {
                clearStoredSession();
                saveClientState();
                return;
            }

            if (!history.messages || !history.messages.length) {
                return;
            }

            if (history.language === 'ar' || history.language === 'en') {
                currentLang = history.language;
                applyLanguageUI();
            }

            var emptyState = messagesEl.querySelector('.tashafi-chat-empty');
            if (emptyState) emptyState.remove();

            suggestionsEl.style.display = 'none';
            messagesEl.innerHTML = '';

            history.messages.forEach(function (msg) {
                addMessage(msg.content, msg.is_user ? 'user' : 'bot');
            });
            saveClientState();
        } catch (err) {
            console.warn('Could not restore chatbot history:', err);
        }
    }

    async function sendMessage() {
        var text = inputEl.value.trim();
        if (!text) return;

        // Ensure session exists
        var ready = await ensureSession();
        if (!ready) return;

        // Hide suggestions after first message
        suggestionsEl.style.display = 'none';

        // Clear empty state
        var emptyState = messagesEl.querySelector('.tashafi-chat-empty');
        if (emptyState) emptyState.remove();

        addMessage(text, 'user');
        inputEl.value = '';
        sendBtn.disabled = true;

        showTyping();

        try {
            var response = await jsonRpc('/chatbot/message', {
                session_id: sessionId,
                message: text
            });

            hideTyping();

            if (response.error) {
                var errStr = typeof response.error === 'string' ? response.error : '';
                if (errStr.indexOf('Session not found') !== -1 || errStr.indexOf('closed') !== -1) {
                    clearStoredSession();
                    saveClientState();
                    resetChatUI();
                    addMessage(
                        currentLang === 'ar'
                            ? 'انتهت صلاحية المحادثة السابقة. يمكنك بدء محادثة جديدة أدناه.'
                            : 'Your previous chat session is no longer available. You can start a new conversation below.',
                        'bot'
                    );
                } else {
                    addMessage('Something went wrong. Please try again.', 'bot');
                }
            } else {
                // Auto-detect language switch
                if (response.language === 'ar' && currentLang !== 'ar') {
                    currentLang = 'ar';
                    chatBox.classList.add('rtl');
                    langBtns.forEach(function (b) {
                        b.classList.toggle('active', b.dataset.lang === 'ar');
                    });
                }
                saveClientState();

                addMessage(response.response, 'bot');

                if (response.escalation_options) {
                    showEscalationOptions(response.escalation_options);
                }
            }
        } catch (err) {
            hideTyping();
            console.error('Chatbot error:', err);
            addMessage('Connection error. Please try again.', 'bot');
        }

        sendBtn.disabled = false;
        inputEl.focus();
    }

    function addMessage(text, type) {
        var msgWrapper = document.createElement('div');
        var msgClass = type === 'user' ? 'user-msg' : 'bot-msg';
        msgWrapper.className = 'tashafi-chat-msg ' + msgClass;

        if (currentLang === 'ar') {
            msgWrapper.classList.add('rtl-msg');
        }

        var avatarIcon = type === 'user' ? 'fa-user' : 'fa-comment-o';

        msgWrapper.innerHTML = ''
            + '<div class="tashafi-chat-msg-avatar">'
            +   '<i class="fa ' + avatarIcon + '"></i>'
            + '</div>'
            + '<div class="tashafi-chat-msg-content">'
            +   text.replace(/\n/g, '<br>')
            + '</div>';

        messagesEl.appendChild(msgWrapper);
        scrollToBottom();
    }

    function showTyping() {
        var typing = document.createElement('div');
        typing.className = 'tashafi-chat-typing';
        typing.id = 'tashafi-chat-typing';
        typing.innerHTML = ''
            + '<div class="tashafi-chat-typing-avatar"><i class="fa fa-comment-o"></i></div>'
            + '<div class="tashafi-chat-typing-dots"><span></span><span></span><span></span></div>';
        messagesEl.appendChild(typing);
        scrollToBottom();
    }

    function hideTyping() {
        var typing = document.getElementById('tashafi-chat-typing');
        if (typing) typing.remove();
    }

    function showEscalationOptions(options) {
        var container = document.createElement('div');
        container.className = 'tashafi-chat-escalation';

        options.forEach(function (opt) {
            var btn = document.createElement('button');
            btn.innerHTML = '<i class="fa ' + opt.icon + '"></i> ' + opt.label;
            btn.addEventListener('click', function () {
                handleEscalation(opt.type);
            });
            container.appendChild(btn);
        });

        // Wrap in a bot message
        var msgWrapper = document.createElement('div');
        msgWrapper.className = 'tashafi-chat-msg bot-msg';
        msgWrapper.innerHTML = '<div class="tashafi-chat-msg-avatar"><i class="fa fa-comment-o"></i></div>';
        var contentDiv = document.createElement('div');
        contentDiv.className = 'tashafi-chat-msg-content';
        contentDiv.appendChild(container);
        msgWrapper.appendChild(contentDiv);

        messagesEl.appendChild(msgWrapper);
        scrollToBottom();
    }

    async function handleEscalation(type) {
        try {
            var response = await jsonRpc('/chatbot/escalate', {
                session_id: sessionId,
                escalation_type: type
            });

            if (response.message) {
                addMessage(response.message, 'bot');
            }

            if (response.redirect && response.redirect !== '#livechat') {
                setTimeout(function () {
                    window.location.href = response.redirect;
                }, 1500);
            }
        } catch (err) {
            console.error('Escalation error:', err);
        }
    }

    function scrollToBottom() {
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    // ── JSON-RPC helper for Odoo ──
    async function jsonRpc(url, params) {
        var response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                jsonrpc: '2.0',
                method: 'call',
                params: params || {}
            })
        });
        var data = await response.json();
        if (data.error) {
            throw new Error(data.error.data ? data.error.data.message : 'RPC Error');
        }
        return data.result;
    }

    hydrateHistory();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initTashafiChatbot);
} else {
    initTashafiChatbot();
}
