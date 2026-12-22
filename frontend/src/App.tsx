import { lazy } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import { PublicLayout } from '@/app/layouts/PublicLayout'
import { WorkspaceLayout } from '@/app/layouts/WorkspaceLayout'
import { AnalysisProvider } from '@/features/analysis/AnalysisProvider'

// Public pages

const HomePage = lazy(() => import('@/pages/HomePage'))
const PrivacyPage = lazy(() => import('@/pages/PrivacyPage'))
const AboutPage = lazy(() => import('@/pages/AboutPage'))
const ModelPage = lazy(() => import('@/pages/ModelPage'))
const NotFoundPage = lazy(() => import('@/pages/NotFoundPage'))

// Workspace pages

const DashboardPage = lazy(() => import('@/pages/DashboardPage'))
const AnalyzePage = lazy(() => import('@/pages/AnalyzePage'))
const AnalysisResultPage = lazy(() => import('@/pages/AnalysisResultPage'))
const GradcamPage = lazy(() => import('@/pages/GradcamPage'))
const HistoryPage = lazy(() => import('@/pages/HistoryPage'))

export function App() {
  return (
    <AnalysisProvider>
      <Routes>

        {/* Public website */}

        <Route element={<PublicLayout />}>

          <Route index element={<HomePage />} />

          <Route path="privacy" element={<PrivacyPage />} />

          <Route path="about" element={<AboutPage />} />

          <Route path="model" element={<ModelPage />} />

          <Route path="*" element={<NotFoundPage />} />

        </Route>

        {/* Redirect old authentication URLs */}

        <Route
          path="login"
          element={<Navigate to="/app/dashboard" replace />}
        />

        <Route
          path="register"
          element={<Navigate to="/app/dashboard" replace />}
        />

        {/* Open-access demo workspace */}

        <Route path="app" element={<WorkspaceLayout />}>

          <Route
            index
            element={<Navigate to="dashboard" replace />}
          />

          <Route
            path="dashboard"
            element={<DashboardPage />}
          />

          <Route
            path="analyze"
            element={<AnalyzePage />}
          />

          <Route
            path="history"
            element={<HistoryPage />}
          />

          <Route
            path="analysis/:analysisId"
            element={<AnalysisResultPage />}
          />

          <Route
            path="analysis/:analysisId/gradcam"
            element={<GradcamPage />}
          />

        </Route>

      </Routes>
    </AnalysisProvider>
  )
}