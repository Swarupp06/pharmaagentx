import { useEffect, useState } from "react";
import api from "../../api/axios";

export default function AiContext() {
  const [contextData, setContextData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchContext = async () => {
    setLoading(true);
    setError("");

    try {
      const res = await api.get("/ai-context/");
      setContextData(res.data);
    } catch (err) {
      setError("Failed to load AI context.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchContext();
  }, []);

  return (
    <div className="space-y-6">

      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-semibold text-gray-800">
            AI Context Viewer
          </h1>
          <p className="text-sm text-gray-500">
            See how the AI understands your health & pharmacy data
          </p>
        </div>

        <button
          onClick={fetchContext}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
        >
          Refresh
        </button>
      </div>

      {loading && (
        <p className="text-gray-500 text-sm">
          Loading AI context...
        </p>
      )}

      {error && (
        <div className="bg-red-100 text-red-600 p-3 rounded">
          {error}
        </div>
      )}

      {!loading && contextData && (
        <div className="bg-white p-6 rounded-xl shadow overflow-x-auto">
          <pre className="text-sm text-gray-700 whitespace-pre-wrap">
            {JSON.stringify(contextData, null, 2)}
          </pre>
        </div>
      )}

    </div>
  );
}