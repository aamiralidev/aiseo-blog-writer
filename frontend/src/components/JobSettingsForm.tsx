/**
 * Job Settings Form Component
 * Form for creating/editing job settings
 */
import type { GenerationSettings, BrandVoice, SEOConfig } from '../types/api';

interface JobSettingsFormProps {
  topic: string;
  setTopic: (value: string) => void;
  brief: string;
  setBrief: (value: string) => void;
  references: string[];
  setReferences: (value: string[]) => void;
  outline: string;
  setOutline: (value: string) => void;
  genSettings: Partial<GenerationSettings>;
  setGenSettings: (value: Partial<GenerationSettings>) => void;
  brandVoice: Partial<BrandVoice>;
  setBrandVoice: (value: Partial<BrandVoice>) => void;
  seoConfig: Partial<SEOConfig>;
  setSeoConfig: (value: Partial<SEOConfig>) => void;
  disabled: boolean;
  isNewJob: boolean;
  onChange: () => void;
}

export default function JobSettingsForm({
  topic,
  setTopic,
  brief,
  setBrief,
  outline,
  setOutline,
  genSettings,
  setGenSettings,
  brandVoice,
  setBrandVoice,
  seoConfig,
  setSeoConfig,
  disabled,
  isNewJob,
  onChange,
}: JobSettingsFormProps) {
  const handleChange = (callback: () => void) => {
    callback();
    onChange();
  };

  return (
    <div className="space-y-8">
      {/* Basic Info */}
      <div className="bg-white shadow-sm rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Basic Information</h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Topic <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={topic}
              onChange={(e) => handleChange(() => setTopic(e.target.value))}
              disabled={disabled || !isNewJob}
              placeholder="e.g., How to build a REST API with FastAPI"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
            {!isNewJob && (
              <p className="mt-1 text-xs text-gray-500">Topic cannot be changed for existing jobs</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Brief
            </label>
            <textarea
              value={brief}
              onChange={(e) => handleChange(() => setBrief(e.target.value))}
              disabled={disabled || !isNewJob}
              rows={3}
              placeholder="Optional creative brief or background information"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
            {!isNewJob && (
              <p className="mt-1 text-xs text-gray-500">Brief cannot be changed for existing jobs</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Outline
            </label>
            <textarea
              value={outline}
              onChange={(e) => handleChange(() => setOutline(e.target.value))}
              disabled={disabled}
              rows={4}
              placeholder="Optional outline or structure for the blog"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
          </div>
        </div>
      </div>

      {/* Generation Settings */}
      <div className="bg-white shadow-sm rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Generation Settings</h3>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tone</label>
            <select
              value={genSettings.tone || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, tone: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="">Auto (inferred)</option>
              <option value="emotional">Emotional</option>
              <option value="neutral">Neutral</option>
              <option value="formal">Formal</option>
              <option value="conversational">Conversational</option>
              <option value="persuasive">Persuasive</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Voice</label>
            <select
              value={genSettings.voice || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, voice: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="">Auto (inferred)</option>
              <option value="first_person">First Person</option>
              <option value="second_person">Second Person</option>
              <option value="third_person">Third Person</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Style</label>
            <select
              value={genSettings.style || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, style: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="">Auto (inferred)</option>
              <option value="conversational">Conversational</option>
              <option value="essay">Essay</option>
              <option value="storytelling">Storytelling</option>
              <option value="instructional">Instructional</option>
              <option value="motivational">Motivational</option>
              <option value="listicle">Listicle</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Readability</label>
            <select
              value={genSettings.readability || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, readability: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="">Auto (inferred)</option>
              <option value="simple">Simple</option>
              <option value="medium">Medium</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Intent</label>
            <select
              value={genSettings.intent || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, intent: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="">Auto (inferred)</option>
              <option value="educate">Educate</option>
              <option value="convert">Convert</option>
              <option value="inspire">Inspire</option>
              <option value="inform">Inform</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Length (words)</label>
            <input
              type="number"
              value={genSettings.length_words || ''}
              onChange={(e) => handleChange(() => setGenSettings({ ...genSettings, length_words: e.target.value ? parseInt(e.target.value) : undefined }))}
              disabled={disabled}
              placeholder="Auto"
              min="100"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>
        </div>
      </div>

      {/* Brand Voice */}
      <div className="bg-white shadow-sm rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Brand Voice</h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Persona</label>
            <input
              type="text"
              value={brandVoice.persona || ''}
              onChange={(e) => handleChange(() => setBrandVoice({ ...brandVoice, persona: e.target.value }))}
              disabled={disabled}
              placeholder="e.g., Tech Educator, Startup Founder"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Audience</label>
            <input
              type="text"
              value={brandVoice.audience || ''}
              onChange={(e) => handleChange(() => setBrandVoice({ ...brandVoice, audience: e.target.value }))}
              disabled={disabled}
              placeholder="e.g., Developers, Marketers, Beginners"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Voice Guidelines</label>
            <textarea
              value={brandVoice.voice_guidelines || ''}
              onChange={(e) => handleChange(() => setBrandVoice({ ...brandVoice, voice_guidelines: e.target.value }))}
              disabled={disabled}
              rows={3}
              placeholder="Freeform do's and don'ts for brand voice"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>
        </div>
      </div>

      {/* SEO Config */}
      <div className="bg-white shadow-sm rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">SEO Configuration</h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Primary Keyword</label>
            <input
              type="text"
              value={seoConfig.primary_keyword || ''}
              onChange={(e) => handleChange(() => setSeoConfig({ ...seoConfig, primary_keyword: e.target.value }))}
              disabled={disabled}
              placeholder="Main keyword to target"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Secondary Keywords</label>
            <input
              type="text"
              value={seoConfig.secondary_keywords?.join(', ') || ''}
              onChange={(e) => handleChange(() => setSeoConfig({ ...seoConfig, secondary_keywords: e.target.value.split(',').map(k => k.trim()).filter(k => k) }))}
              disabled={disabled}
              placeholder="Comma-separated keywords"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            />
          </div>

          <div className="flex items-center">
            <input
              type="checkbox"
              checked={seoConfig.include_faq !== false}
              onChange={(e) => handleChange(() => setSeoConfig({ ...seoConfig, include_faq: e.target.checked }))}
              disabled={disabled}
              className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded disabled:opacity-50"
            />
            <label className="ml-2 block text-sm text-gray-700">
              Include FAQ Section
            </label>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Styling Framework</label>
            <select
              value={seoConfig.styling_framework || 'tailwindcss'}
              onChange={(e) => handleChange(() => setSeoConfig({ ...seoConfig, styling_framework: e.target.value as any }))}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-primary-500 focus:border-primary-500 disabled:bg-gray-100"
            >
              <option value="tailwindcss">TailwindCSS</option>
              <option value="bootstrap5">Bootstrap 5</option>
            </select>
          </div>
        </div>
      </div>
    </div>
  );
}
