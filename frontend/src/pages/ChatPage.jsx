import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import * as chatService from "../services/chatService";
import * as connectionService from "../services/connectionService";
import { useAuth } from "../context/AuthContext";
import Avatar from "../components/Avatar";

export default function ChatPage() {
  const { connectionId } = useParams();
  const { user } = useAuth();
  const [messages, setMessages] = useState([]);
  const [otherUser, setOtherUser] = useState(null);
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const bottomRef = useRef(null);

  const load = useCallback(async () => {
    try {
      const data = await chatService.getMessages(connectionId);
      setMessages(data);
    } catch (err) {
      setError(err.response?.data?.error || "Could not load messages.");
    } finally {
      setLoading(false);
    }
  }, [connectionId]);

  useEffect(() => {
    connectionService
      .getConnectionsAndRequests()
      .then((data) => {
        const conn = data.connections.find((c) => String(c.id) === String(connectionId));
        setOtherUser(conn?.otherUser || null);
      })
      .catch(() => {});
  }, [connectionId]);

  useEffect(() => {
    load();
    const interval = setInterval(load, 4000);
    return () => clearInterval(interval);
  }, [load]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!draft.trim()) return;
    setSending(true);
    setError("");
    try {
      const message = await chatService.sendMessage(connectionId, draft);
      setMessages((prev) => [...prev, message]);
      setDraft("");
    } catch (err) {
      setError(err.response?.data?.error || "Could not send message.");
    } finally {
      setSending(false);
    }
  };

  if (loading) {
    return <p className="status-text">Loading chat...</p>;
  }

  return (
    <div className="chat-page">
      <div className="chat-header">
        <Link to="/connections" className="link-button back-link" aria-label="Back to connections">
          &larr;
        </Link>
        <Avatar photoUrl={otherUser?.photoUrl} name={otherUser?.name} size="sm" />
        <strong>{otherUser?.name || "Chat"}</strong>
      </div>
      {error && <div className="error-banner" style={{ margin: "0 18px" }}>{error}</div>}
      <div className="chat-messages">
        {messages.length === 0 && <p className="status-text">Say hello!</p>}
        {messages.map((m) => (
          <div
            key={m.id}
            className={`chat-bubble ${m.senderId === user?.id ? "own" : ""}`}
          >
            <p>{m.content}</p>
            <span className="chat-timestamp">
              {new Date(m.createdAt).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })}
            </span>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
      <form className="chat-input-row" onSubmit={handleSend}>
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Type a message..."
          maxLength={4000}
        />
        <button type="submit" className="primary-button" disabled={sending || !draft.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}
