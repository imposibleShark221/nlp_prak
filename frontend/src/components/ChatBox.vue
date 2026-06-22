<template>
  <div class="app">
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <span class="logo-icon">🍳</span>
          <span class="logo-text">CookAI</span>
        </div>
        <p class="logo-sub">Your AI Recipe Assistant</p>
      </div>

      <div class="sidebar-section">
        <p class="section-label">Try asking</p>
        <button
          v-for="suggestion in suggestions"
          :key="suggestion"
          class="suggestion-btn"
          @click="sendSuggestion(suggestion)"
        >
          <span class="suggestion-icon">→</span>
          {{ suggestion }}
        </button>
      </div>

      <div class="sidebar-footer">
        <p>Powered by LLaMA 3.3 · Pinecone · RAG</p>
      </div>
    </aside>

    <main class="chat-main">
      <div class="chat-messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="welcome">
          <div class="welcome-icon">🍽️</div>
          <h2>What are we cooking today?</h2>
          <p>Ask me for a recipe, or tell me what ingredients you have and I'll suggest something delicious.</p>
        </div>

        <div
          v-for="(message, index) in messages"
          :key="index"
          :class="['message-row', message.role]"
        >
          <div class="avatar" v-if="message.role === 'assistant'">🍳</div>

          <div class="bubble-wrap">
            <div class="intent-tag" v-if="message.intent">
              <span :class="['intent', message.intent]">{{ intentLabel(message.intent) }}</span>
            </div>
            <div
              :class="['bubble', message.role]"
              v-html="message.role === 'assistant' ? renderMarkdown(message.content) : message.content"
            ></div>
          </div>

          <div class="avatar user-avatar" v-if="message.role === 'user'">👤</div>
        </div>
        <!-- Streaming indicator -->
        <div v-if="isStreaming" class="message-row assistant">
          <div class="avatar">🍳</div>
          <div class="bubble assistant">
            <div v-if="streamingIntent" class="intent-tag">
              <span :class="['intent', streamingIntent]">
                {{ intentLabel(streamingIntent) }}
              </span>
            </div>
            
            <span v-html="renderMarkdown(streamingText) + '<span class=\'cursor-blink\'>▋</span>'"></span>
          </div>
        </div>  

        <div v-if="loading && !isStreaming" class="message-row assistant">
          <div class="avatar">🍳</div>
          <div class="bubble assistant loading-bubble">
            <span class="dot"></span>
            <span class="dot"></span>
            <span class="dot"></span>
          </div>
        </div>
      </div>

      <div class="chat-input-area">
        <div class="input-wrapper">
          <textarea
            v-model="question"
            @keydown.enter.exact.prevent="sendMessage"
            placeholder="Ask about a recipe, or tell me what ingredients you have..."
            :disabled="loading"
            rows="1"
            ref="textarea"
            @input="autoResize"
          ></textarea>
          <button
            class="send-btn"
            @click="sendMessage"
            :disabled="loading || !question.trim()"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>
        <p class="input-hint">Press Enter to send · Shift+Enter for new line</p>
      </div>
    </main>
  </div>
</template>

<script>
import axios from "axios";
import { marked } from "marked";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

marked.setOptions({ breaks: true });

