import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Navbar } from "./components/UI/Navbar";
import Landing from "./pages/Landing";
import Candidates from "./pages/Candidates";
import Vote from "./pages/Vote";
import Results from "./pages/Results";
import Login from "./pages/Auth/Login";
import OTPVerify from "./pages/Auth/OTPVerify";
import FaceVerify from "./pages/Auth/FaceVerify";
import AdminDashboard from "./pages/Admin/AdminDashboard";
import ElectionManager from "./pages/Admin/ElectionManager";
import CandidateManager from "./pages/Admin/CandidateManager";
import VoterManager from "./pages/Admin/VoterManager";
import AuditLog from "./pages/Admin/AuditLog";
import { ToastProvider } from "./components/UI/ToastProvider";

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-bg text-textPrimary">
        <Navbar />
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/candidates" element={<Candidates />} />
          <Route path="/vote" element={<Vote />} />
          <Route path="/results" element={<Results />} />
          <Route path="/auth/login" element={<Login />} />
          <Route path="/auth/otp" element={<OTPVerify />} />
          <Route path="/auth/face" element={<FaceVerify />} />
          <Route path="/admin" element={<AdminDashboard />} />
          <Route path="/admin/elections" element={<ElectionManager />} />
          <Route path="/admin/candidates" element={<CandidateManager />} />
          <Route path="/admin/voters" element={<VoterManager />} />
          <Route path="/admin/audit" element={<AuditLog />} />
        </Routes>
        <ToastProvider />
      </div>
    </BrowserRouter>
  );
}
