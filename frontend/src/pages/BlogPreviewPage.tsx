/**
 * Blog Preview Page
 * Displays generated blog HTML in full screen
 */
import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { X, Loader2 } from 'lucide-react';
import apiClient from '../services/api';
import type { SEOScore } from '../types/api';
import SEOScoreCard from '../components/SEOScoreCard';

export default function BlogPreviewPage() {
  const { jobId, taskId, iterationId } = useParams<{ jobId?: string; taskId?: string; iterationId?: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [htmlContent, setHtmlContent] = useState('');
  const [seoScore, setSeoScore] = useState<SEOScore | null>(null);

  useEffect(() => {
    if (jobId || (taskId && iterationId)) {
      fetchBlogContent();
    }
  }, [jobId, taskId, iterationId]);

  const fetchBlogContent = async () => {
    try {
      setLoading(true);

      // If taskId and iterationId are provided, use the iteration-specific endpoint
      // Otherwise, fall back to job_id (for backward compatibility from listing page)
      let result;
      if (taskId && iterationId) {
        result = await apiClient.getIterationResult(taskId, iterationId);
      } else if (jobId) {
        result = await apiClient.getJobResult(jobId);
      } else {
        throw new Error('No job or iteration identifier provided');
      }

      setHtmlContent(result.html_content);
      setSeoScore(result.seo_score || null);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch blog content');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-primary-600" />
          <p className="text-gray-600">Loading blog...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <p className="text-red-600 mb-4">{error}</p>
          <button
            onClick={() => navigate(-1)}
            className="text-primary-600 hover:text-primary-700"
          >
            Go Back
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <button
              onClick={() => window.close()}
              className="inline-flex items-center px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
            >
              <X className="w-4 h-4 mr-2" />
              Close
            </button>
            {seoScore && <SEOScoreCard seoScore={seoScore} compact />}
          </div>
        </div>
      </div>

      {/* SEO Score Details */}
      {seoScore && (
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <SEOScoreCard seoScore={seoScore} />
        </div>
      )}

      {/* Blog Content */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div
          className="bg-white shadow-sm rounded-lg p-8 prose prose-lg max-w-none"
          dangerouslySetInnerHTML={{ __html: htmlContent }}
        />
      </div>
    </div>
  );
}
