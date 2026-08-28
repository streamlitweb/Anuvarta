import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import * as matchService from "../services/matchService";
import * as connectionService from "../services/connectionService";
import Avatar from "../components/Avatar";

export default function MatchDetailPage() {
  const { userId } = useParams();
  const navigate = useNavigate();
  const [match, setMatch] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [connectState, setConnectState] = useState({ status: "idle" });

  const loadMatch = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await matchService.getMatchDetail(userId);
      setMatch(data);
    } catch (err) {
      setError(err.response?.data?.error || "Could not load this match.");
    } finally {
      setLoading(false);
    }
  }, [userId]);

  useEffect(() => {
    loadMatch();
  }, [loadMatch]);

  const handleConnect = async () => {
    setConnectState({ status: "sending" });
    try {
      await connectionService.sendConnectionRequest(Number(userId));
      setConnectState({ status: "sent" });
    } catch (err) {
      setConnectState({
        status: "error",
        error: err.response?.data?.error || "Failed to send request.",
      });
    }
  };

  if (loading) {
    return <p className="status-text">Loading match details...</p>;
  }

  if (error || !match) {
    return (
      <div className="empty-state">
        <p className="status-text">{error || "Match not found."}</p>
        <Link to="/matches" className="secondary-button">
          Back to matches
        </Link>
      </div>
    );
  }

  return (
    <div className="match-detail">
      <button className="link-button back-link" onClick={() => navigate("/matches")}>
        &larr; Back to matches
      </button>

      <div className="match-detail-header">
        <div className="match-card-identity">
          <Avatar photoUrl={match.photoUrl} name={match.name} size="lg" />
          <div>
            <h1>{match.name}</h1>
            <p className="match-meta">
              {match.age} {match.locationCity ? `· ${match.locationCity}` : ""}
            </p>
          </div>
        </div>
        <div className="compatibility-badge large">{match.compatibilityScore}%</div>
      </div>

      <section className="match-detail-section">
        <h2>About</h2>
        <p>{match.bio}</p>
      </section>

      <section className="match-detail-section">
        <h2>Compatibility breakdown</h2>
        <div className="score-breakdown">
          <div className="score-row">
            <span>Overall compatibility</span>
            <strong>{match.compatibilityScore}%</strong>
          </div>
          <div className="score-row">
            <span>Preference match</span>
            <strong>{match.preferenceMatch}%</strong>
          </div>
          <div className="score-row">
            <span>Interest similarity</span>
            <strong>{match.interestSimilarity}%</strong>
          </div>
        </div>
      </section>

      {match.commonInterests?.length > 0 && (
        <section className="match-detail-section">
          <h2>Shared interests</h2>
          <div className="interest-tags">
            {match.commonInterests.map((interest) => (
              <span key={interest} className="interest-tag">
                {interest}
              </span>
            ))}
          </div>
        </section>
      )}

      {match.reasons?.length > 0 && (
        <section className="match-detail-section">
          <h2>Why this match</h2>
          <ul className="match-reasons">
            {match.reasons.map((reason) => (
              <li key={reason}>{reason}</li>
            ))}
          </ul>
        </section>
      )}

      <button
        className="primary-button"
        disabled={connectState.status === "sent" || connectState.status === "sending"}
        onClick={handleConnect}
      >
        {connectState.status === "sent"
          ? "Request sent"
          : connectState.status === "sending"
            ? "Sending..."
            : "Send connection request"}
      </button>
      {connectState.status === "error" && <p className="field-error">{connectState.error}</p>}
    </div>
  );
}
