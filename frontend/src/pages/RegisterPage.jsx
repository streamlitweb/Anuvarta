import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Logo from "../components/Logo";
import PhotoUpload from "../components/PhotoUpload";

export default function RegisterPage() {
  const { register, uploadPhoto } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [step, setStep] = useState("account");
  const [photoError, setPhotoError] = useState("");
  const [uploading, setUploading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await register(email, password);
      setStep("photo");
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handlePhotoConfirm = async (blob) => {
    setPhotoError("");
    setUploading(true);
    try {
      await uploadPhoto(blob);
      navigate("/profile/setup");
    } catch (err) {
      setPhotoError(err.response?.data?.error || "Could not save your photo. Please try again.");
    } finally {
      setUploading(false);
    }
  };

  if (step === "photo") {
    return (
      <PhotoUpload
        title="Enroll your face"
        subtitle="This photo will be used to verify it's you every time you log in."
        onConfirm={handlePhotoConfirm}
        confirming={uploading}
        error={photoError}
      />
    );
  }

  return (
    <div className="auth-page">
      <div className="auth-brand">
        <Logo size={40} />
      </div>
      <div className="auth-card">
        <h1>Create an account</h1>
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
              minLength={8}
              required
            />
            <small>At least 8 characters, with letters and numbers.</small>
          </label>
          <button type="submit" disabled={submitting}>
            {submitting ? "Creating..." : "Continue"}
          </button>
        </form>
        <p>
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </div>
    </div>
  );
}
