import { useEffect, useState } from "react";
import {
  useNavigate,
  useParams,
} from "react-router-dom";

import api from "../services/api";


function Applicants() {
  const { jobId } = useParams();
  const navigate = useNavigate();

  const [applications, setApplications] = useState([]);
  const [filter, setFilter] = useState("ALL");

  useEffect(() => {
    api.get(`/jobs/${jobId}/applications`)
      .then((response) => {
        setApplications(response.data);
      })
      .catch((error) => {
        console.error(
          "Failed to fetch applications:",
          error
        );
      });
  }, [jobId]);

  const filteredApplications = applications.filter(
    (application) => {
      if (filter === "ALL") {
        return true;
      }

      if (filter === "COMPLETED") {
        return (
          application.status === "SCREENING_COMPLETED"
        );
      }

      if (filter === "PENDING") {
        return (
          application.status !== "SCREENING_COMPLETED"
        );
      }

      return true;
    }
  );

  return (
    <>
      <button
        className="back-button"
        onClick={() => navigate("/")}
      >
        ← Back to jobs
      </button>

      <div className="page-header">
        <h1 className="page-title">Applicants</h1>

        <p className="page-subtitle">
          Review applicants and their screening results.
        </p>
      </div>

      <section className="card">
        <div className="filter-bar">
          <button
            className={`filter-button ${
              filter === "ALL" ? "active" : ""
            }`}
            onClick={() => setFilter("ALL")}
          >
            All
          </button>

          <button
            className={`filter-button ${
              filter === "COMPLETED" ? "active" : ""
            }`}
            onClick={() => setFilter("COMPLETED")}
          >
            Completed
          </button>

          <button
            className={`filter-button ${
              filter === "PENDING" ? "active" : ""
            }`}
            onClick={() => setFilter("PENDING")}
          >
            Pending
          </button>
        </div>

        <div className="applicant-list">
          {filteredApplications.map((application) => {
            const summary =
              application.screening_summary;

            return (
              <div
                className="applicant-row"
                key={application.application_id}
              >
                <div className="applicant-main">
                  <div className="job-title">
                    {application.candidate.name}
                  </div>

                  <div className="job-description">
                    {application.candidate.email}
                  </div>
                </div>

                <div className="applicant-summary">
                  <div className="summary-item">
                    <span>Score</span>
                    <strong>
                      {summary?.overall_score ?? "—"}
                    </strong>
                  </div>

                  <div className="summary-item">
                    <span>Interest</span>
                    <strong>
                      {summary?.interest_level ?? "—"}
                    </strong>
                  </div>

                  <div className="summary-item">
                    <span>Recommendation</span>
                    <strong>
                      {summary?.recommendation ?? "Pending"}
                    </strong>
                  </div>
                </div>

                <div className="applicant-actions">
                  <div className="status-badge">
                    {application.status}
                  </div>
                  <button
                    className="secondary-button"
                    onClick={() =>
                      navigate(
                        `/applications/${application.application_id}/screening`
                      )
                    }
                  >
                    View screening
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </>
  );
}

export default Applicants;