import { useEffect, useState } from 'react'
import { Button, Paper, Stack, Typography } from '@mui/material'
import { Link } from 'react-router-dom'
import { api } from '../api/client'

export default function Experiments() {
  const [rows, setRows] = useState<any[]>([])
  useEffect(() => { api.get('/api/experiments').then((r) => setRows(r.data)) }, [])
  return (
    <Stack spacing={2}>
      <Stack direction="row" justifyContent="space-between">
        <Typography variant="h4">Experiments</Typography>
        <Button component={Link} to="/new" variant="contained">New Experiment</Button>
      </Stack>
      {rows.map((r) => (
        <Paper key={r.id} sx={{ p: 2 }}>
          <Typography variant="h6"><Link to={`/experiments/${r.id}`}>{r.name}</Link></Typography>
          <Typography>Status: {r.status}</Typography>
          <Typography>Attack: {r.config.attack.name} | Defense: {r.config.defense.name}</Typography>
          <Typography>Final Acc: {r.summary?.final?.test_acc ?? '-'}</Typography>
        </Paper>
      ))}
    </Stack>
  )
}
