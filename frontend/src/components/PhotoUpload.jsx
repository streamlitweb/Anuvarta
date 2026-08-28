import { useEffect, useState } from "react";
import WebcamCapture from "./WebcamCapture";

export default function PhotoUpload({ title, subtitle, onConfirm, confirming, error }) {
  const [blob, setBlob] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleCapture = (capturedBlob) => {
    setBlob(capturedBlob);
    setPreviewUrl(URL.createObjectURL(capturedBlob));
  };

  const handleRetake = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setBlob(null);
    setPreviewUrl(null);
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1>{title}</h1>
        {subtitle && <p className="page-subtitle" style={{ textAlign: "center", marginBottom: 16 }}>{subtitle}</p>}
        {error && <div className="error-banner">{error}</div>}
        <WebcamCapture
          onCapture={handleCapture}
          capturedPreviewUrl={previewUrl}
          onRetake={handleRetake}
        />
        {blob && (
          <button
            type="button"
            className="primary-button"
            style={{ width: "100%", marginTop: 16, borderRadius: 999 }}
            disabled={confirming}
            onClick={() => onConfirm(blob)}
          >
            {confirming ? "Uploading..." : "Use this photo"}
          </button>
        )}
      </div>
    </div>
  );
}
