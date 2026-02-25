import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend, ResponsiveContainer } from 'recharts'

export default function MetricsChart({ data }: { data: any[] }) {
  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="round" />
        <YAxis />
        <Tooltip />
        <Legend />
        <Line dataKey="test_acc" stroke="#1976d2" />
        <Line dataKey="test_loss" stroke="#ef6c00" />
        <Line dataKey="train_loss" stroke="#2e7d32" />
      </LineChart>
    </ResponsiveContainer>
  )
}
