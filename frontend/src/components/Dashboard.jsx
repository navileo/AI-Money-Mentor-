import { useState, useEffect } from "react"
import axios from "axios"
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts"

const API = "http://localhost:8000/api"

export default function Dashboard({ portfolio, sessionId, healthScore }) {
  const [advice, setAdvice] = useState(null)
  const [loadingAdvice, setLoadingAdvice] = useState(false)

  useEffect(() => {
    fetchAdvice()
  }, [])

  const fetchAdvice = async () => {
    setLoadingAdvice(true)
    const { data } = await axios.post(`${API}/recommend`, {
      session_id: sessionId,
      health_score: healthScore
    })
    setAdvice(data.recommendation)
    setLoadingAdvice(false)
  }

  const formatCurrency = (n) => `₹${Number(n).toLocaleString("en-IN")}`

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: '1.5rem' }}>

      {/* Summary cards */}
      <div className="grid-2">
        {[
          ["Total invested", formatCurrency(portfolio.total_invested)],
          ["Current value", formatCurrency(portfolio.total_current_value)],
          ["Absolute return", `${portfolio.absolute_return_pct}%`],
          ["XIRR", `${portfolio.xirr_pct}%`],
        ].map(([label, value]) => (
          <div key={label} className="stat-card">
            <div className="stat-label">{label}</div>
            <div className="stat-value">{value}</div>
          </div>
        ))}
      </div>

      {/* Fund bar chart */}
      <div className="card" style={{ padding: '1.5rem' }}>
        <h3 className="mb-4">Fund-wise current value</h3>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={portfolio.funds.map(f => ({ name: f.name.substring(0, 20) + "...", value: f.current_value }))}>
            <XAxis dataKey="name" tick={{ fontSize: 10, fill: '#64748b' }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fontSize: 10, fill: '#64748b' }} axisLine={false} tickLine={false} />
            <Tooltip 
              formatter={(v) => formatCurrency(v)} 
              contentStyle={{ borderRadius: '0.5rem', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
            />
            <Bar dataKey="value" fill="#4f46e5" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Overlap warnings */}
      {portfolio.overlap_pairs.length > 0 && (
        <div className="card" style={{ background: "#FFFBEB", borderColor: "#FCD34D" }}>
          <h3 style={{ fontSize: '1rem', color: "#92400E", marginBottom: '0.5rem' }}>⚠️ Portfolio overlap detected</h3>
          {portfolio.overlap_pairs.map((p, i) => (
            <div key={i} style={{ fontSize: '0.875rem', color: "#78350F", marginBottom: '0.25rem' }}>
              • {p.fund_a.substring(0, 30)}... and {p.fund_b.substring(0, 30)}... — {p.overlap_note}
            </div>
          ))}
        </div>
      )}

      {/* Expense drag */}
      {portfolio.total_annual_expense_drag_rs > 0 && (
        <div className="card" style={{ background: "#FEF2F2", borderColor: "#FECACA" }}>
          <h3 style={{ fontSize: '1rem', color: "#991B1B", marginBottom: '0.5rem' }}>💸 Annual expense drag</h3>
          <div style={{ fontSize: '1.5rem', fontWeight: 700, color: "#DC2626" }}>
            {formatCurrency(portfolio.total_annual_expense_drag_rs)}/year
          </div>
          <div style={{ fontSize: '0.875rem', color: "#7F1D1D", marginTop: '0.25rem' }}>
            {portfolio.expense_analysis.filter(e => e.flag).length} regular plan fund(s) costing you extra
          </div>
        </div>
      )}

      {/* AI recommendation */}
      <div className="card" style={{ background: "#F0FDF4", borderColor: "#86EFAC" }}>
        <h3 style={{ fontSize: '1.125rem', color: "#166534", marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          ✨ AI rebalancing recommendation
        </h3>
        {loadingAdvice ? (
          <div className="text-muted" style={{ fontStyle: 'italic' }}>Generating your personalised recommendation...</div>
        ) : (
          <div style={{ fontSize: '0.925rem', lineHeight: 1.6, color: "#15803D", whiteSpace: "pre-wrap" }}>{advice}</div>
        )}
      </div>

    </div>
  )
}
