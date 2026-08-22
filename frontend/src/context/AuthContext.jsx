import { createContext, useContext, useState, useEffect } from "react";
import { jwtDecode } from "jwt-decode";
import API from "../services/axios";

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("token");

    if (token) {
      try {
        // Optimistically set decoded token first for UI
        const decoded = jwtDecode(token);
        setUser(decoded);
        
        // Validate against backend
        API.get("/api/auth/me").then(res => {
          setUser(res.data);
        }).catch(error => {
          localStorage.removeItem("token");
          setUser(null);
        });
      } catch (error) {
        localStorage.removeItem("token");
        setUser(null);
      }
    }
  }, []);

  const login = (token) => {
    localStorage.setItem("token", token);
    const decoded = jwtDecode(token);
    setUser(decoded);
    
    // Fetch detailed user
    API.get("/api/auth/me").then(res => {
      setUser(res.data);
    });
  };

  const logout = () => {
    localStorage.removeItem("token");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

// This line was missing
export const useAuth = () => useContext(AuthContext);