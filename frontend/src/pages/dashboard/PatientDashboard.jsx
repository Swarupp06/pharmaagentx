import SystemIntegrityCard from "../../components/dashboard/SystemIntegrityCard";
import RefillAutomationPanel from "../../components/dashboard/RefillAutomationPanel";

const PatientDashboard = () => {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          Patient Dashboard
        </h1>
        <p className="text-sm text-gray-500">
          Overview of your AI-powered pharmacy automation system.
        </p>
      </div>

      {/* Top Grid: Integrity + AI Agent */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
        
        {/* System Integrity Score */}
        <SystemIntegrityCard />

        {/* AI Agent Status (Keep placeholder for now) */}
        <div className="bg-white border shadow-sm rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-gray-800">
            AI Agent Status
          </h2>
          <p className="text-gray-400 mt-4 text-sm">
            Agent execution state will appear here.
          </p>
        </div>

      </div>

      {/* Full Width Refill Automation Panel */}
      <RefillAutomationPanel />

    </div>
  );
};

export default PatientDashboard;