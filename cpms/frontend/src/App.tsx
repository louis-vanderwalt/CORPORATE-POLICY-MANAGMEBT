import React, { useEffect, useState } from 'react'
import axios from 'axios'

const API = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

interface Policy { id: number; title: string; version: string; lifecycle_state: string; content: string }

export default function App() {
  const [policies, setPolicies] = useState<Policy[]>([])
  const [selected, setSelected] = useState<Policy | null>(null)

  async function fetchPolicy(id: number) {
    const { data } = await axios.get(`${API}/policies/${id}`)
    setSelected(data)
  }

  async function createPolicy() {
    const title = prompt('Title?') || 'Untitled'
    const { data } = await axios.post(`${API}/policies/`, { title, classification: 'confidential', content: '# New Policy', scope: 'Org', tags: [] })
    setPolicies([data, ...policies])
    setSelected(data)
  }

  async function generateAuditPack() {
    if (!selected) return
    const { data } = await axios.post(`${API}/evidence/bundle`, { policy_id: selected.id }, { responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([data]))
    const a = document.createElement('a')
    a.href = url
    a.download = `policy_${selected.id}_audit_bundle.zip`
    a.click()
    window.URL.revokeObjectURL(url)
  }

  useEffect(() => {
    // naive list: ids 1..5
    Promise.all([1,2,3,4,5].map(id => axios.get(`${API}/policies/${id}`).then(r => r.data).catch(()=>null))).then(rows => setPolicies(rows.filter(Boolean)))
  }, [])

  return (
    <div style={{ display: 'flex', gap: 16, padding: 16, fontFamily: 'sans-serif' }}>
      <div style={{ width: 300 }}>
        <h2>Policies</h2>
        <button onClick={createPolicy}>+ New Policy</button>
        <ul>
          {policies.map(p => (
            <li key={p.id}>
              <a href="#" onClick={() => fetchPolicy(p.id)}>
                {p.title} ({p.version}) - {p.lifecycle_state}
              </a>
            </li>
          ))}
        </ul>
      </div>
      <div style={{ flex: 1 }}>
        {selected ? (
          <div>
            <h2>{selected.title}</h2>
            <p>Version {selected.version} - {selected.lifecycle_state}</p>
            <textarea style={{ width: '100%', height: 300 }} value={selected.content} onChange={e => setSelected({ ...selected, content: e.target.value })} />
            <div style={{ marginTop: 8, display: 'flex', gap: 8 }}>
              <button onClick={generateAuditPack}>Generate Audit Pack</button>
            </div>
            <h3>Workflow</h3>
            <div style={{ border: '1px solid #ccc', padding: 8 }}>
              <p>Visualizer placeholder</p>
            </div>
          </div>
        ) : (
          <p>Select a policy</p>
        )}
      </div>
    </div>
  )
}