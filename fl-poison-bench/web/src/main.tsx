import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { CssBaseline, Container } from '@mui/material'
import Experiments from './pages/Experiments'
import NewExperiment from './pages/NewExperiment'
import ExperimentDetail from './pages/ExperimentDetail'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <CssBaseline />
    <BrowserRouter>
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Routes>
          <Route path="/" element={<Experiments />} />
          <Route path="/new" element={<NewExperiment />} />
          <Route path="/experiments/:id" element={<ExperimentDetail />} />
        </Routes>
      </Container>
    </BrowserRouter>
  </React.StrictMode>
)
