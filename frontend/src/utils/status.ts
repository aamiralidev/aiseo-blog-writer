/**
 * Utility functions for job status display
 */
import type { JobStatus, JobStep } from '../types/api';

export const getStatusColor = (status: JobStatus): string => {
  const colors: Record<JobStatus, string> = {
    pending: 'bg-gray-100 text-gray-800 border-gray-300',
    running: 'bg-blue-100 text-blue-800 border-blue-300',
    completed: 'bg-green-100 text-green-800 border-green-300',
    failed: 'bg-red-100 text-red-800 border-red-300',
    crashed: 'bg-red-100 text-red-800 border-red-300',
    retrying: 'bg-yellow-100 text-yellow-800 border-yellow-300',
  };
  return colors[status] || 'bg-gray-100 text-gray-800 border-gray-300';
};

export const getStatusLabel = (status: JobStatus): string => {
  const labels: Record<JobStatus, string> = {
    pending: 'Pending',
    running: 'Running',
    completed: 'Completed',
    failed: 'Failed',
    crashed: 'Crashed',
    retrying: 'Retrying',
  };
  return labels[status] || status;
};

export const getStepLabel = (step: JobStep): string => {
  const labels: Record<JobStep, string> = {
    queued: 'Queued',
    fetching_serp: 'Fetching Search Results',
    extracting_coverage: 'Extracting Coverage',
    inferring_settings: 'Inferring Settings',
    generating_title: 'Generating Title',
    building_prompt: 'Building Prompt',
    generating_content: 'Generating Content',
    completed: 'Completed',
    failed: 'Failed',
  };
  return labels[step] || step;
};

export const isJobEditable = (status: JobStatus): boolean => {
  return status === 'completed' || status === 'failed' || status === 'crashed';
};

export const isJobRunning = (status: JobStatus): boolean => {
  return status === 'pending' || status === 'running' || status === 'retrying';
};

export const canRetryJob = (status: JobStatus): boolean => {
  return status === 'failed' || status === 'crashed';
};
