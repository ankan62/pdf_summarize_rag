
import { useState, useRef, useEffect } from "react";
import axios from "axios";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";


import {
  FileText,
  Plus,
  MessageSquare,
  Settings,
  UploadCloud,
  Send,
  PanelLeftClose,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  Loader2,
  X,
  Bot,
  User,
} from "lucide-react";

import "./App.css";

const API_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:5000"
).replace(/\/$/, "");

const suggestions = [
  "Summarize this document",
  "Explain the key concepts",
  "Find important information",
];

function App() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);

  // Upload states
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadedDoc, setUploadedDoc] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [isDragging, setIsDragging] = useState(false);

  // Chat states
  const [asking, setAsking] = useState(false);
  const [chatError, setChatError] = useState("");

  const fileInputRef = useRef(null);
  const chatEndRef = useRef(null);

  // Auto-scroll to latest message
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, asking]);

  // Validate PDF
  const handleFile = (file) => {
    setError("");
    setSuccess("");

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF file.");
      return;
    }

    setSelectedFile(file);
  };

  // Upload PDF to Flask
  const handleUpload = async () => {
    if (!selectedFile || uploading) return;

    const formData = new FormData();
    formData.append("file", selectedFile);

    setUploading(true);
    setError("");
    setSuccess("");
    setProgress(0);

    try {
      const response = await axios.post(
        `${API_URL}/upload`,
        formData,
        {
          onUploadProgress: (event) => {
            if (event.total) {
              const percent = Math.round(
                (event.loaded * 100) / event.total
              );
              setProgress(percent);
            }
          },
        }
      );

      setUploadedDoc(response.data);
      setMessages([]);
      setChatError("");
      setSuccess(response.data.message);
      setSelectedFile(null);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }

    } catch (err) {
      setError(
        err.response?.data?.error ||
        "Upload failed. Please check your Flask backend."
      );
    } finally {
      setUploading(false);
    }
  };

  // Ask question from PDF
  const sendQuestion = async (question = message) => {
    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || !uploadedDoc || asking) return;

    setMessage("");
    setChatError("");

    // Show user message immediately
    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: trimmedQuestion,
      },
    ]);

    setAsking(true);

    try {
      const response = await axios.post(
        `${API_URL}/ask`,
        {
          question: trimmedQuestion,
        }
      );

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.data.answer,
        },
      ]);

    } catch (err) {
      setChatError(
        err.response?.data?.error ||
        "Something went wrong. Please try again."
      );
    } finally {
      setAsking(false);
    }
  };

  // Enter to send
  const handleKeyDown = (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      sendQuestion();
    }
  };

  // Drag and drop
  const handleDrop = (event) => {
    event.preventDefault();
    setIsDragging(false);

    const file = event.dataTransfer.files[0];
    handleFile(file);
  };

  const resetUpload = () => {
    setSelectedFile(null);
    setError("");
    setSuccess("");

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  // Start new conversation
  const handleNewChat = () => {
    setMessages([]);
    setMessage("");
    setChatError("");
  };

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="logo">
          <div className="logo-icon">
            <FileText size={21} />
          </div>
          <span>DocuMind</span>
        </div>

        <button className="new-chat" onClick={handleNewChat}>
          <Plus size={18} />
          New conversation
        </button>

        <div className="sidebar-section">
          <p className="section-title">WORKSPACE</p>

          <div className="sidebar-item active">
            <MessageSquare size={17} />
            Chat with PDF
          </div>

          <div className="sidebar-item">
            <FileText size={17} />
            My documents
          </div>
        </div>

        <div className="sidebar-section">
          <p className="section-title">YOUR DOCUMENTS</p>

          {uploadedDoc ? (
            <div className="recent-chat">
              <FileText size={15} />
              <span>{uploadedDoc.filename}</span>
            </div>
          ) : (
            <p className="empty-docs">No documents uploaded</p>
          )}
        </div>

        <div className="sidebar-bottom">
          <div className="profile">
            <div className="avatar">U</div>
            <div>
              <p>Your Workspace</p>
              <span>Personal account</span>
            </div>
            <Settings size={18} />
          </div>
        </div>

      </aside>

      {/* Main */}
      <main className="main">

        <header className="topbar">
          <div className="topbar-left">
            <PanelLeftClose size={19} />
            <span>Chat with PDF</span>
          </div>

          <div className="status">
            <span className="status-dot"></span>
            AI Assistant
          </div>
        </header>

        <section className="chat-area">

          {!uploadedDoc ? (

            /* Welcome and Upload Screen */
            <div className="welcome">

              <div className="welcome-icon">
                <Sparkles size={27} />
              </div>

              <h1>
                Your documents, <span>understood.</span>
              </h1>

              <p>
                Upload a PDF and start a conversation.
                Ask questions, explore ideas and understand
                your documents faster.
              </p>

              <div
                className={`upload-box ${isDragging ? "dragging" : ""}`}
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={handleDrop}
              >

                <div className="upload-icon">
                  <UploadCloud size={29} />
                </div>

                <h3>Upload your document</h3>

                <p>
                  Drag and drop your PDF here, or browse files.
                </p>

                <input
                  type="file"
                  accept=".pdf,application/pdf"
                  ref={fileInputRef}
                  hidden
                  onChange={(e) => handleFile(e.target.files[0])}
                />

                <button
                  className="upload-button"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                >
                  Browse files
                </button>

                <span className="upload-note">
                  PDF documents only
                </span>

              </div>

              {selectedFile && (
                <div className="file-preview">
                  <FileText size={20} color="#6957db" />

                  <div className="file-info">
                    <strong>{selectedFile.name}</strong>
                    <span>
                      {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </span>
                  </div>

                  {!uploading && (
                    <button onClick={resetUpload} className="remove-file">
                      <X size={17} />
                    </button>
                  )}
                </div>
              )}

              {selectedFile && (
                <button
                  className="process-button"
                  onClick={handleUpload}
                  disabled={uploading}
                >
                  {uploading ? (
                    <>
                      <Loader2 size={17} className="spin" />
                      Processing... {progress}%
                    </>
                  ) : (
                    <>
                      <UploadCloud size={17} />
                      Upload and process PDF
                    </>
                  )}
                </button>
              )}

              {uploading && (
                <div className="progress-track">
                  <div
                    className="progress-fill"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              )}

              {success && (
                <div className="upload-message success">
                  <CheckCircle2 size={18} />
                  <span>{success}</span>
                </div>
              )}

              {error && (
                <div className="upload-message error">
                  <AlertCircle size={18} />
                  <span>{error}</span>
                </div>
              )}

            </div>

          ) : (

            /* Conversation Screen */
            <div className="conversation">

              {messages.length === 0 ? (
                <div className="chat-empty">

                  <div className="welcome-icon">
                    <Sparkles size={27} />
                  </div>

                  <h2>Your PDF is ready!</h2>

                  <p>
                    I've processed <strong>{uploadedDoc.filename}</strong>.
                    What would you like to know?
                  </p>

                  <div className="suggestion-list">
                    {suggestions.map((suggestion) => (
                      <button
                        key={suggestion}
                        onClick={() => sendQuestion(suggestion)}
                        disabled={asking}
                      >
                        {suggestion}
                      </button>
                    ))}
                  </div>

                </div>
              ) : (

                <div className="message-list">

                  {messages.map((msg, index) => (
                    <div
                      key={index}
                      className={`message-row ${msg.role}`}
                    >

                      <div className="message-avatar">
                        {msg.role === "user" ? (
                          <User size={18} />
                        ) : (
                          <Bot size={19} />
                        )}
                      </div>

                      <div className="message-content">
                        <span className="message-sender">
                          {msg.role === "user" ? "You" : "DocuMind"}
                        </span>

                        <div className="message-bubble">
                        {msg.role === "assistant" ? (
                          <ReactMarkdown
                            remarkPlugins={[remarkGfm]}
                            components={{
                              code({ children, className, ...props }) {
                                const match = /language-(\w+)/.exec(className || "");
                                const isBlock = Boolean(match);

                                return isBlock ? (
                                  <SyntaxHighlighter
                                    style={oneDark}
                                    language={match[1]}
                                    PreTag="div"
                                  >
                                    {String(children).replace(/\n$/, "")}
                                  </SyntaxHighlighter>
                                ) : (
                                  <code {...props}>{children}</code>
                                );
                              },
                            }}
                          >
                            {msg.content}
                          </ReactMarkdown>
                        ) : (
                          msg.content
                        )}
                      </div>
                      </div>

                    </div>
                  ))}

                  {asking && (
                    <div className="message-row assistant">
                      <div className="message-avatar">
                        <Bot size={19} />
                      </div>

                      <div className="message-content">
                        <span className="message-sender">DocuMind</span>

                        <div className="message-bubble typing">
                          <Loader2 size={17} className="spin" />
                          Thinking...
                        </div>
                      </div>
                    </div>
                  )}

                  <div ref={chatEndRef} />

                </div>

              )}

              {chatError && (
                <div className="upload-message error chat-error">
                  <AlertCircle size={18} />
                  <span>{chatError}</span>
                </div>
              )}

            </div>

          )}

        </section>

        {/* Chat Input */}
        <div className="input-area">

          <div className="chat-input">

            <input
              type="text"
              placeholder={
                uploadedDoc
                  ? "Ask anything about your PDF..."
                  : "Upload a PDF to start asking questions..."
              }
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={!uploadedDoc || asking}
            />

            <button
              className="send-button"
              onClick={() => sendQuestion()}
              disabled={!uploadedDoc || !message.trim() || asking}
            >
              {asking ? (
                <Loader2 size={18} className="spin" />
              ) : (
                <Send size={18} />
              )}
            </button>

          </div>

          <p>AI can make mistakes. Verify important information.</p>

        </div>

      </main>
    </div>
  );
}

export default App;
