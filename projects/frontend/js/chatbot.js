document.addEventListener("DOMContentLoaded", () => {
  createChatbotWidget();
});

function createChatbotWidget() {
  const launcherHTML = `
    <button id="chatbotLauncher" class="chatbot-launcher" title="Ask Rulebook AI Assistant" aria-label="Open AI Assistant">
      💬
    </button>

    <div id="chatbotWindow" class="chatbot-window glass-panel">
      <div class="chat-header">
        <div class="chat-title-group">
          <div class="chat-status-dot"></div>
          <div>
            <h4 style="font-size: 1rem; font-weight:700;">Rulebook AI Assistant</h4>
            <span style="font-size: 0.75rem; color: var(--text-muted);">Grounded strictly in Official Rulebook v1.0</span>
          </div>
        </div>
        <button id="clearChatBtn" style="background:none; border:none; color:var(--text-muted); cursor:pointer; font-size:1.1rem;" title="Clear conversation">🗑️</button>
      </div>

      <div id="suggestedChips" class="suggested-chips"></div>

      <div id="chatBody" class="chat-body">
        <div class="chat-message ai">
          👋 Hello! I am the official <strong>Innovate AI Hackathon Assistant</strong>.<br><br>
          Ask me anything about team formation, eligibility, problem tracks, judging criteria, dates, food, or accommodation!
        </div>
      </div>

      <div class="chat-footer">
        <input type="text" id="chatInput" class="form-input" placeholder="Ask a question about the hackathon..." style="font-size:0.85rem;" />
        <button id="sendChatBtn" class="btn btn-primary" style="padding: 0.6rem 1rem;">Send</button>
      </div>
    </div>
  `;

  document.body.insertAdjacentHTML("beforeend", launcherHTML);

  const launcher = document.getElementById("chatbotLauncher");
  const windowEl = document.getElementById("chatbotWindow");
  const inputEl = document.getElementById("chatInput");
  const sendBtn = document.getElementById("sendChatBtn");
  const bodyEl = document.getElementById("chatBody");
  const clearBtn = document.getElementById("clearChatBtn");
  const chipsContainer = document.getElementById("suggestedChips");

  // Toggle chatbot modal
  launcher.addEventListener("click", () => {
    windowEl.classList.toggle("open");
    if (windowEl.classList.contains("open")) {
      inputEl.focus();
    }
  });

  // Clear chat
  clearBtn.addEventListener("click", () => {
    bodyEl.innerHTML = `
      <div class="chat-message ai">
        Conversation cleared. How can I help you regarding the official Rulebook?
      </div>
    `;
  });

  // Load dynamic suggested questions
  fetchSuggestedQuestions(chipsContainer, inputEl, sendBtn);

  // Send query action
  const handleSend = async () => {
    const text = inputEl.value.trim();
    if (!text) return;

    // Append User Message
    appendMessage(text, "user");
    inputEl.value = "";

    // Append Typing Indicator
    const typingIndicator = document.createElement("div");
    typingIndicator.className = "chat-message ai";
    typingIndicator.id = "typingIndicator";
    typingIndicator.innerHTML = `<em>AI Assistant is searching the Rulebook...</em>`;
    bodyEl.appendChild(typingIndicator);
    bodyEl.scrollTop = bodyEl.scrollHeight;

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text })
      });

      const data = await response.json();

      // Remove typing indicator
      const ind = document.getElementById("typingIndicator");
      if (ind) ind.remove();

      let aiHTML = data.answer;
      if (data.sources && data.sources.length > 0) {
        data.sources.forEach(src => {
          aiHTML += `<br><span class="citation-badge">📌 Source: Rulebook — ${src.title} (${src.section})</span>`;
        });
      }

      appendMessage(aiHTML, "ai", true);

    } catch (err) {
      const ind = document.getElementById("typingIndicator");
      if (ind) ind.remove();
      appendMessage("Network error connecting to AI Chatbot. Please check your backend server status.", "ai");
    }
  };

  sendBtn.addEventListener("click", handleSend);
  inputEl.addEventListener("keydown", (e) => {
    if (e.key === "Enter") handleSend();
  });
}

async function fetchSuggestedQuestions(container, inputEl, sendBtn) {
  try {
    const res = await fetch("/api/chat/suggested");
    const data = await res.json();
    if (data.questions && data.questions.length > 0) {
      container.innerHTML = "";
      data.questions.forEach(q => {
        const chip = document.createElement("div");
        chip.className = "chip";
        chip.innerText = q;
        chip.addEventListener("click", () => {
          inputEl.value = q;
          sendBtn.click();
        });
        container.appendChild(chip);
      });
    }
  } catch (e) {
    console.log("Suggested questions fallback active");
  }
}

function appendMessage(text, sender, isHTML = false) {
  const bodyEl = document.getElementById("chatBody");
  const msg = document.createElement("div");
  msg.className = `chat-message ${sender}`;
  if (isHTML) {
    msg.innerHTML = text;
  } else {
    msg.textContent = text;
  }
  bodyEl.appendChild(msg);
  bodyEl.scrollTop = bodyEl.scrollHeight;
}
