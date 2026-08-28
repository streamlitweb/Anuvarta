import { useCallback, useEffect, useState } from "react";
import * as connectionService from "../services/connectionService";
import Avatar from "../components/Avatar";

export default function RequestsPage() {
  const [incoming, setIncoming] = useState([]);
  const [outgoing, setOutgoing] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionState, setActionState] = useState({});

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await connectionService.getConnectionsAndRequests();
      setIncoming(data.incomingRequests);
      setOutgoing(data.outgoingRequests);
    } catch (err) {
      setError(err.response?.data?.error || "Could not load connection requests.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const runAction = async (requestId, action) => {
    setActionState((prev) => ({ ...prev, [requestId]: "pending" }));
    try {
      await action(requestId);
      await load();
    } catch (err) {
      setActionState((prev) => ({
        ...prev,
        [requestId]: err.response?.data?.error || "Action failed.",
      }));
    }
  };

  if (loading) {
    return <p className="status-text">Loading requests...</p>;
  }

  if (error) {
    return <p className="status-text">{error}</p>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Connection Requests</h1>
      </div>

      <section className="request-section">
        <h2>Incoming</h2>
        {incoming.length === 0 ? (
          <p className="status-text">No incoming requests right now.</p>
        ) : (
          <div className="request-list">
            {incoming.map((req) => (
              <div key={req.id} className="request-row">
                <div className="request-row-identity">
                  <Avatar photoUrl={req.sender?.photoUrl} name={req.sender?.name} size="sm" />
                  <div>
                    <strong>{req.sender?.name || `User #${req.senderId}`}</strong>
                    <p className="match-meta">{req.sender?.age}</p>
                  </div>
                </div>
                <div className="request-actions">
                  <button
                    className="primary-button"
                    disabled={actionState[req.id] === "pending"}
                    onClick={() => runAction(req.id, connectionService.acceptRequest)}
                  >
                    Accept
                  </button>
                  <button
                    className="secondary-button"
                    disabled={actionState[req.id] === "pending"}
                    onClick={() => runAction(req.id, connectionService.declineRequest)}
                  >
                    Decline
                  </button>
                </div>
                {typeof actionState[req.id] === "string" && actionState[req.id] !== "pending" && (
                  <p className="field-error">{actionState[req.id]}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="request-section">
        <h2>Sent</h2>
        {outgoing.length === 0 ? (
          <p className="status-text">You haven't sent any requests yet.</p>
        ) : (
          <div className="request-list">
            {outgoing.map((req) => (
              <div key={req.id} className="request-row">
                <div className="request-row-identity">
                  <Avatar photoUrl={req.receiver?.photoUrl} name={req.receiver?.name} size="sm" />
                  <div>
                    <strong>{req.receiver?.name || `User #${req.receiverId}`}</strong>
                    <p className="match-meta">Pending</p>
                  </div>
                </div>
                <div className="request-actions">
                  <button
                    className="secondary-button"
                    disabled={actionState[req.id] === "pending"}
                    onClick={() => runAction(req.id, connectionService.cancelRequest)}
                  >
                    Cancel
                  </button>
                </div>
                {typeof actionState[req.id] === "string" && actionState[req.id] !== "pending" && (
                  <p className="field-error">{actionState[req.id]}</p>
                )}
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
