import { TextField, Stack } from '@mui/material'

export default function DynamicForm({ schema, value, onChange }: any) {
  const fields = schema?.fields || []
  return (
    <Stack spacing={1} sx={{ mb: 2 }}>
      {fields.map((f: any) => (
        <TextField
          key={f.name}
          label={f.name}
          size="small"
          type={f.type === 'number' ? 'number' : 'text'}
          value={value?.[f.name] ?? f.default ?? ''}
          helperText={f.description || ''}
          onChange={(e) => onChange({ ...value, [f.name]: f.type === 'number' ? Number(e.target.value) : e.target.value })}
        />
      ))}
    </Stack>
  )
}
