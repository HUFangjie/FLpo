import { useEffect, useState } from 'react'
import { Button, Paper, Stack, Typography } from '@mui/material'
import { useParams } from 'react-router-dom'
import { api } from '../api/client'
import MetricsChart from '../components/MetricsChart'
import LogViewer from '../components/LogViewer'

export default function ExperimentDetail() {
  const { id } = useParams()
  const [exp, setExp] = useState<any>(null)
  const [logs, setLogs] = useState<string[]>([])
  const [metrics, setMetrics] = useState<any[]>([])
  const [artifacts, setArtifacts] = useState<any[]>([])

  useEffect(() => {
    api.get(`/api/experiments/${id}`).then((r) => setExp(r.data))
    api.get(`/api/experiments/${id}/artifacts`).then((r) => setArtifacts(r.data)).catch(() => {})
    const wsLogs = new WebSocket(`ws://${window.location.host}/ws/experiments/${id}/logs`)
    wsLogs.onmessage = (e) => setLogs((prev) => [...prev, JSON.parse(e.data).message])
    const wsMetrics = new WebSocket(`ws://${window.location.host}/ws/experiments/${id}/metrics`)
    wsMetrics.onmessage = (e) => setMetrics((prev) => [...prev, JSON.parse(e.data)])
    return () => { wsLogs.close(); wsMetrics.close() }
  }, [id])

  return (
    <Stack spacing={2}>
      <Typography variant="h4">Experiment #{id}</Typography>
      <Paper sx={{ p: 2 }}><Typography>Status: {exp?.status}</Typography></Paper>
      <MetricsChart data={metrics} />
      <LogViewer logs={logs} />
      <Paper sx={{ p: 2 }}>
        <Typography variant="h6">Artifacts</Typography>
        {artifacts.map((a) => <Button key={a.name} href={a.url} target="_blank">{a.name}</Button>)}
      </Paper>
    </Stack>
  )
}
