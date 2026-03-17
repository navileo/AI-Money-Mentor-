import { useState } from "react"
import axios from "axios"

const API = "http://localhost:8000/api"

export default function HealthScoreForm({ onComplete }) {
  const [form, setForm] = useState({
    age: 28, emergency_months: 3, has_term_insurance: false,
    has_health_insurance: false, num_asset_classes: 2,
    emi_to_income_pct: 20, uses_80c: true, uses_nps: false,
    has_retirement_fund: false
  })
  const [loading, setLoading] = useState(false)

  const update = (key, val) => setForm(f => ({ ...f, [key]: val }))

  const submit = async () => {
    setLoading(true)
    const { data } = await axios.post(`${API}/score`, form)
    setLoading(false)
    onComplete(data)
  }

  return (
    <div className="card">
      <div className="mb-6">
        <h2>Step 1 — Your money health check</h2>
        <p className="text-muted">Answer a few questions to help us assess your financial fitness.</p>
      </div>

      <div className="grid-2 mb-4">
        <div className="form-group">
          <label className="form-label">Your age</label>
          <input 
            type="number" 
            className="form-input"
            value={form.age} 
            onChange={e => update("age", e.target.value)} 
          />
        </div>

        <div className="form-group">
          <label className="form-label">Emergency fund (months)</label>
          <input 
            type="number" 
            className="form-input"
            value={form.emergency_months} 
            onChange={e => update("emergency_months", e.target.value)} 
          />
        </div>

        <div className="form-group">
          <label className="form-label">EMI (% of income)</label>
          <input 
            type="number" 
            className="form-input"
            value={form.emi_to_income_pct} 
            onChange={e => update("emi_to_income_pct", e.target.value)} 
          />
        </div>

        <div className="form-group">
          <label className="form-label">Asset classes invested</label>
          <input 
            type="number" 
            className="form-input"
            value={form.num_asset_classes} 
            onChange={e => update("num_asset_classes", e.target.value)} 
          />
        </div>
      </div>

      <div className="mb-8">
        {[
          ["has_term_insurance", "I have term life insurance"],
          ["has_health_insurance", "I have health insurance"],
          ["uses_80c", "I use 80C deductions (ELSS, PPF, etc.)"],
          ["uses_nps", "I invest in NPS"],
          ["has_retirement_fund", "I have a dedicated retirement fund"],
        ].map(([key, label]) => (
          <label key={key} className="checkbox-group">
            <input 
              type="checkbox" 
              checked={form[key]} 
              onChange={e => update(key, e.target.checked)} 
            />
            <span>{label}</span>
          </label>
        ))}
      </div>

      <button onClick={submit} disabled={loading} className="btn btn-primary">
        {loading ? "Calculating..." : "Get my health score →"}
      </button>
    </div>
  )
}
