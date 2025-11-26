/**
 * Main App Component
 * Sets up routing for the application
 */
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import JobListPage from './pages/JobListPage';
import JobDetailPage from './pages/JobDetailPage';
import BlogPreviewPage from './pages/BlogPreviewPage';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<JobListPage />} />
        <Route path="/jobs/new" element={<JobDetailPage />} />
        <Route path="/jobs/:taskId" element={<JobDetailPage />} />
        <Route path="/preview/:jobId" element={<BlogPreviewPage />} />
        <Route path="/preview/:taskId/:iterationId" element={<BlogPreviewPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
