export default function Logo({ size = 32, withWordmark = true, className = "" }) {
  return (
    <span className={`logo ${className}`}>
      <svg
        width={size}
        height={size}
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
      >
        <defs>
          <linearGradient id="logo-grad-a" x1="4" y1="34" x2="24" y2="8" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#6C63FF" />
            <stop offset="1" stopColor="#8B7CFF" />
          </linearGradient>
          <linearGradient id="logo-grad-b" x1="22" y1="8" x2="34" y2="30" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#FF5B4A" />
            <stop offset="1" stopColor="#E23558" />
          </linearGradient>
          <linearGradient id="logo-grad-c" x1="30" y1="14" x2="42" y2="34" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#2FD3E0" />
            <stop offset="1" stopColor="#2E8FE0" />
          </linearGradient>
        </defs>
        <path
          d="M22.5 8.9 L6 34"
          stroke="url(#logo-grad-a)"
          strokeWidth="5.4"
          strokeLinecap="round"
        />
        <path
          d="M22.5 8.9 L35 29.5"
          stroke="url(#logo-grad-b)"
          strokeWidth="5.4"
          strokeLinecap="round"
        />
        <path
          d="M18 34 H30.5 C35.5 34 39.5 30 39.5 25 V16"
          stroke="url(#logo-grad-c)"
          strokeWidth="5.4"
          strokeLinecap="round"
          fill="none"
        />
      </svg>
      {withWordmark && <span className="logo-wordmark">Anuvarta</span>}
    </span>
  );
}
