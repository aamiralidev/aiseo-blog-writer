/**
 * TypeScript types matching backend API schema
 */

// Enums
export type JobStatus = 'pending' | 'running' | 'completed' | 'failed' | 'crashed' | 'retrying';

export type JobStep =
  | 'queued'
  | 'fetching_serp'
  | 'extracting_coverage'
  | 'inferring_settings'
  | 'generating_title'
  | 'building_prompt'
  | 'generating_content'
  | 'scoring_seo'
  | 'completed'
  | 'failed';

export type Tone = 'emotional' | 'neutral' | 'formal' | 'conversational' | 'persuasive';
export type Voice = 'first_person' | 'second_person' | 'third_person';
export type Style = 'conversational' | 'essay' | 'storytelling' | 'instructional' | 'motivational' | 'listicle';
export type Readability = 'simple' | 'medium' | 'advanced';
export type Intent = 'educate' | 'convert' | 'inspire' | 'inform';
export type StylingFramework = 'bootstrap5' | 'tailwindcss';

// Domain Models
export interface GenerationSettings {
  tone?: Tone;
  voice?: Voice;
  style?: Style;
  readability?: Readability;
  intent?: Intent;
  length_words?: number;
}

export interface BrandVoice {
  persona?: string;
  audience?: string;
  voice_guidelines?: string;
  banned_phrases?: string[];
  preferred_phrases?: string[];
}

export interface LinkInput {
  title: string;
  url: string;
}

export interface LinkPolicyToggles {
  use_from_org?: boolean;
  use_from_provided?: boolean;
  allow_propose?: boolean;
}

export interface LinkPolicyConfig {
  toggles?: LinkPolicyToggles;
  provided?: LinkInput[];
}

export interface SEOConfig {
  primary_keyword?: string;
  secondary_keywords?: string[];
  keyword_density?: number;
  include_faq?: boolean;
  styling_framework?: StylingFramework;
  internal_links?: LinkPolicyConfig;
  external_links?: LinkPolicyConfig;
}

// Job Models
export interface JobCreateRequest {
  topic: string;
  brief?: string;
  references?: string[];
  gen?: GenerationSettings;
  brand?: BrandVoice;
  seo?: SEOConfig;
  outline?: string;
}

export interface JobRevisionRequest {
  task_id: string;
  user_comments?: string[];
  gen?: GenerationSettings;
  brand?: BrandVoice;
  seo?: SEOConfig;
  outline?: string;
}

export interface JobStatusResponse {
  job_id: string;
  task_id: string;
  status: JobStatus;
  current_step: JobStep;
  iteration_number: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  failed_at_step?: JobStep;
  retry_count: number;
  progress_percentage?: number;
  topic?: string;
  blog_title?: string;
}

export interface IterationSummary {
  iteration_id: string;
  iteration_number: number;
  status: JobStatus;
  current_step: JobStep;
  job_id: string;
  started_at?: string;
  completed_at?: string;
  error_message?: string;
  progress_percentage?: number;
}

export interface SEOScore {
  overall_score: number;
  critical_issues_count: number;
  error_issues_count: number;
  warning_issues_count: number;
  title?: string;
  title_length?: number;
  meta_description?: string;
  meta_description_length?: number;
  content_length?: number;
  word_count?: number;
  text_to_html_ratio?: number;
  readability_score?: number;
  h1_count?: number;
  total_headings?: number;
  total_images?: number;
  images_with_alt?: number;
  images_without_alt?: number;
  total_links?: number;
  internal_links?: number;
  external_links?: number;
  recommendations?: string[];
  critical_issues?: Array<{
    type: string;
    level: string;
    message: string;
    details?: string;
    recommendation?: string;
  }>;
  error_issues?: Array<{
    type: string;
    level: string;
    message: string;
    details?: string;
    recommendation?: string;
  }>;
  warning_issues?: Array<{
    type: string;
    level: string;
    message: string;
    details?: string;
    recommendation?: string;
  }>;
}

export interface JobResultResponse {
  job_id: string;
  task_id: string;
  status: JobStatus;
  iteration_number: number;
  html_content: string;
  generation_settings: GenerationSettings;
  brand_voice: BrandVoice;
  seo_config: SEOConfig;
  usage_metadata: Record<string, any>;
  completed_at: string;
  blog_title?: string;
  coverage_topics: string[];
  coverage_keywords: string[];
  seo_score?: SEOScore;
}

export interface JobListResponse {
  jobs: JobStatusResponse[];
  total: number;
  page: number;
  page_size: number;
}

// Extended types for frontend
export interface JobDetails extends JobStatusResponse {
  topic: string;
  brief?: string;
  iterations: IterationSummary[];
}
