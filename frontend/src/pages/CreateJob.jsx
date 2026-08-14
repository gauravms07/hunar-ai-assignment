import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import api from "../services/api";


function CreateJob() {
  const navigate = useNavigate();

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [agents, setAgents] = useState([]);
  const [selectedAgentId, setSelectedAgentId] = useState("");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/agents")
      .then((response) => {
        setAgents(response.data);
      })
      .catch((error) => {
        console.error("Failed to fetch agents:", error);
        setError("Unable to load screening agents.");
      });
  }, []);

  const createJob = async () => {
    setError("");

    if (!title.trim()) {
      setError("Job title is required.");
      return;
    }

    if (!description.trim()) {
      setError("Job description is required.");
      return;
    }

    if (!selectedAgentId) {
      setError("Please select a screening agent.");
      return;
    }

    const selectedAgent = agents.find(
      (agent) => agent.id === selectedAgentId
    );

    setSubmitting(true);

    try {
      await api.post("/jobs", {
        title: title.trim(),
        description: description.trim(),
        hunar_agent_id: selectedAgent.id,
        hunar_agent_name: selectedAgent.name,
      });

      navigate("/");
    } catch (error) {
      console.error("Failed to create job:", error);

      setError(
        error.response?.data?.detail ||
        "Unable to create job."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <button
        className="back-button"
        onClick={() => navigate("/")}
      >
        ← Back to jobs
      </button>

      <div className="page-header">
        <h1 className="page-title">Create Job</h1>

        <p className="page-subtitle">
          Create a hiring campaign and assign a screening agent.
        </p>
      </div>

      <section className="card">
        <div className="form-group">
          <label>Job Title</label>

          <input
            type="text"
            value={title}
            onChange={(event) =>
              setTitle(event.target.value)
            }
            placeholder="Backend Engineer"
          />
        </div>

        <div className="form-group">
          <label>Job Description</label>

          <textarea
            value={description}
            onChange={(event) =>
              setDescription(event.target.value)
            }
            placeholder="Enter the job description..."
            rows="7"
          />
        </div>

        <div className="form-group">
          <label>Screening Agent</label>

          <select
            value={selectedAgentId}
            onChange={(event) =>
              setSelectedAgentId(event.target.value)
            }
          >
            <option value="">
              Select a screening agent
            </option>

            {agents.map((agent) => (
              <option
                key={agent.id}
                value={agent.id}
              >
                {agent.name}
              </option>
            ))}
          </select>
        </div>

        {error && (
          <p className="error-message">
            {error}
          </p>
        )}

        <button
          className="primary-button"
          onClick={createJob}
          disabled={submitting}
        >
          {submitting
            ? "Creating..."
            : "Create Job"}
        </button>
      </section>
    </>
  );
}

export default CreateJob;