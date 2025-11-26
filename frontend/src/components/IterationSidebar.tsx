/**
 * Iteration Sidebar Component
 * Shows list of iterations with status indicators
 */
import { getStatusColor, getStatusLabel } from '../utils/status';

interface IterationSidebarProps {
  iterations: any[];
  selectedIteration: number;
  onSelectIteration: (index: number) => void;
}

export default function IterationSidebar({
  iterations,
  selectedIteration,
  onSelectIteration,
}: IterationSidebarProps) {
  return (
    <div className="w-64 bg-white border-r border-gray-200 flex-shrink-0">
      <div className="p-4 border-b border-gray-200">
        <h2 className="text-sm font-semibold text-gray-900 uppercase tracking-wider">
          Iterations
        </h2>
      </div>
      <div className="p-2">
        {iterations.length === 0 ? (
          <div className="text-center py-8 text-gray-500 text-sm">
            No iterations yet
          </div>
        ) : (
          iterations.map((iteration, index) => (
            <button
              key={index}
              onClick={() => onSelectIteration(index)}
              className={`w-full text-left px-4 py-3 rounded-lg mb-2 transition-colors ${selectedIteration === index
                  ? 'bg-primary-50 border-2 border-primary-500'
                  : 'bg-gray-50 border-2 border-transparent hover:bg-gray-100'
                }`}
            >
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium text-gray-900">
                  Iteration {iteration.iteration_number}
                </span>
                <span
                  className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${getStatusColor(
                    iteration.status
                  )}`}
                >
                  {getStatusLabel(iteration.status)}
                </span>
              </div>
              {iteration.progress_percentage !== undefined && (
                <div className="w-full bg-gray-200 rounded-full h-1.5 mt-2">
                  <div
                    className="bg-primary-600 h-1.5 rounded-full transition-all"
                    style={{ width: `${iteration.progress_percentage}%` }}
                  />
                </div>
              )}
            </button>
          ))
        )}
      </div>
    </div>
  );
}
