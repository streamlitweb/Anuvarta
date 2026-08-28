import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import MainLayout from "./layouts/MainLayout";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import MatchesPage from "./pages/MatchesPage";
import MatchDetailPage from "./pages/MatchDetailPage";
import RequestsPage from "./pages/RequestsPage";
import ConnectionsPage from "./pages/ConnectionsPage";
import ProfileFormPage from "./pages/ProfileFormPage";
import ChatPage from "./pages/ChatPage";
import "./App.css";

function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          <Route path="/profile/setup" element={<ProfileFormPage isSetup />} />
          <Route path="/profile" element={<ProfileFormPage />} />
          <Route path="/matches" element={<MatchesPage />} />
          <Route path="/matches/:userId" element={<MatchDetailPage />} />
          <Route path="/requests" element={<RequestsPage />} />
          <Route path="/connections" element={<ConnectionsPage />} />
          <Route path="/chats/:connectionId" element={<ChatPage />} />
        </Route>

        <Route path="/" element={<Navigate to="/matches" replace />} />
        <Route path="*" element={<Navigate to="/matches" replace />} />
      </Routes>
    </AuthProvider>
  );
}

export default App;
