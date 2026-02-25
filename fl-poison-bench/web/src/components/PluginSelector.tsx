import { FormControl, InputLabel, MenuItem, Select } from '@mui/material'

interface Props {
  label: string
  value: string
  options: { name: string; description: string }[]
  onChange: (v: string) => void
}

export default function PluginSelector({ label, value, options, onChange }: Props) {
  return (
    <FormControl fullWidth size="small" sx={{ mb: 2 }}>
      <InputLabel>{label}</InputLabel>
      <Select value={value} label={label} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => (
          <MenuItem key={o.name} value={o.name}>{o.name} - {o.description}</MenuItem>
        ))}
      </Select>
    </FormControl>
  )
}
