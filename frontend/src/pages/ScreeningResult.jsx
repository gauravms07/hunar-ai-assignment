import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import api from "../services/api";


function ScreeningResult() {
  const { applicationId } = useParams();
  const navigate = useNavigate();

  const [data, setData] = useState(null);
  const [starting, setStarting] = useState(false);
  const [startError, setStartError] = useState("");
  const [syncing, setSyncing] = useState(false);

  useEffect(() => {
    api.get(`/applications/${applicationId}/screening`)
      .then((response) => {
        setData(response.data);
      })
      .catch((error) => {
        console.error(
          "Failed to fetch screening result:",
          error
        );
      });
  }, [applicationId]);

  const startScreening = async () => {
    setStarting(true);
    setStartError("");

    try {
      await api.post(
        `/applications/${applicationId}/screen`,
        {
          custom_data: {},
        }
      );

      const response = await api.get(
        `/applications/${applicationId}/screening`
      );

      setData(response.data);
    } catch (error) {
      console.error(
        "Failed to start screening:",
        error
      );

      setStartError(
        error.response?.data?.detail ||
        "Unable to start screening."
      );
    } finally {
      setStarting(false);
    }
  };

  const syncScreening = async () => {
    if (!data.screening_call?.id) {
      return;
    }

    setSyncing(true);

    try {
      await api.post(
        `/screening-calls/${data.screening_call.id}/sync`
      );

      const response = await api.get(
        `/applications/${applicationId}/screening`
      );

      setData(response.data);
    } catch (error) {
      console.error(
        "Failed to sync screening:",
        error
      );
    } finally {
      setSyncing(false);
    }
  };

  if (!data) {
    return <div>Loading screening result...</div>;
  }

  const result = data.screening_call?.result;
  const hasScreeningCall = Boolean(data.screening_call);

  return (
    <>
      <button
        className="back-button"
        onClick={() => navigate(-1)}
      >
        ← Back to applicants
      </button>

      <div className="page-header">
        <h1 className="page-title">
          {data.candidate.name}
        </h1>

        <p className="page-subtitle">
          {data.job.title}
        </p>
      </div>

      {!hasScreeningCall && (
        <section className="card">
          <h2 className="section-title">
            Start AI Screening
          </h2>

          <p className="page-subtitle">
            This candidate has not been screened yet.
          </p>

          <button
            className="secondary-button"
            onClick={startScreening}
            disabled={starting}
          >
            {starting
              ? "Starting..."
              : "Start screening"}
          </button>

          {startError && (
            <p className="error-message">
              {startError}
            </p>
          )}
        </section>
      )}

      <section className="card">
        <h2 className="section-title">
          Screening Overview
        </h2>

        <div className="screening-meta">
          <div className="data-panel">
            <span className="meta-label">
              Application Status
            </span>

            <strong>
              {data.application_status}
            </strong>
          </div>

          <div className="data-panel">
            <span className="meta-label">
              Call Status
            </span>

            <strong>
              {data.screening_call?.status || "Not started"}
            </strong>
          </div>

          <div className="data-panel-success">
            <span className="meta-label">
              Recommendation
            </span>

            <strong>
              {result?.recommendation || "Pending"}
            </strong>
          </div>
        </div>

        {hasScreeningCall && (
          <button
            className="secondary-button"
            onClick={syncScreening}
            disabled={syncing}
          >
            {syncing
              ? "Refreshing..."
              : "Refresh screening status"}
          </button>
        )}

        {result && (
          <>
            <h2 className="section-title screening-section-title">
              Scores
            </h2>

            <div className="score-grid">
              <div className="score-card">
                <span>Overall</span>
                <strong>
                  {result.overall_score ?? "-"}
                </strong>
              </div>

              <div className="score-card">
                <span>Role Fit</span>
                <strong>
                  {result.role_fit_score ?? "-"}
                </strong>
              </div>

              <div className="score-card">
                <span>Technical</span>
                <strong>
                  {result.technical_score ?? "-"}
                </strong>
              </div>

              <div className="score-card">
                <span>Experience</span>
                <strong>
                  {result.experience_score ?? "-"}
                </strong>
              </div>

              <div className="score-card">
                <span>Communication</span>
                <strong>
                  {result.communication_score ?? "-"}
                </strong>
              </div>
            </div>

            <div className="screening-details">
              <div className="detail-block">
                <h3>Candidate Summary</h3>
                <p>
                  {result.candidate_summary}
                </p>
              </div>

              <div className="detail-block">
                <h3>Strengths</h3>
                <p>
                  {Array.isArray(result.strengths)
                    ? result.strengths.join(", ")
                    : result.strengths}
                </p>
              </div>

              <div className="detail-block">
                <h3>Concerns</h3>
                <p>
                  {Array.isArray(result.concerns)
                    ? result.concerns.join(", ")
                    : result.concerns}
                </p>
              </div>

              <div className="detail-block">
                <h3>Next Steps</h3>
                <p>
                  {result.next_steps}
                </p>
              </div>
            </div>
          </>
        )}
      </section>
    </>
  );
}

export default ScreeningResult;