import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Kiosk from "./Kiosk";
import Login from "./Login";
import Dashboard from "./Dashboard";
import { isLoggedIn } from "./api";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/kiosk" element={<Kiosk />} />
        <Route path="/login" element={<Login />} />
        <Route path="/" element={isLoggedIn() ? <Dashboard /> : <Navigate to="/login" replace />} />
      </Routes>
    </BrowserRouter>
  );
}