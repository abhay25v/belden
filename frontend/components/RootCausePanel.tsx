/**
 * Root Cause Panel Component
 * 
 * Displays detailed root cause analysis with confidence scores and recommendations.
 */

'use client';

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { RootCauseAnalysis, SeverityLevel } from '@/types';

interface RootCausePanelProps {
  rootCause: RootCauseAnalysis | null;
  deviceId: string;
}

export function RootCausePanel({ rootCause, deviceId }: RootCausePanelProps) {
  if (!rootCause) {
    return (
      <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4">
        <h3 className="text-industrial-200 font-semibold text-sm mb-3">Root Cause Analysis</h3>
        <div className="text-center py-12 text-industrial-500">
          <div className="text-4xl mb-2">✓</div>
          <p className="text-sm">No issues detected</p>
          <p className="text-xs text-industrial-600 mt-1">System operating normally</p>
        </div>
      </div>
    );
  }

  const getSeverityColor = (severity: SeverityLevel): string => {
    switch (severity) {
      case 'EMERGENCY':
        return 'text-red-600';
      case 'CRITICAL':
        return 'text-red-500';
      case 'WARNING':
        return 'text-yellow-500';
      case 'NORMAL':
      default:
        return 'text-green-500';
    }
  };

  const getConfidenceColor = (score: number): string => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <div className="bg-industrial-900 rounded-lg border border-industrial-700 p-4">
      <h3 className="text-industrial-200 font-semibold text-sm mb-4">Root Cause Analysis</h3>
      
      <AnimatePresence mode="wait">
        <motion.div
          key={`${deviceId}-${rootCause.explanation}`}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -20 }}
          transition={{ duration: 0.3 }}
          className="space-y-4"
        >
          {/* Severity and Device */}
          <div className="flex items-center justify-between">
            <div>
              <div className="text-industrial-400 text-xs mb-1">Severity</div>
              <div className={`text-xl font-bold ${getSeverityColor(rootCause.severity)}`}>
                {rootCause.severity}
              </div>
            </div>
            <div className="text-right">
              <div className="text-industrial-400 text-xs mb-1">Affected Device</div>
              <div className="text-industrial-200 font-semibold">
                {rootCause.affected_device}
                {rootCause.affected_port && (
                  <span className="text-industrial-500 ml-1">/ {rootCause.affected_port}</span>
                )}
              </div>
            </div>
          </div>

          {/* Confidence Score */}
          <div className="bg-industrial-800 rounded p-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-industrial-400 text-xs">Confidence Score</span>
              <span className={`text-lg font-bold ${getConfidenceColor(rootCause.confidence_score)}`}>
                {Math.round(rootCause.confidence_score * 100)}%
              </span>
            </div>
            <div className="w-full bg-industrial-700 rounded-full h-2">
              <motion.div
                className="h-2 rounded-full"
                style={{
                  backgroundColor: rootCause.confidence_score >= 0.8 ? '#10b981' : rootCause.confidence_score >= 0.6 ? '#f59e0b' : '#ef4444',
                }}
                initial={{ width: 0 }}
                animate={{ width: `${rootCause.confidence_score * 100}%` }}
                transition={{ duration: 1, ease: 'easeOut' }}
              />
            </div>
          </div>

          {/* Primary Layer and Cross-Layer Impact */}
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-industrial-800 rounded p-3">
              <div className="text-industrial-400 text-xs mb-1">Primary Layer</div>
              <div className="text-industrial-200 font-semibold text-lg">
                {rootCause.primary_layer}
              </div>
            </div>
            <div className="bg-industrial-800 rounded p-3">
              <div className="text-industrial-400 text-xs mb-1">Affected Layers</div>
              <div className="flex flex-wrap gap-1">
                {rootCause.cross_layer_impact.map((layer) => (
                  <span
                    key={layer}
                    className="bg-industrial-700 text-industrial-200 text-xs px-2 py-1 rounded"
                  >
                    {layer}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Explanation */}
          <div className="bg-industrial-800 rounded p-3">
            <div className="text-industrial-400 text-xs mb-2">Analysis</div>
            <p className="text-industrial-200 text-sm leading-relaxed">
              {rootCause.explanation}
            </p>
          </div>

          {/* Recommended Action */}
          <div className="bg-blue-900/20 border border-blue-800 rounded p-3">
            <div className="flex items-start gap-2">
              <span className="text-blue-400 text-lg">💡</span>
              <div className="flex-1">
                <div className="text-blue-400 text-xs font-semibold mb-1">Recommended Action</div>
                <p className="text-industrial-200 text-sm leading-relaxed">
                  {rootCause.recommended_action}
                </p>
              </div>
            </div>
          </div>

          {/* Correlation Metadata */}
          {rootCause.correlation_metadata && (
            <div className="bg-industrial-800 rounded p-3 text-xs">
              <div className="text-industrial-400 mb-2">Correlation Details</div>
              <div className="space-y-1">
                <div className="flex justify-between">
                  <span className="text-industrial-500">Correlation Strength:</span>
                  <span className="text-industrial-200">
                    {Math.round(rootCause.correlation_metadata.correlation_strength * 100)}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-industrial-500">Temporal Window:</span>
                  <span className="text-industrial-200">
                    {rootCause.correlation_metadata.temporal_window_seconds}s
                  </span>
                </div>
                {rootCause.correlation_metadata.propagation_pattern && (
                  <div className="mt-2 pt-2 border-t border-industrial-700">
                    <span className="text-industrial-500">Propagation:</span>
                    <p className="text-industrial-200 mt-1 font-mono text-xs">
                      {rootCause.correlation_metadata.propagation_pattern}
                    </p>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Detected Anomalies Count */}
          <div className="text-center pt-2 border-t border-industrial-800">
            <span className="text-industrial-500 text-xs">
              {rootCause.detected_anomalies.length} anomalies detected
            </span>
          </div>
        </motion.div>
      </AnimatePresence>
    </div>
  );
}
