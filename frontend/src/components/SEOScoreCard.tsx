/**
 * SEO Score Card Component
 * Displays SEO analysis results with score, issues, and recommendations
 */
import { AlertCircle, CheckCircle, AlertTriangle, TrendingUp, FileText, Link } from 'lucide-react';
import type { SEOScore } from '../types/api';

interface SEOScoreCardProps {
  seoScore: SEOScore;
  compact?: boolean;
}

export default function SEOScoreCard({ seoScore, compact = false }: SEOScoreCardProps) {
  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600 bg-green-50 border-green-200';
    if (score >= 75) return 'text-blue-600 bg-blue-50 border-blue-200';
    if (score >= 60) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    return 'text-red-600 bg-red-50 border-red-200';
  };

  const getScoreGrade = (score: number) => {
    if (score > 90) return 'A+';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B+';
    if (score >= 65) return 'B';
    if (score >= 60) return 'B-';
    if (score >= 55) return 'C';
    if (score >= 50) return 'C-';
    if (score >= 45) return 'D';
    return 'F';
  };

  if (compact) {
    return (
      <div className={`inline-flex items-center px-3 py-1 rounded-lg border ${getScoreColor(seoScore.overall_score)}`}>
        <TrendingUp className="w-4 h-4 mr-2" />
        <span className="font-semibold text-sm">
          SEO: {seoScore.overall_score}% ({getScoreGrade(seoScore.overall_score)})
        </span>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">SEO Analysis</h3>
        <div className={`px-4 py-2 rounded-lg border-2 ${getScoreColor(seoScore.overall_score)}`}>
          <div className="text-center">
            <div className="text-3xl font-bold">{seoScore.overall_score}%</div>
            <div className="text-sm font-medium">{getScoreGrade(seoScore.overall_score)}</div>
          </div>
        </div>
      </div>

      {/* Issue Summary */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center mb-2">
            <AlertCircle className="w-5 h-5 text-red-600 mr-2" />
            <span className="text-sm font-medium text-red-900">Critical</span>
          </div>
          <div className="text-2xl font-bold text-red-600">{seoScore.critical_issues_count}</div>
        </div>

        <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
          <div className="flex items-center mb-2">
            <AlertTriangle className="w-5 h-5 text-orange-600 mr-2" />
            <span className="text-sm font-medium text-orange-900">Errors</span>
          </div>
          <div className="text-2xl font-bold text-orange-600">{seoScore.error_issues_count}</div>
        </div>

        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-center mb-2">
            <AlertTriangle className="w-5 h-5 text-yellow-600 mr-2" />
            <span className="text-sm font-medium text-yellow-900">Warnings</span>
          </div>
          <div className="text-2xl font-bold text-yellow-600">{seoScore.warning_issues_count}</div>
        </div>
      </div>

      {/* Top Recommendations */}
      {seoScore.recommendations && seoScore.recommendations.length > 0 && (
        <div className="border-t border-gray-200 pt-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-3">Top Recommendations</h4>
          <ul className="space-y-2">
            {seoScore.recommendations.slice(0, 5).map((rec, idx) => (
              <li key={idx} className="flex items-start text-sm text-gray-700">
                <CheckCircle className="w-4 h-4 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Critical Issues */}
      {seoScore.critical_issues && seoScore.critical_issues.length > 0 && (
        <div className="border-t border-gray-200 pt-4 mt-4">
          <h4 className="text-sm font-semibold text-red-900 mb-3">Critical Issues</h4>
          <div className="space-y-2">
            {seoScore.critical_issues.slice(0, 3).map((issue, idx) => (
              <div key={idx} className="bg-red-50 border border-red-200 rounded p-3">
                <div className="flex items-start">
                  <AlertCircle className="w-4 h-4 text-red-600 mr-2 mt-0.5 flex-shrink-0" />
                  <div className="flex-1">
                    <div className="text-sm font-medium text-red-900">{issue.message}</div>
                    {issue.recommendation && (
                      <div className="text-xs text-red-700 mt-1">{issue.recommendation}</div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
