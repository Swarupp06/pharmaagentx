import RiskBadge from "./RiskBadge";

const RefillTable = ({ data }) => {
  return (
    <div className="bg-white rounded-2xl shadow-sm border overflow-hidden">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 text-gray-600 uppercase text-xs">
          <tr>
            <th className="p-4 text-left">Medicine</th>
            <th className="p-4 text-left">Refill Date</th>
            <th className="p-4 text-left">Status</th>
            <th className="p-4 text-left">Risk</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item) => (
            <tr key={item.order_id} className="border-t">
              <td className="p-4 font-medium">{item.medicine_name}</td>
              <td className="p-4">{item.refill_date}</td>
              <td className="p-4 capitalize">{item.status}</td>
              <td className="p-4">
                <RiskBadge level={item.risk_level} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default RefillTable;