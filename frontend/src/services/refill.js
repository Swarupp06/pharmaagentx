import api from "./axios";

export const getRefillPredictions = async (patientId) => {
  const response = await api.get("/refill/predict", {
    params: { patient_id: patientId },
  });
  return response.data;
};