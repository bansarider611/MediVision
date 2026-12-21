import { lazy } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { PublicLayout } from '@/app/layouts/PublicLayout'
import { WorkspaceLayout } from '@/app/layouts/WorkspaceLayout'
import { AnalysisProvider } from '@/features/analysis/AnalysisProvider'
const HomePage = lazy(() => import('@/pages/HomePage'))

// Everything except the landing page is code-split.
const PrivacyPage = lazy(() => import('@/pages/PrivacyPage'))
const AboutPage = lazy(() => import('@/pages/AboutPage'))
const ModelPage = lazy(() => import('@/pages/ModelPage'))
const LoginPage = lazy(() => import('@/pages/LoginPage'))
const RegisterPage = lazy(() => import('@/pages/RegisterPage'))
const NotFoundPage = lazy(() => import('@/pages/NotFoundPage'))
const DashboardPage = lazy(() => import('@/pages/DashboardPage'))
const AnalyzePage = lazy(() => import('@/pages/AnalyzePage'))
const AnalysisResultPage = lazy(() => import('@/pages/AnalysisResultPage'))
const GradcamPage = lazy(() => import('@/pages/GradcamPage'))
const HistoryPage = lazy(() => import('@/pages/HistoryPage'))

export function App() {
  return (
      <AnalysisProvider>
        <Routes>
          <Route element={<PublicLayout />}>
            <Route index element={<HomePage />} />
            <Route path="privacy" element={<PrivacyPage />} />
            <Route path="about" element={<AboutPage />} />
            <Route path="model" element={<ModelPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Route>

          <Route path="login" element={<LoginPage />} />
          <Route path="register" element={<RegisterPage />} />

          <Route path="app" element={<WorkspaceLayout />}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<DashboardPage />} />
            <Route path="analyze" element={<AnalyzePage />} />
            <Route path="history" element={<HistoryPage />} />
            <Route path="analysis/:analysisId" element={<AnalysisResultPage />} />
            <Route path="analysis/:analysisId/gradcam" element={<GradcamPage />} />
          </Route>
        </Routes>
      </AnalysisProvider>
  )
}
