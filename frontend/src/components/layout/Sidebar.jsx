import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

export default function Sidebar() {
  const { user } = useAuth();

  const linkClass =
    "block px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-50 transition";

  return (
    <aside className="w-64 bg-white shadow-lg h-screen p-5 hidden md:block">
      
      <h2 className="text-xl font-bold text-blue-700 mb-8">
        PharmaAgentX
      </h2>

      <nav className="space-y-3">

        {/* ================= PATIENT LINKS ================= */}
        {user?.role === "patient" && (
          <>
            <NavLink
              to="/dashboard"
              className={({ isActive }) =>
                `${linkClass} ${isActive ? "bg-blue-100 text-blue-700" : ""}`
              }
            >
              Dashboard
            </NavLink>

            <NavLink
              to="/patient/chat"
              className={({ isActive }) =>
                `${linkClass} ${isActive ? "bg-blue-100 text-blue-700" : ""}`
              }
            >
              AI Assistant
            </NavLink>

            <NavLink
              to="/patient/ai-context"
              className={({ isActive }) =>
                `${linkClass} ${isActive ? "bg-blue-100 text-blue-700" : ""}`
              }
            >
              AI Context
            </NavLink>
          </>
        )}

        {/* ================= ADMIN LINKS ================= */}
        {user?.role === "admin" && (
          <>
            <NavLink
              to="/admin"
              className={({ isActive }) =>
                `${linkClass} ${isActive ? "bg-blue-100 text-blue-700" : ""}`
              }
            >
              Admin Dashboard
            </NavLink>
          </>
        )}

      </nav>
    </aside>
  );
}