export default function RoleBadge({ role }) {
  const styles =
    role === "admin"
      ? "bg-red-100 text-red-600"
      : "bg-blue-100 text-blue-600";

  return (
    <span
      className={`px-3 py-1 text-xs font-semibold rounded-full ${styles}`}
    >
      {role?.toUpperCase()}
    </span>
  );
}