import api from "./axios";

export const getRefillPredictions = async () => {
  const response = await api.get("/api/patient/refill-predictions");
  return response.data;
};
