import { useState } from "react"
import axios from "axios"

const API = "http://localhost:8000/api"

export default function UploadZone({ healthScore, onComplete }) {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const upload = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    try {
      const form = new FormData()
      form.append("file", file)
      const { data } = await axios.post(`${API}/upload`, form)
      onComplete(data.summary, data.session_id)
    } catch (e) {
      setError(e.response?.data?.detail || "Upload failed. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      {healthScore && (
        <div className="health-score-card">
          <div>
            <div className="text-muted" style={{ fontSize: '0.875rem', marginBottom: '0.25rem', color: '#4338CA' }}>Your Money Health Score</div>
            <div className="text-muted" style={{ fontSize: '0.875rem' }}>
              Grade: <strong>{healthScore.grade}</strong>
            </div>
            <div className="text-muted" style={{ fontSize: '0.875rem' }}>
              Weak areas: {healthScore.weak_dimensions.join(", ") || "None"}
            </div>
          </div>
          <div className="score-circle">
            {healthScore.total_score}
          </div>
        </div>
      )}

      <div className="mb-6">
        <h2>Step 2 — Upload your CAMS statement</h2>
        <p className="text-muted">
          Download your consolidated account statement from <strong>camsonline.com</strong> and upload the PDF here.
        </p>
      </div>

      <div
        className={`upload-area ${file ? 'has-file' : ''}`}
        onClick={() => document.getElementById("pdf-input").click()}
      >
        <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>📄</div>
        <div className="text-main" style={{ fontWeight: 500 }}>
          {file ? file.name : "Click to select your CAMS PDF"}
        </div>
        <div className="text-muted" style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
          {file ? "Click to change file" : "Supports .pdf files only"}
        </div>
        <input id="pdf-input" type="file" accept=".pdf" style={{ display: "none" }} onChange={e => setFile(e.target.files[0])} />
      </div>

      {error && <div className="error-text">{error}</div>}

      <button onClick={upload} disabled={!file || loading} className="btn btn-primary" style={{ marginTop: '1.5rem' }}>
        {loading ? "Analysing your portfolio..." : "Analyse my portfolio →"}
      </button>
    </div>
  )
}
