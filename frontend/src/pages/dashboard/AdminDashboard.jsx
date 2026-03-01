import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../api/axios";

export default function PatientDashboard() {
  const navigate = useNavigate();

  const [summary, setSummary] = useState({
    high_risk: 0,
    due_soon: 0,
    stable: 0,
    next_refill_days: null,
    medicines: [],
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPatientData();
  }, []);

  const loadPatientData = async () => {
    try {
      const res = await api.get("/patients/summary");
      setSummary(res.data || {});
    } catch (error) {
      console.error("Patient dashboard error:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">

      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-semibold text-gray-800">
            My Health Dashboard
          </h1>
          <p className="text-sm text-gray-500">
            Overview of your AI-powered pharmacy care
          </p>
        </div>

        <button
          onClick={() => navigate("/patient/chat")}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          Ask AI Assistant
        </button>
      </div>

      {loading && (
        <p className="text-gray-500 text-sm">
          Loading your health insights...
        </p>
      )}

      {!loading && (
        <>
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">

            <div className="bg-red-50 p-6 rounded-xl border border-red-200">
              <h3 className="text-sm text-red-600 mb-2">High Risk</h3>
              <p className="text-3xl font-bold text-red-700">
                {summary.high_risk || 0}
              </p>
            </div>

            <div className="bg-yellow-50 p-6 rounded-xl border border-yellow-200">
              <h3 className="text-sm text-yellow-600 mb-2">Due Soon</h3>
              <p className="text-3xl font-bold text-yellow-700">
                {summary.due_soon || 0}
              </p>
            </div>

            <div className="bg-green-50 p-6 rounded-xl border border-green-200">
              <h3 className="text-sm text-green-600 mb-2">Stable</h3>
              <p className="text-3xl font-bold text-green-700">
                {summary.stable || 0}
              </p>
            </div>

            <div className="bg-blue-50 p-6 rounded-xl border border-blue-200">
              <h3 className="text-sm text-blue-600 mb-2">
                Next Refill
              </h3>
              <p className="text-3xl font-bold text-blue-700">
                {summary.next_refill_days !== null
                  ? `${summary.next_refill_days} days`
                  : "--"}
              </p>
            </div>

          </div>

          {/* AI Recommendation Panel */}
          <div className="bg-white p-6 rounded-xl shadow">
            <h2 className="text-lg font-semibold text-gray-700 mb-2">
              AI Recommendation
            </h2>

            {summary.high_risk > 0 ? (
              <p className="text-red-600 text-sm">
                You have medicines at high refill risk. Please consult the AI assistant or request refill.
              </p>
            ) : summary.due_soon > 0 ? (
              <p className="text-yellow-600 text-sm">
                Some medicines are due soon. Consider planning your refill.
              </p>
            ) : (
              <p className="text-green-600 text-sm">
                All your medicines are stable. No immediate action required.
              </p>
            )}
          </div>

          {/* Medicines Table */}
          <div className="bg-white p-6 rounded-xl shadow overflow-x-auto">
            <h2 className="text-lg font-semibold text-gray-700 mb-4">
              My Medicines
            </h2>

            <table className="min-w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="py-2">Medicine</th>
                  <th>Refill Date</th>
                  <th>Status</th>
                  <th>Risk</th>
                </tr>
              </thead>
              <tbody>
                {summary.medicines?.map((med, index) => (
                  <tr key={index} className="border-b">
                    <td className="py-2">{med.name}</td>
                    <td>{med.refill_date}</td>
                    <td>{med.status}</td>
                    <td>{med.risk}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

        </>
      )}
    </div>
  );
}