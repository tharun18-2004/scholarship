"use client";

import { useState } from "react";
import { quickMatches, sampleMessages, studentProfile } from "../lib/mock-data";

type Message = {
  role: "user" | "assistant";
  content: string;
};

const starterPrompts = [
  "What should I do first to improve my scholarship chances?",
  "Which documents should I prepare for my profile?",
  "What deadlines matter most right now?",
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>(sampleMessages);
  const [input, setInput] = useState("");

  function sendMessage(content: string) {
    const trimmed = content.trim();
    if (!trimmed) {
      return;
    }
    const userMessage: Message = { role: "user", content: trimmed };
    const assistantMessage: Message = {
      role: "assistant",
      content:
        "This Next.js frontend is ready for backend integration. Connect it to your Python agent API to return live scholarship answers, deadlines, and checklist guidance.",
    };
    setMessages((current) => [...current, userMessage, assistantMessage]);
    setInput("");
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <div className="brand-card">
          <div>
            <p className="eyebrow">Scholarship AI</p>
            <h1>Student Workspace</h1>
            <p className="muted">
              Chat-first interface for scholarship search, ranking, deadlines, and application guidance.
            </p>
          </div>
          <span className="status-pill">Frontend Ready</span>
        </div>

        <section className="sidebar-card">
          <p className="section-label">Profile</p>
          <div className="profile-grid">
            <div className="stat-card">
              <span className="stat-label">Student</span>
              <strong>{studentProfile.studentName}</strong>
            </div>
            <div className="stat-card">
              <span className="stat-label">Level</span>
              <strong>{studentProfile.studyLevel}</strong>
            </div>
            <div className="stat-card">
              <span className="stat-label">Tracked</span>
              <strong>{studentProfile.trackedCount}</strong>
            </div>
            <div className="stat-card">
              <span className="stat-label">Source</span>
              <strong>{studentProfile.source}</strong>
            </div>
          </div>
        </section>

        <section className="sidebar-card">
          <p className="section-label">Context</p>
          <ul className="context-list">
            <li><strong>Field:</strong> {studentProfile.field}</li>
            <li><strong>Country:</strong> {studentProfile.country}</li>
            <li><strong>Applicant Type:</strong> {studentProfile.applicantType}</li>
            <li><strong>Category:</strong> {studentProfile.category}</li>
            <li><strong>Grades:</strong> {studentProfile.grades}</li>
            <li><strong>Family Income:</strong> {studentProfile.familyIncome}</li>
          </ul>
        </section>

        <section className="sidebar-card">
          <p className="section-label">Quick Matches</p>
          <div className="quick-match-list">
            {quickMatches.map((match) => (
              <div className="quick-match-card" key={match.title}>
                <strong>{match.title}</strong>
                <span>Fit Score {match.fitScore}</span>
                <span>{match.deadline}</span>
              </div>
            ))}
          </div>
        </section>
      </aside>

      <section className="chat-column">
        <header className="chat-header">
          <div>
            <p className="eyebrow">Personal Assistant</p>
            <h2>Scholarship Chat</h2>
            <p className="muted">This layout is designed for a real API-backed chat workflow.</p>
          </div>
          <button className="ghost-button" type="button" onClick={() => setMessages([])}>
            Clear Chat
          </button>
        </header>

        <div className="starter-row">
          {starterPrompts.map((prompt) => (
            <button key={prompt} className="prompt-chip" type="button" onClick={() => sendMessage(prompt)}>
              {prompt}
            </button>
          ))}
        </div>

        <div className="chat-panel">
          {messages.length === 0 ? (
            <div className="empty-state">
              <h3>Start the conversation</h3>
              <p>Ask about scholarship fit, deadlines, documents, or next application steps.</p>
            </div>
          ) : (
            messages.map((message, index) => (
              <div key={`${message.role}-${index}`} className={`message-row ${message.role}`}>
                <div className="avatar">{message.role === "assistant" ? "AI" : "You"}</div>
                <div className="message-bubble">
                  <p>{message.content}</p>
                </div>
              </div>
            ))
          )}
        </div>

        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault();
            sendMessage(input);
          }}
        >
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Message the scholarship assistant"
            rows={1}
          />
          <button type="submit">Send</button>
        </form>
      </section>
    </main>
  );
}
