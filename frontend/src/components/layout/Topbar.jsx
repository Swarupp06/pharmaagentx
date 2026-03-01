import { useAuth } from "../../context/AuthContext";
import RoleBadge from "./RoleBadge";

export default function Topbar() {
  const { user, logout } = useAuth();

  return (
    <header className="flex justify-between items-center bg-white shadow px-6 py-4">
      <h1 className="text-lg font-semibold text-gray-700">
        PharmaAgentX Dashboard
      </h1>

      <div className="flex items-center gap-4">
        <RoleBadge role={user?.role} />
        <button
          onClick={logout}
          className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg text-sm"
        >
          Logout
        </button>
      </div>
    </header>
  );
}