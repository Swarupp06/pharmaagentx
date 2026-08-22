import { useEffect, useState } from "react";
import api from "../../api/axios";

export default function AdminDashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [medicines, setMedicines] = useState([]);
  const [orders, setOrders] = useState([]);
  const [refills, setRefills] = useState([]);
  
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAdminData();
  }, []);

  const loadAdminData = async () => {
    setLoading(true);
    try {
      const [analyticsRes, medsRes, ordersRes, refillsRes] = await Promise.allSettled([
        api.get("/api/admin/analytics/summary"),
        api.get("/api/admin/medicines"),
        api.get("/api/admin/orders"),
        api.get("/api/admin/refills")
      ]);

      if (analyticsRes.status === "fulfilled") setAnalytics(analyticsRes.value.data);
      if (medsRes.status === "fulfilled") setMedicines(medsRes.value.data || []);
      if (ordersRes.status === "fulfilled") setOrders(ordersRes.value.data || []);
      if (refillsRes.status === "fulfilled") setRefills(refillsRes.value.data || []);
    } catch (error) {
      console.error("Admin dashboard error:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 p-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-semibold text-gray-800">Admin Dashboard</h1>
          <p className="text-sm text-gray-500">System overview and management</p>
        </div>
        <button onClick={loadAdminData} className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
          Refresh Data
        </button>
      </div>

      {loading && <p className="text-gray-500 text-sm">Loading admin dashboard...</p>}

      {!loading && (
        <>
          {/* Analytics Summary */}
          {analytics && (
            <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
              <div className="bg-white p-4 rounded-xl border shadow-sm">
                <h3 className="text-sm text-gray-500 mb-1">Total Patients</h3>
                <p className="text-2xl font-bold">{analytics.total_patients ?? 0}</p>
              </div>
              <div className="bg-white p-4 rounded-xl border shadow-sm">
                <h3 className="text-sm text-gray-500 mb-1">Total Orders</h3>
                <p className="text-2xl font-bold">{analytics.total_orders ?? 0}</p>
              </div>
              <div className="bg-white p-4 rounded-xl border shadow-sm">
                <h3 className="text-sm text-gray-500 mb-1">Pending Orders</h3>
                <p className="text-2xl font-bold text-yellow-600">{analytics.pending_orders ?? 0}</p>
              </div>
              <div className="bg-white p-4 rounded-xl border shadow-sm">
                <h3 className="text-sm text-gray-500 mb-1">Rejected Orders</h3>
                <p className="text-2xl font-bold text-red-600">{analytics.rejected_orders ?? 0}</p>
              </div>
              <div className="bg-white p-4 rounded-xl border shadow-sm">
                <h3 className="text-sm text-gray-500 mb-1">Active Medicines</h3>
                <p className="text-2xl font-bold text-green-600">{analytics.total_active_medicines ?? 0}</p>
              </div>
            </div>
          )}

          {/* Inventory */}
          <div className="bg-white p-6 rounded-xl shadow overflow-x-auto">
            <h2 className="text-lg font-semibold text-gray-700 mb-4">Inventory Management</h2>
            {medicines.length === 0 ? (
              <p className="text-gray-500 text-sm">No medicines found.</p>
            ) : (
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="py-2">Medicine</th>
                    <th>Generic Name</th>
                    <th>Brand</th>
                    <th>Category</th>
                    <th>Strength</th>
                    <th>Stock</th>
                    <th>Reorder Level</th>
                    <th>RX Req</th>
                    <th>Controlled</th>
                  </tr>
                </thead>
                <tbody>
                  {medicines.map((med) => (
                    <tr key={med.id} className="border-b">
                      <td className="py-2 font-medium">{med.name}</td>
                      <td>{med.generic_name || "-"}</td>
                      <td>{med.brand || "-"}</td>
                      <td>{med.category || "-"}</td>
                      <td>{med.strength || "-"}</td>
                      <td className={med.stock <= med.reorder_level ? "text-red-600 font-bold" : "text-green-600"}>
                        {med.stock}
                      </td>
                      <td>{med.reorder_level || "-"}</td>
                      <td>{med.prescription_required ? "Yes" : "No"}</td>
                      <td>{med.controlled_substance ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Orders */}
          <div className="bg-white p-6 rounded-xl shadow overflow-x-auto">
            <h2 className="text-lg font-semibold text-gray-700 mb-4">Order Management</h2>
            {orders.length === 0 ? (
              <p className="text-gray-500 text-sm">No orders found.</p>
            ) : (
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="py-2">Order ID</th>
                    <th>User ID</th>
                    <th>Date</th>
                    <th>Total Amount</th>
                    <th>Status</th>
                    <th>RX Verified</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => (
                    <tr key={order.id} className="border-b">
                      <td className="py-2 font-medium">#{order.id}</td>
                      <td>{order.user_id}</td>
                      <td>{new Date(order.order_date).toLocaleDateString()}</td>
                      <td>${order.total_amount?.toFixed(2)}</td>
                      <td className="capitalize">{order.status}</td>
                      <td>{order.prescription_verified ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>

          {/* Refill Alerts */}
          <div className="bg-white p-6 rounded-xl shadow overflow-x-auto">
            <h2 className="text-lg font-semibold text-gray-700 mb-4">Proactive Refill Alerts</h2>
            {refills.length === 0 ? (
              <p className="text-gray-500 text-sm">No refill alerts.</p>
            ) : (
              <table className="min-w-full text-sm">
                <thead>
                  <tr className="text-left text-gray-500 border-b">
                    <th className="py-2">Prediction ID</th>
                    <th>User ID</th>
                    <th>Medicine ID</th>
                    <th>Last Purchase</th>
                    <th>Estimated Refill</th>
                    <th>Days Supply</th>
                    <th>Alert Generated</th>
                  </tr>
                </thead>
                <tbody>
                  {refills.map((refill) => (
                    <tr key={refill.id} className="border-b">
                      <td className="py-2 font-medium">#{refill.id}</td>
                      <td>{refill.user_id}</td>
                      <td>{refill.medicine_id}</td>
                      <td>{new Date(refill.last_purchase_date).toLocaleDateString()}</td>
                      <td className="font-semibold text-blue-600">{new Date(refill.estimated_refill_date).toLocaleDateString()}</td>
                      <td>{refill.days_supply}</td>
                      <td>{refill.alert_generated ? "Yes" : "No"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </>
      )}
    </div>
  );
}