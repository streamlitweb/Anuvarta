import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Logo from "../components/Logo";
import WebcamCapture from "../components/WebcamCapture";
import PhotoUpload from "../components/PhotoUpload";

export default function LoginPage() {
  const { login, uploadPhoto } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [blob, setBlob] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [needsEnrollment, setNeedsEnrollment] = useState(false);
  const [enrollError, setEnrollError] = useState("");
  const [enrolling, setEnrolling] = useState(false);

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

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const user = await login(email, password, blob);
      if (!user.faceEnrolled) {
        setNeedsEnrollment(true);
      } else {
        navigate("/matches");
      }
    } catch (err) {
      const data = err.response?.data;
      if (data?.code === "face_mismatch") {
        setError("Face didn't match — please retake your photo and try again.");
        handleRetake();
      } else {
        setError(data?.error || "Login failed.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleEnrollConfirm = async (enrollBlob) => {
    setEnrollError("");
    setEnrolling(true);
    try {
      await uploadPhoto(enrollBlob);
      navigate("/matches");
    } catch (err) {
      setEnrollError(err.response?.data?.error || "Could not save your photo. Please try again.");
    } finally {
      setEnrolling(false);
    }
  };

  if (needsEnrollment) {
    return (
      <PhotoUpload
        title="Enroll your face"
        subtitle="Your account doesn't have a face on file yet. Capture one now to continue."
        onConfirm={handleEnrollConfirm}
        confirming={enrolling}
        error={enrollError}
      />
    );
  }

  return (
    <div className="auth-page">
      <div className="auth-brand">
        <Logo size={40} />
      </div>
      <div className="auth-card">
        <h1>Log in</h1>
        <form className="auth-form" onSubmit={handleSubmit}>
          {error && <div className="error-banner">{error}</div>}
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          <label>
            Live photo
            <WebcamCapture
              onCapture={handleCapture}
              capturedPreviewUrl={previewUrl}
              onRetake={handleRetake}
            />
          </label>
          <button type="submit" disabled={submitting}>
            {submitting ? "Logging in..." : "Log in"}
          </button>
          {!blob && (
            <p className="page-subtitle" style={{ marginTop: -8 }}>
              No photo captured — this only works if your account doesn't require face
              verification yet.
            </p>
          )}
        </form>
        <p>
          Don't have an account? <Link to="/register">Register</Link>
        </p>
      </div>
    </div>
  );
}
