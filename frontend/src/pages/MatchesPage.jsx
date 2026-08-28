import { useCallback, useEffect, useState } from "react";
import * as matchService from "../services/matchService";
import * as connectionService from "../services/connectionService";
import MatchCard from "../components/MatchCard";

export default function MatchesPage() {
  const [matches, setMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [connectStates, setConnectStates] = useState({});

  const loadMatches = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await matchService.getTopMatches();
      setMatches(data);
    } catch (err) {
      setError(err.response?.data?.error || "Could not load matches.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadMatches();
  }, [loadMatches]);

  const handleConnect = async (userId) => {
    setConnectStates((prev) => ({ ...prev, [userId]: { status: "sending" } }));
    try {
      await connectionService.sendConnectionRequest(userId);
      setConnectStates((prev) => ({ ...prev, [userId]: { status: "sent" } }));
    } catch (err) {
      setConnectStates((prev) => ({
        ...prev,
        [userId]: { status: "error", error: err.response?.data?.error || "Failed to send request." },
      }));
    }
  };

  if (loading) {
    return <p className="status-text">Finding your top matches...</p>;
  }

  if (error) {
    return (
      <div className="empty-state">
        <p className="status-text">{error}</p>
        <button className="secondary-button" onClick={loadMatches}>
          Try again
        </button>
      </div>
    );
  }

  if (matches.length === 0) {
    return (
      <div className="empty-state">
        <h2>No matches yet</h2>
        <p>
          Make sure your profile is complete and processed. New compatible members will appear
          here as they join.
        </p>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>Your Top Matches</h1>
        <p className="page-subtitle">
          Ranked by compatibility based on your interests and what you're looking for.
        </p>
      </div>
      <div className="match-grid">
        {matches.map((match) => (
          <MatchCard
            key={match.userId}
            match={match}
            onConnect={handleConnect}
            connectState={connectStates[match.userId]}
          />
        ))}
      </div>
    </div>
  );
}
