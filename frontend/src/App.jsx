import { useState } from "react"
import HealthScoreForm from "./components/HealthScoreForm"
import UploadZone from "./components/UploadZone"
import Dashboard from "./components/Dashboard"

export default function App() {
  const [step, setStep] = useState("health")   // "health" | "upload" | "results"
  const [healthScore, setHealthScore] = useState(null)
  const [portfolioData, setPortfolioData] = useState(null)
  const [sessionId, setSessionId] = useState(null)

  return (
    <div className="container">
      <div className="text-center mb-8">
        <h1>MF Money Mentor</h1>
        <p className="text-muted">
          Your AI-powered mutual fund portfolio analyser
        </p>
      </div>

      {/* Step indicator */}
      <div className="steps-container">
        {["health", "upload", "results"].map((s, i) => (
          <div 
            key={s} 
            className={`step-item ${step === s ? 'active' : ''}`}
          >
            {i + 1}. {s === "health" ? "Health Score" : s === "upload" ? "Upload PDF" : "Your X-Ray"}
          </div>
        ))}
      </div>

      <div className="fade-in">
        {step === "health" && (
          <HealthScoreForm
            onComplete={(score) => { setHealthScore(score); setStep("upload") }}
          />
        )}
        {step === "upload" && (
          <UploadZone
            healthScore={healthScore}
            onComplete={(data, sid) => { setPortfolioData(data); setSessionId(sid); setStep("results") }}
          />
        )}
        {step === "results" && (
          <Dashboard
            portfolio={portfolioData}
            sessionId={sessionId}
            healthScore={healthScore}
          />
        )}
      </div>
    </div>
  )
}
