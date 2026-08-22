import { useEffect, useState } from "react";
import { getRefillPredictions } from "../../services/refill";
import RefillSummaryStats from "./RefillSummaryStats";
import RefillTable from "./RefillTable";

const RefillAutomationPanel = () => {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refillData, setRefillData] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        const data = await getRefillPredictions();

        const enrichedData = (data || []).map(item => {
          const days = (new Date(item.estimated_refill_date) - new Date()) / (1000 * 60 * 60 * 24);
          let risk_level = "Low";
          if (days < 3) risk_level = "High";
          else if (days <= 7) risk_level = "Medium";

          return {
            ...item,
            order_id: item.id,
            medicine_name: item.medicine?.name || "Unknown",
            refill_date: new Date(item.estimated_refill_date).toLocaleDateString(),
            status: item.alert_generated ? "alert sent" : "monitoring",
            risk_level
          };
        });

        setRefillData(enrichedData);
      } catch (err) {
        console.error("Refill fetch error:", err);
        setError("Failed to load refill automation data.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="bg-white p-6 rounded-2xl shadow-sm border">
        <p className="text-gray-500">Loading refill automation...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 p-6 rounded-2xl border border-red-200 text-red-700">
        {error}
      </div>
    );
  }

  if (!refillData.length) {
    return (
      <div className="bg-white p-6 rounded-2xl shadow-sm border">
        <h2 className="text-lg font-semibold text-gray-800">
          Refill Automation Overview
        </h2>
        <p className="text-gray-500 mt-4 text-sm">
          No refill predictions available.
        </p>
      </div>
    );
  }

  return (
    <div className="mt-6">
      <h2 className="text-xl font-semibold mb-4">
        Refill Automation Overview
      </h2>

      <RefillSummaryStats data={refillData} />
      <RefillTable data={refillData} />
    </div>
  );
};

export default RefillAutomationPanel;
