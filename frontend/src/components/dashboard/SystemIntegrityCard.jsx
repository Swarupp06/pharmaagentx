import { useEffect, useState } from "react";
import axios from "../../services/axios";

export default function SystemIntegrityCard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchIntegrityScore = async () => {
      try {
        // Fallback static data since /system/integrity backend endpoint is deprecated
        await new Promise(resolve => setTimeout(resolve, 500));
        setData({
          classification: "UNAVAILABLE",
          integrity_score: "--",
          explanation: {
            telemetry: "Not configured",
            status: "Telemetry endpoint disabled"
          }
        });
      } catch (err) {
        setError("Failed to load system integrity data.");
      } finally {
        setLoading(false);
      }
    };

    fetchIntegrityScore();
  }, []);

  const getColor = (classification) => {
    switch (classification) {
      case "STABLE":
        return "text-green-600 bg-green-50 border-green-200";
      case "WARNING":
        return "text-yellow-600 bg-yellow-50 border-yellow-200";
      case "CRITICAL":
        return "text-red-600 bg-red-50 border-red-200";
      default:
        return "text-gray-600 bg-gray-50 border-gray-200";
    }
  };

  if (loading) {
    return (
      <div className="bg-white shadow-sm border rounded-2xl p-6">
        <p className="text-gray-500 animate-pulse">
          Loading system integrity...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white shadow-sm border rounded-2xl p-6">
        <p className="text-red-600 font-medium">{error}</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="bg-white shadow-sm border rounded-2xl p-6">
        <p className="text-gray-500">No integrity data available.</p>
      </div>
    );
  }

  return (
    <div className="bg-white shadow-sm border rounded-2xl p-6 transition hover:shadow-md">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-800">
          System Integrity
        </h2>
        <span
          className={`px-3 py-1 text-sm font-medium rounded-full border ${getColor(
            data.classification
          )}`}
        >
          {data.classification}
        </span>
      </div>

      <div className="mt-6 flex items-end gap-3">
        <span className="text-4xl font-bold text-gray-900">
          {data.integrity_score}
        </span>
        <span className="text-gray-500 text-sm">/ 100</span>
      </div>

      {data.explanation && (
        <div className="mt-5 text-sm text-gray-600 space-y-2 border-t pt-4">
          {Object.entries(data.explanation).map(([key, value]) => (
            <div key={key} className="flex justify-between">
              <span className="capitalize text-gray-500">
                {key.replace(/_/g, " ")}
              </span>
              <span className="font-medium text-gray-800">{value}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}