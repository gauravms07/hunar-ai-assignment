import { Routes, Route } from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import Applicants from "./pages/Applicants";

import "./App.css";
import ScreeningResult from "./pages/ScreeningResult";

import CreateJob from "./pages/CreateJob";


function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">AI Hiring Assistant</div>
        <div className="topbar-user">Recruiter Dashboard</div>
      </header>

      <main className="page">
        <Routes>
          <Route path="/" element={<Dashboard />} />

          <Route
            path="/jobs/new"
            element={<CreateJob />}
          />

          <Route
            path="/jobs/:jobId/applications"
            element={<Applicants />}
          />

          <Route
            path="/applications/:applicationId/screening"
            element={<ScreeningResult />}
          />
        </Routes>
      </main>
    </div>
  );
}

export default App;