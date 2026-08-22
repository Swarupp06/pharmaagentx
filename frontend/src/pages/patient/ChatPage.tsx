import { useState, useRef, useEffect } from "react";
import api from "../../api/axios";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  trace_url?: string | null;
}

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [orders, setOrders] = useState<any[]>([]);
  const [selectedOrderId, setSelectedOrderId] = useState<number | "">("");

  const bottomRef = useRef<HTMLDivElement | null>(null);
  const recognitionRef = useRef<any>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  useEffect(() => {
    api.get("/api/patient/orders").then(res => setOrders(res.data)).catch(err => console.error("Failed to load orders:", err));
  }, []);

  // 🎤 Speech Recognition
  useEffect(() => {
    const SpeechRecognition =
      (window as any).SpeechRecognition ||
      (window as any).webkitSpeechRecognition;

    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = "en-US";

      recognition.onresult = (event: any) => {
        const transcript = event.results[0][0].transcript;
        setInput(transcript);
        setIsListening(false);
      };

      recognition.onerror = () => setIsListening(false);
      recognition.onend = () => setIsListening(false);

      recognitionRef.current = recognition;
    }
  }, []);

  const startListening = () => {
    if (!recognitionRef.current) {
      alert("Speech Recognition not supported in this browser");
      return;
    }

    setIsListening(true);
    recognitionRef.current.start();
  };

  const speak = (text: string) => {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    speechSynthesis.speak(utterance);
  };

  // ================================
  // 💬 SEND TEXT MESSAGE
  // ================================
  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: input,
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const res = await api.post("/api/chat", {
        message: input,
      });

      const aiText = res.data.message;

      const aiMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: aiText,
        trace_url: res.data.trace_url ?? null,
      };

      setMessages((prev) => [...prev, aiMessage]);
      speak(aiText);

    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 2).toString(),
          role: "assistant",
          content: "Server error. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
      setInput("");
    }
  };

  // ================================
  // 📸 UPLOAD PRESCRIPTION
  // ================================
  const handlePrescriptionUpload = async (
    e: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!selectedOrderId) {
      alert("Please select an order before uploading.");
      e.target.value = "";
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);

    try {
      const res = await api.post(
        `/api/upload/prescription/${selectedOrderId}`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          role: "assistant",
          content: `✅ ${res.data.message}\nFile saved at: ${res.data.path}`,
        },
      ]);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Upload failed.");
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  return (
    <div style={{ padding: "24px", height: "100%" }}>
      <h2 style={{ fontSize: "22px", fontWeight: 600, marginBottom: "16px" }}>
        AI Medical Assistant (Voice + Prescription Upload)
      </h2>

      {/* ================= CHAT WINDOW ================= */}
      <div
        style={{
          background: "#ffffff",
          padding: "16px",
          borderRadius: "12px",
          height: "55vh",
          overflowY: "auto",
          boxShadow: "0 2px 10px rgba(0,0,0,0.08)",
        }}
      >
        {messages.length === 0 && (
          <p style={{ color: "#6b7280" }}>
            Start chatting or upload a prescription.
          </p>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            style={{
              display: "flex",
              justifyContent:
                msg.role === "user" ? "flex-end" : "flex-start",
              marginBottom: "12px",
            }}
          >
            <div
              style={{
                backgroundColor:
                  msg.role === "user" ? "#2563eb" : "#e5e7eb",
                color:
                  msg.role === "user" ? "#ffffff" : "#111827",
                padding: "10px 16px",
                borderRadius: "16px",
                maxWidth: "70%",
                fontSize: "14px",
                whiteSpace: "pre-wrap",
              }}
            >
              {msg.content}
              {msg.trace_url && (
                <div style={{ marginTop: "8px" }}>
                  <a
                    href={msg.trace_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ color: "#2563eb", fontSize: "12px", textDecoration: "underline" }}
                  >
                    View Langfuse Trace
                  </a>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ color: "#6b7280", fontSize: "14px" }}>
            AI is typing...
          </div>
        )}

        {uploading && (
          <div style={{ color: "#6b7280", fontSize: "14px" }}>
            Processing prescription...
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* ================= INPUT AREA ================= */}
      <div style={{ marginTop: "16px", display: "flex", gap: "8px" }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          placeholder="Type or use mic..."
          style={{
            flex: 1,
            padding: "10px",
            borderRadius: "8px",
            border: "1px solid #d1d5db",
          }}
        />

        {/* 🎤 Mic */}
        <button
          onClick={startListening}
          style={{
            background: isListening ? "red" : "#111827",
            color: "#ffffff",
            padding: "10px 14px",
            borderRadius: "8px",
            border: "none",
            cursor: "pointer",
          }}
        >
          {isListening ? "Listening..." : "🎤"}
        </button>

        {/* 📤 Send */}
        <button
          onClick={sendMessage}
          disabled={loading}
          style={{
            background: "#2563eb",
            color: "#ffffff",
            padding: "10px 18px",
            borderRadius: "8px",
            border: "none",
            cursor: "pointer",
          }}
        >
          Send
        </button>
      </div>

      {/* 📸 Prescription Upload */}
      <div style={{ marginTop: "16px", display: "flex", gap: "8px", alignItems: "center" }}>
        <select
          value={selectedOrderId}
          onChange={(e) => setSelectedOrderId(Number(e.target.value))}
          style={{ padding: "10px", borderRadius: "8px", border: "1px solid #d1d5db" }}
        >
          <option value="">-- Select Order --</option>
          {orders.map(o => (
            <option key={o.id} value={o.id}>Order #{o.id} ({new Date(o.order_date).toLocaleDateString()})</option>
          ))}
        </select>

        <label
          style={{
            display: "inline-block",
            padding: "10px 14px",
            background: "#16a34a",
            color: "#ffffff",
            borderRadius: "8px",
            cursor: "pointer",
          }}
        >
          📸 Upload Prescription
          <input
            type="file"
            accept="image/*,.pdf,.webp"
            onChange={handlePrescriptionUpload}
            style={{ display: "none" }}
          />
        </label>
      </div>
    </div>
  );
}