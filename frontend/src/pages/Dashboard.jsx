import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import api from "../services/api";


function Dashboard() {
  const [jobs, setJobs] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    api.get("/jobs")
      .then((response) => {
        setJobs(response.data);
      })
      .catch((error) => {
        console.error("Failed to fetch jobs:", error);
      });
  }, []);

  return (
    <>
      <div className="page-header-row">
        <div>
          <h1 className="page-title">Hiring Dashboard</h1>

          <p className="page-subtitle">
            Manage open roles and AI screening activity.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={() => navigate("/jobs/new")}
        >
          Create job
        </button>
      </div>

      <section className="card">
        <h2 className="section-title">Open Roles</h2>

        <div className="job-list">
          {jobs.map((job) => (
            <div className="job-row" key={job.id}>
              <div>
                <div className="job-title">
                  {job.title}
                </div>

                <div className="job-description">
                  {job.description}
                </div>
              </div>

              <button
                className="secondary-button"
                onClick={() =>
                  navigate(
                    `/jobs/${job.id}/applications`
                  )
                }
              >
                View applicants
              </button>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}

export default Dashboard;