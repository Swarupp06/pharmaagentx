const RefillSummaryStats = ({ data }) => {
  const high = data.filter((item) => item.risk_level === "High").length;
  const medium = data.filter((item) => item.risk_level === "Medium").length;
  const low = data.filter((item) => item.risk_level === "Low").length;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
      <StatCard title="High Risk" value={high} color="red" />
      <StatCard title="Due Soon" value={medium} color="yellow" />
      <StatCard title="Stable" value={low} color="green" />
    </div>
  );
};

const StatCard = ({ title, value, color }) => {
  const colorMap = {
    red: "bg-red-50 text-red-700 border-red-200",
    yellow: "bg-yellow-50 text-yellow-700 border-yellow-200",
    green: "bg-green-50 text-green-700 border-green-200",
  };

  return (
    <div
      className={`p-6 rounded-2xl border shadow-sm ${colorMap[color]}`}
    >
      <h3 className="text-sm font-medium">{title}</h3>
      <p className="text-3xl font-bold mt-2">{value}</p>
    </div>
  );
};

export default RefillSummaryStats;