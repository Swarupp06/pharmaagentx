import API from "./axios";

export const loginUser = async (credentials) => {
  const response = await API.post("/login", credentials);

  const { access_token } = response.data;

  if (access_token) {
    localStorage.setItem("token", access_token);
  }

  return response.data;
};