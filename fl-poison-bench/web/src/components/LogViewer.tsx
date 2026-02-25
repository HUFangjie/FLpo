import { Paper, Typography } from '@mui/material'

export default function LogViewer({ logs }: { logs: string[] }) {
  return (
    <Paper sx={{ p: 2, height: 260, overflow: 'auto', bgcolor: '#111', color: '#eee' }}>
      {logs.map((l, i) => <Typography key={i} variant="body2" sx={{ fontFamily: 'monospace' }}>{l}</Typography>)}
    </Paper>
  )
}
