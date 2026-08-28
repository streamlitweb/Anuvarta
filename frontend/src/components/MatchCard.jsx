import { Link } from "react-router-dom";
import Avatar from "./Avatar";

export default function MatchCard({ match, onConnect, connectState }) {
  const state = connectState || { status: "idle" };

  return (
    <div className="match-card">
      <div className="match-card-header">
        <div className="match-card-identity">
          <Avatar photoUrl={match.photoUrl} name={match.name} />
          <div>
            <h3>{match.name}</h3>
            <p className="match-meta">
              {match.age} {match.locationCity ? `· ${match.locationCity}` : ""}
            </p>
          </div>
        </div>
        <div className="compatibility-badge">{match.compatibilityScore}%</div>
      </div>

      <p className="match-bio">{match.bio}</p>

      {match.commonInterests?.length > 0 && (
        <div className="interest-tags">
          {match.commonInterests.map((interest) => (
            <span key={interest} className="interest-tag">
              {interest}
            </span>
          ))}
        </div>
      )}

      {match.reasons?.length > 0 && (
        <ul className="match-reasons">
          {match.reasons.map((reason) => (
            <li key={reason}>{reason}</li>
          ))}
        </ul>
      )}

      <div className="match-card-actions">
        <Link to={`/matches/${match.userId}`} className="secondary-button">
          View details
        </Link>
        <button
          className="primary-button"
          disabled={state.status === "sent" || state.status === "sending"}
          onClick={() => onConnect(match.userId)}
        >
          {state.status === "sent"
            ? "Request sent"
            : state.status === "sending"
              ? "Sending..."
              : "Connect"}
        </button>
      </div>
      {state.status === "error" && <p className="field-error">{state.error}</p>}
    </div>
  );
}
