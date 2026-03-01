const riskStyles = {
  High: "bg-red-100 text-red-700 border-red-200",
  Medium: "bg-yellow-100 text-yellow-700 border-yellow-200",
  Low: "bg-green-100 text-green-700 border-green-200",
};

const RiskBadge = ({ level }) => {
  return (
    <span
      className={`px-3 py-1 text-xs font-semibold rounded-full border ${
        riskStyles[level] || "bg-gray-100 text-gray-700 border-gray-200"
      }`}
    >
      {level}
    </span>
  );
};

export default RiskBadge;