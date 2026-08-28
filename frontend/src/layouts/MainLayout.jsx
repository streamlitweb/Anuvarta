import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Logo from "../components/Logo";
import Avatar from "../components/Avatar";

const NAV_ITEMS = [
  {
    to: "/matches",
    label: "Matches",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
        <path d="M12 21s-7.5-4.6-10-9.1C.4 8.1 2.2 4.5 5.8 4c2.1-.3 4 .7 6.2 3 2.2-2.3 4.1-3.3 6.2-3 3.6.5 5.4 4.1 3.8 7.9C19.5 16.4 12 21 12 21Z" />
      </svg>
    ),
  },
  {
    to: "/connections",
    label: "Connections",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
        <circle cx="8" cy="8" r="3.4" />
        <circle cx="17" cy="9.5" r="2.6" />
        <path d="M2.5 20c.6-3.4 3-5.4 5.5-5.4s4.9 2 5.5 5.4" />
        <path d="M14.8 15.4c2 .2 4 1.9 4.5 4.6" />
      </svg>
    ),
  },
  {
    to: "/requests",
    label: "Requests",
    icon: (
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
        <path d="M6 2v4M18 2v4M3.5 9h17M4 5h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z" />
        <path d="M9 14l2 2 4-4" />
      </svg>
    ),
  },
];

export default function MainLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  const handleLogout = () => {
    setMenuOpen(false);
    logout();
    navigate("/login");
  };

  const closeMenu = () => setMenuOpen(false);

  return (
    <div className="app-shell">
      <nav className="navbar">
        <div className="navbar-inner">
          <Link to="/matches" className="logo">
            <Logo size={30} />
          </Link>

          <div className="nav-links">
            {NAV_ITEMS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
              >
                {item.icon}
                <span>{item.label}</span>
              </NavLink>
            ))}
          </div>

          <div className="nav-links secondary">
            <NavLink
              to="/profile"
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              <Avatar photoUrl={user?.photoUrl} name={user?.name || user?.email} size="sm" />
              <span>Profile</span>
            </NavLink>
            <button className="nav-avatar-button" onClick={handleLogout}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" width="22" height="22">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <path d="M16 17l5-5-5-5" />
                <path d="M21 12H9" />
              </svg>
              <span>Log out</span>
            </button>
          </div>

          <button
            className="nav-menu-toggle"
            aria-label="Toggle menu"
            onClick={() => setMenuOpen((v) => !v)}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" width="24" height="24">
              {menuOpen ? (
                <path d="M6 6l12 12M18 6L6 18" />
              ) : (
                <path d="M3 6h18M3 12h18M3 18h18" />
              )}
            </svg>
          </button>
        </div>
      </nav>

      <div className={`mobile-nav-panel ${menuOpen ? "open" : ""}`}>
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={closeMenu}
            className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
          >
            {item.icon}
            <span>{item.label}</span>
          </NavLink>
        ))}
        <NavLink
          to="/profile"
          onClick={closeMenu}
          className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
        >
          <Avatar photoUrl={user?.photoUrl} name={user?.name || user?.email} size="sm" />
          <span>Profile</span>
        </NavLink>
        <button className="nav-avatar-button" onClick={handleLogout}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" width="20" height="20">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
            <path d="M16 17l5-5-5-5" />
            <path d="M21 12H9" />
          </svg>
          <span>Log out</span>
        </button>
      </div>

      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
