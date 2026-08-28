import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import * as connectionService from "../services/connectionService";
import Avatar from "../components/Avatar";

export default function ConnectionsPage() {
  const [connections, setConnections] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await connectionService.getConnectionsAndRequests();
      setConnections(data.connections);
    } catch (err) {
      setError(err.response?.data?.error || "Could not load connections.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return <p className="status-text">Loading connections...</p>;
  }

  if (error) {
    return <p className="status-text">{error}</p>;
  }

  if (connections.length === 0) {
    return (
      <div className="empty-state">
        <h2>No connections yet</h2>
        <p>Accepted connection requests will show up here, ready to chat.</p>
        <Link to="/matches" className="secondary-button">
          Browse matches
        </Link>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>Connections</h1>
      </div>
      <div className="request-list">
        {connections.map((conn) => (
          <div key={conn.id} className="request-row">
            <div className="request-row-identity">
              <Avatar photoUrl={conn.otherUser?.photoUrl} name={conn.otherUser?.name} size="sm" />
              <div>
                <strong>{conn.otherUser?.name || "User"}</strong>
                <p className="match-meta">{conn.otherUser?.age}</p>
              </div>
            </div>
            <Link to={`/chats/${conn.id}`} className="primary-button" style={{ flex: "none" }}>
              Chat
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
