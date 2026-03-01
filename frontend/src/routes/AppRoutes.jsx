import { Routes, Route, Navigate } from "react-router-dom";
import ProtectedRoute from "./ProtectedRoute";
import MainLayout from "../components/layout/MainLayout";

import Login from "../pages/auth/Login";
import Register from "../pages/auth/Register";

import PatientDashboard from "../pages/dashboard/PatientDashboard";
import AdminDashboard from "../pages/dashboard/AdminDashboard";

import ChatPage from "../pages/patient/ChatPage";
import AiContext from "../pages/patient/AiContext";   // ✅ NEW

import { useAuth } from "../context/AuthContext";

export default function AppRoutes() {
  const { user } = useAuth();

  return (
    <Routes>

      {/* ================= PUBLIC ROUTES ================= */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      {/* Root Redirect */}
      <Route
        path="/"
        element={
          user ? (
            user.role === "admin" ? (
              <Navigate to="/admin" replace />
            ) : (
              <Navigate to="/dashboard" replace />
            )
          ) : (
            <Navigate to="/login" replace />
          )
        }
      />

      {/* ================= PROTECTED ROUTES ================= */}
      <Route element={<ProtectedRoute />}>
        <Route element={<MainLayout />}>

          {/* -------- PATIENT ROUTES -------- */}

          <Route
            path="/dashboard"
            element={
              user?.role === "admin"
                ? <Navigate to="/admin" replace />
                : <PatientDashboard />
            }
          />

          <Route
            path="/patient/chat"
            element={
              user?.role === "admin"
                ? <Navigate to="/admin" replace />
                : <ChatPage />
            }
          />

          <Route
            path="/patient/ai-context"
            element={
              user?.role === "admin"
                ? <Navigate to="/admin" replace />
                : <AiContext />
            }
          />

          {/* -------- ADMIN ROUTES -------- */}

          <Route
            path="/admin"
            element={
              user?.role === "admin"
                ? <AdminDashboard />
                : <Navigate to="/dashboard" replace />
            }
          />

        </Route>
      </Route>

      {/* ================= FALLBACK ================= */}
      <Route path="*" element={<Navigate to="/" replace />} />

    </Routes>
  );
}