export default {
  name: "ChatBox",
  data() {
    return {
      question: "",
      messages: [],
      loading: false,
      suggestions: [
        "How do I make spaghetti carbonara?",
        "I have chicken, garlic & tomatoes",
        "Simple dessert with eggs & butter",
        "What is the difference between baking soda and baking powder?",
      ],
      streamingText: "",
      streamingIntent: "",
      isStreaming: false,
    };
  },
  methods: {
    renderMarkdown(text) {
      return marked(text);
    },

    intentLabel(intent) {
      const map = {
        search: "🔍 Recipe Search",
        recommend: "✨ Recommendation",
        general: "💬 General",
      };
      return map[intent] || intent;
    },

    async sendMessage() {
    if (!this.question.trim() || this.loading) return;

    const userQuestion = this.question.trim();
    this.question = "";
    this.$nextTick(() => {
      if (this.$refs.textarea) {
        this.$refs.textarea.style.height = "auto";
      }
    });

    this.messages.push({ role: "user", content: userQuestion });
    this.loading = true;
    this.streamingText = "";
    this.streamingIntent = "";
    this.isStreaming = true;
    this.scrollToBottom();

    try {
      const response = await fetch(`${API_URL}/recipe`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: userQuestion }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const text = decoder.decode(value);
        const lines = text.split("\n").filter(l => l.startsWith("data: "));

        for (const line of lines) {
          const data = JSON.parse(line.replace("data: ", ""));

          if (data.type === "intent") {
            this.streamingIntent = data.value;
          } else if (data.type === "chunk") {
            this.streamingText += data.value;
            this.scrollToBottom();
          } else if (data.type === "done") {
            this.messages.push({
              role: "assistant",
              content: this.streamingText,
              intent: this.streamingIntent,
            });
            this.streamingText = "";
            this.streamingIntent = "";
            this.isStreaming = false;
          }
        }
      }
    } catch {
      this.messages.push({
        role: "assistant",
        content: "Sorry, something went wrong. Please try again.",
        intent: null,
      });
      this.isStreaming = false;
    } finally {
      this.loading = false;
      this.scrollToBottom();
    }
  },

    sendSuggestion(suggestion) {
      this.question = suggestion;
      this.sendMessage();
    },

    scrollToBottom() {
      this.$nextTick(() => {
        const c = this.$refs.messagesContainer;
        if (c) c.scrollTop = c.scrollHeight;
      });
    },

    autoResize() {
      const ta = this.$refs.textarea;
      if (ta) {
        ta.style.height = "auto";
        ta.style.height = Math.min(ta.scrollHeight, 140) + "px";
      }
    },
  },
};
</script>

<style scoped>
/* Layout */
.app {
  display: flex;
  height: 100vh;
  background: #fdf8f3;
  font-family: 'Segoe UI', system-ui, sans-serif;
  color: #2d1f0e;
}

/* Sidebar */
.sidebar {
  width: 260px;
  min-width: 260px;
  background: #fff8f2;
  border-right: 1px solid #f0e0d0;
  display: flex;
  flex-direction: column;
  padding: 28px 20px;
}

.sidebar-header {
  margin-bottom: 32px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 4px;
}

.logo-icon {
  font-size: 26px;
}

.logo-text {
  font-size: 22px;
  font-weight: 700;
  color: #c45c1a;
  letter-spacing: -0.5px;
}



.logo-sub {
  font-size: 12px;
  color: #a07850;
  margin-left: 36px;
}

.section-label {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: #c4956a;
  margin-bottom: 10px;
}

.suggestion-btn {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  width: 100%;
  background: none;
  border: none;
  text-align: left;
  padding: 10px 12px;
  border-radius: 10px;
  font-size: 13px;
  color: #5c3d1e;
  cursor: pointer;
  transition: background 0.15s;
  margin-bottom: 4px;
  line-height: 1.4;
}

.suggestion-btn:hover {
  background: #fdecd8;
}

.suggestion-icon {
  color: #c45c1a;
  font-size: 12px;
  margin-top: 1px;
  flex-shrink: 0;
}

.sidebar-footer {
  margin-top: auto;
  font-size: 11px;
  color: #c4956a;
  line-height: 1.6;
}

