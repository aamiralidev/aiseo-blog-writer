/**
 * Job Detail Page - Create/View/Edit
 * Handles new job creation and editing existing jobs with iterations
 */
import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Save, X, Eye, RefreshCw, Loader2 } from 'lucide-react';
import apiClient from '../services/api';
import type { JobCreateRequest, JobRevisionRequest, GenerationSettings, BrandVoice, SEOConfig, IterationSummary, SEOScore } from '../types/api';
import { getStatusColor, getStatusLabel, isJobEditable, isJobRunning } from '../utils/status';
import JobSettingsForm from '../components/JobSettingsForm';
import IterationSidebar from '../components/IterationSidebar';
import SEOScoreCard from '../components/SEOScoreCard';

export default function JobDetailPage() {
  const navigate = useNavigate();
  const { taskId } = useParams<{ taskId: string }>();
  const isNewJob = taskId ? taskId === 'new' : true;

  const [loading, setLoading] = useState(!isNewJob);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Job data
  const [topic, setTopic] = useState('');
  const [brief, setBrief] = useState('');
  const [references, setReferences] = useState<string[]>([]);
  const [outline, setOutline] = useState('');

  // Settings
  const [genSettings, setGenSettings] = useState<Partial<GenerationSettings>>({});
  const [brandVoice, setBrandVoice] = useState<Partial<BrandVoice>>({});
  const [seoConfig, setSeoConfig] = useState<Partial<SEOConfig>>({});

  // Iterations
  const [iterations, setIterations] = useState<IterationSummary[]>([]);
  const [selectedIteration, setSelectedIteration] = useState<number>(0);
  const [hasChanges, setHasChanges] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [seoScore, setSeoScore] = useState<SEOScore | null>(null);

  // Fetch job details if editing
  useEffect(() => {
    if (!isNewJob && taskId) {
      fetchJobDetails();
    }
  }, [taskId, isNewJob]);

  // Fetch content when selected iteration changes
  useEffect(() => {
    if (!isNewJob && iterations.length > 0 && selectedIteration >= 0) {
      fetchIterationContent();
    }
  }, [selectedIteration, iterations]);

  const fetchJobDetails = async () => {
    try {
      const wasLoading = loading;
      if (!wasLoading) setRefreshing(true);
      else setLoading(true);

      // Fetch all iterations
      const iterationsRaw = await apiClient.getJobIterations(taskId!);
      const iterationsData = iterationsRaw.sort((a, b) => b.iteration_number - a.iteration_number)
      setIterations(iterationsData);

      // Select latest iteration by default
      if (iterationsData.length > 0) {
        setSelectedIteration(0);
      }

      // Get current job status for topic
      const status = await apiClient.getJobStatusByTaskId(taskId!);
      if (status.topic) {
        setTopic(status.topic);
      }

      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch job details');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const fetchIterationContent = async () => {
    const iteration = iterations[selectedIteration];
    if (!iteration) return;

    // Only fetch content if iteration is completed
    if (iteration.status === 'completed') {
      try {
        // Use the new endpoint that fetches by iteration_id
        const result = await apiClient.getIterationResult(taskId!, iteration.iteration_id);
        if (result.blog_title) {
          setTopic(result.blog_title);
        }
        setGenSettings(result.generation_settings || {});
        setBrandVoice(result.brand_voice || {});
        setSeoConfig(result.seo_config || {});
        setSeoScore(result.seo_score || null);
      } catch (err) {
        // Result not available yet
        console.error('Failed to fetch iteration content:', err);
      }
    }
  };

  const handleCreate = async () => {
    if (!topic.trim()) {
      alert('Please enter a topic');
      return;
    }

    try {
      setSaving(true);
      const request: JobCreateRequest = {
        topic: topic.trim(),
        brief: brief.trim() || undefined,
        references: references.filter(r => r.trim()).length > 0 ? references : undefined,
        outline: outline.trim() || undefined,
        gen: Object.keys(genSettings).length > 0 ? genSettings as GenerationSettings : undefined,
        brand: Object.keys(brandVoice).length > 0 ? brandVoice as BrandVoice : undefined,
        seo: Object.keys(seoConfig).length > 0 ? seoConfig as SEOConfig : undefined,
      };

      await apiClient.createJob(request);
      navigate('/');
    } catch (err: any) {
      alert(`Failed to create job: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const handleRevision = async () => {
    if (!taskId || isNewJob) return;

    try {
      setSaving(true);
      const request: JobRevisionRequest = {
        task_id: taskId,
        user_comments: [],
        outline: outline.trim() || undefined,
        gen: Object.keys(genSettings).length > 0 ? genSettings as GenerationSettings : undefined,
        brand: Object.keys(brandVoice).length > 0 ? brandVoice as BrandVoice : undefined,
        seo: Object.keys(seoConfig).length > 0 ? seoConfig as SEOConfig : undefined,
      };

      await apiClient.createRevision(request);
      setHasChanges(false);
      await fetchJobDetails();
    } catch (err: any) {
      alert(`Failed to create revision: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const handleViewBlog = () => {
    const iteration = iterations[selectedIteration];
    if (iteration && taskId) {
      // Use task_id and iteration_id to view the specific iteration
      window.open(`/preview/${taskId}/${iteration.iteration_id}`, '_blank');
    }
  };

  const currentIteration = iterations[selectedIteration];
  const canEdit = isNewJob || (currentIteration && isJobEditable(currentIteration.status));
  const showViewButton = currentIteration && currentIteration.status === 'completed';

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-primary-600" />
          <p className="text-gray-600">Loading job details...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      {!isNewJob && (
        <IterationSidebar
          iterations={iterations}
          selectedIteration={selectedIteration}
          onSelectIteration={setSelectedIteration}
        />
      )}

      {/* Main Content */}
      <div className="flex-1">
        {/* Header */}
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => navigate('/')}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <ArrowLeft className="w-6 h-6" />
                </button>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">
                    {isNewJob ? 'Create New Blog Job' : `Job: ${taskId?.substring(0, 8)}...`}
                  </h1>
                  {!isNewJob && currentIteration && (
                    <div className="flex items-center space-x-2 mt-1">
                      <span
                        className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${getStatusColor(
                          currentIteration.status
                        )}`}
                      >
                        {getStatusLabel(currentIteration.status)}
                      </span>
                      {currentIteration.progress_percentage !== undefined && (
                        <span className="text-sm text-gray-500">
                          {currentIteration.progress_percentage}%
                        </span>
                      )}
                    </div>
                  )}
                </div>
              </div>

              <div className="flex items-center space-x-3">
                {!isNewJob && (
                  <button
                    onClick={fetchJobDetails}
                    disabled={refreshing}
                    className="inline-flex items-center px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50"
                    title="Refresh job status"
                  >
                    <RefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
                  </button>
                )}

                {showViewButton && (
                  <button
                    onClick={handleViewBlog}
                    className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                  >
                    <Eye className="w-4 h-4 mr-2" />
                    View Blog
                  </button>
                )}

                {hasChanges && canEdit && (
                  <>
                    <button
                      onClick={() => {
                        setHasChanges(false);
                        fetchJobDetails();
                      }}
                      className="inline-flex items-center px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50"
                    >
                      <X className="w-4 h-4 mr-2" />
                      Cancel
                    </button>
                    <button
                      onClick={isNewJob ? handleCreate : handleRevision}
                      disabled={saving}
                      className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50"
                    >
                      {saving ? (
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      ) : (
                        <Save className="w-4 h-4 mr-2" />
                      )}
                      {isNewJob ? 'Create Job' : 'Create Revision'}
                    </button>
                  </>
                )}

                {!hasChanges && isNewJob && (
                  <button
                    onClick={handleCreate}
                    disabled={saving}
                    className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-primary-600 hover:bg-primary-700 disabled:opacity-50"
                  >
                    {saving ? (
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    ) : (
                      <Save className="w-4 h-4 mr-2" />
                    )}
                    Create Job
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Form */}
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {error && (
            <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {currentIteration && isJobRunning(currentIteration.status) && (
            <div className="mb-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center">
                <RefreshCw className="w-5 h-5 text-blue-600 mr-3 animate-spin" />
                <div>
                  <p className="text-sm font-medium text-blue-900">Job is running...</p>
                  <p className="text-xs text-blue-700 mt-1">
                    {currentIteration.current_step?.replace(/_/g, ' ')}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* SEO Score Card */}
          {seoScore && currentIteration?.status === 'completed' && (
            <div className="mb-6">
              <SEOScoreCard seoScore={seoScore} />
            </div>
          )}

          <JobSettingsForm
            topic={topic}
            setTopic={setTopic}
            brief={brief}
            setBrief={setBrief}
            references={references}
            setReferences={setReferences}
            outline={outline}
            setOutline={setOutline}
            genSettings={genSettings}
            setGenSettings={setGenSettings}
            brandVoice={brandVoice}
            setBrandVoice={setBrandVoice}
            seoConfig={seoConfig}
            setSeoConfig={setSeoConfig}
            disabled={!canEdit}
            isNewJob={isNewJob}
            onChange={() => setHasChanges(true)}
          />
        </div>
      </div>
    </div>
  );
}
