import { initials } from "../utils/initials";

const API_ORIGIN = (import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/api").replace(
  /\/api\/?$/,
  ""
);

function resolvePhotoUrl(photoUrl) {
  if (!photoUrl) return null;
  if (/^https?:\/\//.test(photoUrl)) return photoUrl;
  return `${API_ORIGIN}${photoUrl}`;
}

export default function Avatar({ photoUrl, name, size = "md" }) {
  const sizeClass = size === "md" ? "" : size;
  const resolved = resolvePhotoUrl(photoUrl);

  if (resolved) {
    return (
      <img
        className={`avatar avatar-photo ${sizeClass}`.trim()}
        src={resolved}
        alt={name || "Profile photo"}
      />
    );
  }

  return <span className={`avatar ${sizeClass}`.trim()}>{initials(name)}</span>;
}
