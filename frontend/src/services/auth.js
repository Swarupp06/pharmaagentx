import API from "./axios";

export const loginUser = async (credentials) => {
  const formData = new URLSearchParams();
  formData.append("username", credentials.email);
  formData.append("password", credentials.password);

  const response = await API.post("/api/auth/login", formData, {
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
  });

  const { access_token } = response.data;

  if (access_token) {
    localStorage.setItem("token", access_token);
  }

  return response.data;
};