import { useEffect, useState } from 'react'
import { Button, Paper, Stack, TextField, Typography } from '@mui/material'
import PluginSelector from '../components/PluginSelector'
import DynamicForm from '../components/DynamicForm'
import { api } from '../api/client'

const categories = ['dataset', 'partitioner', 'model', 'trainer', 'aggregator', 'attack', 'defense']

export default function NewExperiment() {
  const [plugins, setPlugins] = useState<any>({})
  const [schemas, setSchemas] = useState<any>({})
  const [cfg, setCfg] = useState<any>({
    experiment: { name: 'web_experiment', seed: 42, rounds: 5, device: 'auto' },
    federated: { num_clients: 20, frac_participate: 0.2, local_epochs: 1, batch_size: 64, lr: 0.01 },
    metrics: [{ name: 'basic', config: {} }],
  })

  useEffect(() => {
    api.get('/api/plugins').then(async (r) => {
      setPlugins(r.data)
      const defaultCfg: any = {}
      for (const c of categories) {
        const name = r.data[c][0].name
        defaultCfg[c] = { name, config: {} }
        const s = await api.get(`/api/plugins/${c}/${name}`)
        setSchemas((prev: any) => ({ ...prev, [c]: s.data.schema }))
      }
      setCfg((prev: any) => ({ ...prev, ...defaultCfg }))
    })
  }, [])

  const run = async () => {
    const created = await api.post('/api/experiments', cfg)
    await api.post(`/api/experiments/${created.data.id}/run`)
    window.location.href = `/experiments/${created.data.id}`
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h4">New Experiment</Typography>
      <Paper sx={{ p: 2 }}>
        <Stack spacing={2}>
          <TextField label="Experiment Name" value={cfg.experiment?.name || ''} onChange={(e) => setCfg({ ...cfg, experiment: { ...cfg.experiment, name: e.target.value } })} />
          {categories.map((c) => (
            <div key={c}>
              <PluginSelector
                label={c}
                value={cfg[c]?.name || ''}
                options={plugins[c] || []}
                onChange={async (name) => {
                  const s = await api.get(`/api/plugins/${c}/${name}`)
                  setSchemas((prev: any) => ({ ...prev, [c]: s.data.schema }))
                  setCfg({ ...cfg, [c]: { name, config: s.data.default_config } })
                }}
              />
              <DynamicForm
                schema={schemas[c]}
                value={cfg[c]?.config || {}}
                onChange={(v: any) => setCfg({ ...cfg, [c]: { ...cfg[c], config: v } })}
              />
            </div>
          ))}
          <Button variant="contained" onClick={run}>Run</Button>
        </Stack>
      </Paper>
    </Stack>
  )
}
