import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import * as profileService from "../services/profileService";

const GENDERS = ["male", "female", "non_binary", "other"];
const PREFERRED_GENDERS = ["male", "female", "non_binary", "any"];
const INTENTS = ["friendship", "dating", "life_partner", "professional_networking"];

const EMPTY_FORM = {
  name: "",
  dateOfBirth: "",
  gender: "female",
  preferredGender: "any",
  relationshipIntent: "dating",
  bio: "",
  lookingFor: "",
  interests: "",
  locationCity: "",
  locationCountry: "",
};

export default function ProfileFormPage({ isSetup = false }) {
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY_FORM);
  const [loading, setLoading] = useState(!isSetup);
  const [saving, setSaving] = useState(false);
  const [processingAi, setProcessingAi] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    if (isSetup) return;
    (async () => {
      try {
        const profile = await profileService.getMyProfile();
        setForm({
          name: profile.name || "",
          dateOfBirth: profile.dateOfBirth || "",
          gender: profile.gender || "female",
          preferredGender: profile.preferredGender || "any",
          relationshipIntent: profile.relationshipIntent || "dating",
          bio: profile.bio || "",
          lookingFor: profile.lookingFor || "",
          interests: (profile.interests || []).join(", "),
          locationCity: profile.locationCity || "",
          locationCountry: profile.locationCountry || "",
        });
      } catch (err) {
        if (err.response?.status !== 404) {
          setError(err.response?.data?.error || "Could not load profile.");
        }
      } finally {
        setLoading(false);
      }
    })();
  }, [isSetup]);

  const handleChange = (field) => (e) => {
    setForm((prev) => ({ ...prev, [field]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setNotice("");
    setSaving(true);
    try {
      const payload = {
        ...form,
        interests: form.interests
          .split(",")
          .map((i) => i.trim())
          .filter(Boolean),
      };
      await profileService.saveProfile(payload);
      setProcessingAi(true);
      try {
        await profileService.processProfileWithAi();
        await profileService.reindexProfile();
      } catch (aiErr) {
        setNotice(
          "Profile saved, but AI processing failed. You can retry from Edit Profile later."
        );
      } finally {
        setProcessingAi(false);
      }
      navigate("/matches");
    } catch (err) {
      setError(err.response?.data?.error || "Could not save profile.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <p className="status-text">Loading profile...</p>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>{isSetup ? "Set up your profile" : "Edit profile"}</h1>
        <p className="page-subtitle">
          Describe yourself naturally — our AI will understand your interests and preferences.
        </p>
      </div>
      <div className="profile-form-card">
        {error && <div className="error-banner">{error}</div>}
        {notice && <div className="error-banner">{notice}</div>}
        <form className="auth-form" onSubmit={handleSubmit}>
          <label>
            Name
            <input value={form.name} onChange={handleChange("name")} required />
          </label>
          <div className="form-row">
            <label>
              Date of birth
              <input
                type="date"
                value={form.dateOfBirth}
                onChange={handleChange("dateOfBirth")}
                required
              />
            </label>
            <label>
              Gender
              <select value={form.gender} onChange={handleChange("gender")}>
                {GENDERS.map((g) => (
                  <option key={g} value={g}>
                    {g.replace("_", " ")}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div className="form-row">
            <label>
              Preferred gender
              <select value={form.preferredGender} onChange={handleChange("preferredGender")}>
                {PREFERRED_GENDERS.map((g) => (
                  <option key={g} value={g}>
                    {g.replace("_", " ")}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Relationship intent
              <select
                value={form.relationshipIntent}
                onChange={handleChange("relationshipIntent")}
              >
                {INTENTS.map((i) => (
                  <option key={i} value={i}>
                    {i.replace("_", " ")}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <label>
            Bio
            <textarea
              rows={4}
              maxLength={2000}
              value={form.bio}
              onChange={handleChange("bio")}
              placeholder="I am a software engineer who enjoys hiking, travelling, playing badminton..."
              required
            />
          </label>
          <label>
            Interests (comma separated)
            <input
              value={form.interests}
              onChange={handleChange("interests")}
              placeholder="Technology, Hiking, Travel, Badminton, Music"
              required
            />
          </label>
          <label>
            What are you looking for in a partner?
            <textarea
              rows={4}
              maxLength={2000}
              value={form.lookingFor}
              onChange={handleChange("lookingFor")}
              placeholder="I would like to meet someone who is curious, adventurous..."
              required
            />
          </label>
          <div className="form-row">
            <label>
              City (optional)
              <input value={form.locationCity} onChange={handleChange("locationCity")} />
            </label>
            <label>
              Country (optional)
              <input value={form.locationCountry} onChange={handleChange("locationCountry")} />
            </label>
          </div>
          <button type="submit" disabled={saving}>
            {saving ? (processingAi ? "Processing with AI..." : "Saving...") : "Save profile"}
          </button>
        </form>
      </div>
    </div>
  );
}