/* Main chat area */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.bubble :deep(.cursor-blink) {
  display: inline-block;
  color: #c45c1a;
  animation: blink 0.7s infinite;
  font-size: 14px;
  line-height: 1;
  vertical-align: middle;
  margin-left: 2px;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 32px 40px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

/* Welcome screen */
.welcome {
  text-align: center;
  margin: auto;
  max-width: 420px;
  padding: 40px 0;
}

.welcome-icon {
  font-size: 52px;
  margin-bottom: 16px;
}

.welcome h2 {
  font-size: 22px;
  font-weight: 600;
  color: #2d1f0e;
  margin-bottom: 10px;
}

.welcome p {
  font-size: 15px;
  color: #a07850;
  line-height: 1.6;
}

/* Message rows */
.message-row {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.message-row.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: #fdecd8;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
  border: 1px solid #f0d8c0;
}

.user-avatar {
  background: #c45c1a;
  border-color: #c45c1a;
}

.bubble-wrap {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-width: 68%;
}

.message-row.user .bubble-wrap {
  align-items: flex-end;
  text-align: left;
}

.intent-tag {
  margin-bottom: 2px;
}

.intent {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 20px;
  letter-spacing: 0.3px;
}

.intent.search {
  background: #fff0e0;
  color: #c45c1a;
}

.intent.recommend {
  background: #e8f5e9;
  color: #2e7d32;
}

.intent.general {
  background: #e8eaf6;
  color: #3949ab;
}

/* Bubbles */
.bubble {
  padding: 14px 18px;
  border-radius: 18px;
  font-size: 14.5px;
  line-height: 1.65;
}

.bubble.user {
  background: #c45c1a;
  color: white;
  border-bottom-right-radius: 4px;
}

.bubble.assistant {
  background: white;
  color: #2d1f0e;
  border-bottom-left-radius: 4px;
  border: 1px solid #f0e0d0;
  box-shadow: 0 1px 6px rgba(196, 92, 26, 0.06);
  text-align: left;
}

/* Markdown rendering inside bubble */
.bubble :deep(p) { margin: 0 0 10px; text-align: left; }
.bubble :deep(p:last-child) { margin-bottom: 0; }
.bubble :deep(strong) { font-weight: 600; color: inherit; }
.bubble :deep(em) { color: inherit; }
.bubble :deep(ul), .bubble :deep(ol) { 
  padding-left: 20px; 
  margin: 8px 0; 
  text-align: left;
}
.bubble :deep(li) { margin-bottom: 4px; text-align: left; }
.bubble :deep(h1), .bubble :deep(h2), .bubble :deep(h3) {
  font-size: 15px;
  font-weight: 600;
  margin: 14px 0 6px;
  color: #2d1f0e;
  text-align: left;
}
.bubble :deep(code) {
  background: #fdecd8;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
  color: #2d1f0e;
}
.bubble :deep(hr) {
  border: none;
  border-top: 1px solid #f0e0d0;
  margin: 12px 0;
}
.bubble :deep(*) {
  text-align: left;
  color: inherit;
}

/* Loading dots */
.loading-bubble {
  display: flex;
  gap: 5px;
  align-items: center;
  padding: 16px 20px;
}

.dot {
  width: 7px;
  height: 7px;
  background: #c45c1a;
  border-radius: 50%;
  animation: bounce 1.2s infinite ease-in-out;
  opacity: 0.6;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-6px); }
}

/* Input area */
.chat-input-area {
  padding: 16px 40px 20px;
  background: #fdf8f3;
  border-top: 1px solid #f0e0d0;
}

.input-wrapper {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  background: white;
  border: 1.5px solid #e8d0b8;
  border-radius: 16px;
  padding: 10px 10px 10px 16px;
  transition: border-color 0.2s;
}

.input-wrapper:focus-within {
  border-color: #c45c1a;
}

textarea {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14.5px;
  color: #2d1f0e;
  resize: none;
  line-height: 1.5;
  max-height: 140px;
  font-family: inherit;
}

textarea::placeholder {
  color: #c4956a;
}

.send-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: #c45c1a;
  border: none;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.15s;
}

.send-btn:hover:not(:disabled) {
  background: #a84d16;
}

.send-btn:disabled {
  background: #e8c8a8;
  cursor: not-allowed;
}

.input-hint {
  font-size: 11px;
  color: #c4956a;
  margin-top: 8px;
  text-align: center;
}

/* Scrollbar */
.chat-messages::-webkit-scrollbar { width: 5px; }
.chat-messages::-webkit-scrollbar-track { background: transparent; }
.chat-messages::-webkit-scrollbar-thumb { background: #e8c8a8; border-radius: 10px; }
</style>