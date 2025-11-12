// Video Analysis Report Component
import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Alert,
  Chip,
  LinearProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider,
  Stack,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  VideoLibrary as VideoIcon,
  Star as StarIcon,
} from '@mui/icons-material';
import { reportService } from '../services/reportService';

interface VideoAnalysisReportProps {
  projectId: string;
}

// Component to display performance analysis breakdown
const PerformanceBreakdown: React.FC<{ performanceAnalysis: Record<string, unknown>; directorNotes?: string }> = ({ 
  performanceAnalysis, 
  directorNotes 
}) => {
  if (!performanceAnalysis || Object.keys(performanceAnalysis).length === 0) {
    return (
      <Alert severity="info">
        No detailed performance analysis available
      </Alert>
    );
  }

  const getScoreColor = (score: number) => {
    if (score >= 8.5) return 'success.main';
    if (score >= 7.0) return 'info.main';
    if (score >= 5.0) return 'warning.main';
    return 'error.main';
  };

  return (
    <Box>
      {/* Performance Breakdown */}
      <Typography variant="subtitle2" fontWeight="bold" gutterBottom sx={{ mt: 2 }}>
        📊 Performance Breakdown
      </Typography>
      
      <Stack spacing={2} sx={{ mt: 2 }}>
        {Object.entries(performanceAnalysis).map(([key, value]: [string, unknown]) => {
          if (typeof value === 'object' && value !== null && 'score' in value) {
            const typedValue = value as Record<string, unknown>;
            const label = key.replace(/_/g, ' ').replace(/\b\w/g, (l) => l.toUpperCase());
            const score = typeof typedValue.score === 'number' ? typedValue.score : 0;
            const reasoning = typeof typedValue.reasoning === 'string' ? typedValue.reasoning : '';
            
            return (
              <Card key={key} variant="outlined">
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="subtitle2" fontWeight="bold">
                      {label}
                    </Typography>
                    <Chip 
                      label={`${score.toFixed(1)}/10`}
                      size="small"
                      sx={{ bgcolor: getScoreColor(score), color: 'white' }}
                    />
                  </Box>
                  
                  {reasoning && (
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                      {reasoning}
                    </Typography>
                  )}
                  
                  {/* Display strengths if available */}
                  {Array.isArray(typedValue.strengths) && typedValue.strengths.length > 0 && (
                    <Box sx={{ mt: 1 }}>
                      <Typography variant="caption" fontWeight="bold" color="success.main">
                        Strengths:
                      </Typography>
                      <Box display="flex" gap={0.5} flexWrap="wrap" mt={0.5}>
                        {typedValue.strengths.map((strength, idx) => (
                          <Chip key={idx} label={String(strength)} size="small" color="success" variant="outlined" />
                        ))}
                      </Box>
                    </Box>
                  )}
                  
                  {/* Display improvements if available */}
                  {Array.isArray(typedValue.improvements) && typedValue.improvements.length > 0 && (
                    <Box sx={{ mt: 1 }}>
                      <Typography variant="caption" fontWeight="bold" color="warning.main">
                        Areas for Improvement:
                      </Typography>
                      <Box display="flex" gap={0.5} flexWrap="wrap" mt={0.5}>
                        {typedValue.improvements.map((improvement, idx) => (
                          <Chip key={idx} label={String(improvement)} size="small" color="warning" variant="outlined" />
                        ))}
                      </Box>
                    </Box>
                  )}
                  
                  {/* Display emotions demonstrated if available */}
                  {Array.isArray(typedValue.emotions_demonstrated) && typedValue.emotions_demonstrated.length > 0 && (
                    <Box sx={{ mt: 1 }}>
                      <Typography variant="caption" fontWeight="bold">
                        Emotions Demonstrated:
                      </Typography>
                      <Box display="flex" gap={0.5} flexWrap="wrap" mt={0.5}>
                        {typedValue.emotions_demonstrated.map((emotion, idx) => (
                          <Chip key={idx} label={String(emotion)} size="small" variant="outlined" />
                        ))}
                      </Box>
                    </Box>
                  )}
                  
                  {/* Display match points if available */}
                  {Array.isArray(typedValue.match_points) && typedValue.match_points.length > 0 && (
                    <Box sx={{ mt: 1 }}>
                      <Typography variant="caption" fontWeight="bold" color="success.main">
                        Character Match Points:
                      </Typography>
                      <Stack spacing={0.5} mt={0.5}>
                        {typedValue.match_points.map((point, idx) => (
                          <Typography key={idx} variant="caption" color="text.secondary">
                            • {String(point)}
                          </Typography>
                        ))}
                      </Stack>
                    </Box>
                  )}
                </CardContent>
              </Card>
            );
          }
          return null;
        })}
      </Stack>
      
      {/* Director's Notes */}
      {directorNotes && (
        <Card variant="outlined" sx={{ mt: 2, bgcolor: 'primary.50' }}>
          <CardContent>
            <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
              🎬 Director's Notes
            </Typography>
            <Typography variant="body2" fontStyle="italic">
              "{directorNotes}"
            </Typography>
          </CardContent>
        </Card>
      )}
      
      {/* Overall Assessment */}
      {typeof performanceAnalysis.overall_assessment === 'string' && (
        <Card variant="outlined" sx={{ mt: 2 }}>
          <CardContent>
            <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
              📝 Overall Assessment
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {performanceAnalysis.overall_assessment}
            </Typography>
          </CardContent>
        </Card>
      )}
      
      {/* Standout Qualities */}
      {Array.isArray(performanceAnalysis.standout_qualities) && performanceAnalysis.standout_qualities.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="caption" fontWeight="bold" color="success.main">
            ⭐ Standout Qualities:
          </Typography>
          <Box display="flex" gap={0.5} flexWrap="wrap" mt={0.5}>
            {performanceAnalysis.standout_qualities.map((quality, idx) => (
              <Chip key={idx} label={String(quality)} size="small" color="success" />
            ))}
          </Box>
        </Box>
      )}
      
      {/* Development Areas */}
      {Array.isArray(performanceAnalysis.development_areas) && performanceAnalysis.development_areas.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="caption" fontWeight="bold" color="warning.main">
            📈 Development Areas:
          </Typography>
          <Box display="flex" gap={0.5} flexWrap="wrap" mt={0.5}>
            {performanceAnalysis.development_areas.map((area, idx) => (
              <Chip key={idx} label={String(area)} size="small" color="warning" />
            ))}
          </Box>
        </Box>
      )}
    </Box>
  );
};

export default function VideoAnalysisReport({ projectId }: VideoAnalysisReportProps) {
  const [expandedCandidate, setExpandedCandidate] = useState<string | null>(null);

  const { data, isLoading, error } = useQuery({
    queryKey: ['video-analysis', projectId],
    queryFn: () => reportService.getProjectVideoAnalysis(projectId),
    refetchInterval: (query) => {
      const data = query.state.data;
      // Continue polling if there are pending analyses
      return data && data.pending_analysis > 0 ? 3000 : false;
    },
  });

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error">
        Failed to load video analysis. Please try again later.
      </Alert>
    );
  }

  if (!data || data.total_shortlisted === 0) {
    return (
      <Card>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <VideoIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary">
            No shortlisted candidates for video analysis
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Shortlist candidates from the Talent Matching page to analyze their videos
          </Typography>
        </CardContent>
      </Card>
    );
  }

  const getRecommendationColor = (recommendation: string) => {
    if (recommendation.includes('Highly Recommended')) return 'success';
    if (recommendation.includes('Recommended')) return 'info';
    if (recommendation.includes('Reservations')) return 'warning';
    return 'default';
  };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h5" fontWeight="bold" gutterBottom>
            {data.project_name} - Video Analysis
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {data.analyzed} of {data.total_shortlisted} candidates analyzed
          </Typography>
        </Box>
        {data.pending_analysis > 0 && (
          <Chip
            label={`${data.pending_analysis} Pending`}
            color="warning"
            size="small"
          />
        )}
      </Box>

      {data.pending_analysis > 0 && (
        <Box sx={{ mb: 3 }}>
          <LinearProgress
            variant="determinate"
            value={(data.analyzed / data.total_shortlisted) * 100}
          />
          <Typography variant="caption" color="text.secondary" sx={{ mt: 0.5, display: 'block' }}>
            Analysis in progress... This page will update automatically
          </Typography>
        </Box>
      )}

      <Stack spacing={2}>
        {data.results.map((result) => (
          <Accordion
            key={result.candidate_id}
            expanded={expandedCandidate === result.candidate_id}
            onChange={(_, isExpanded) =>
              setExpandedCandidate(isExpanded ? result.candidate_id : null)
            }
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box
                display="flex"
                alignItems="center"
                justifyContent="space-between"
                width="100%"
                pr={2}
              >
                <Box display="flex" alignItems="center" gap={2} flexGrow={1}>
                  <VideoIcon color={result.overall_score !== null ? 'primary' : 'disabled'} />
                  <Box>
                    <Typography variant="subtitle1" fontWeight="bold">
                      {result.candidate_name}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {result.role_name} • Match Score: {result.match_score.toFixed(0)}%
                    </Typography>
                  </Box>
                </Box>

                <Box display="flex" alignItems="center" gap={2}>
                  {result.overall_score !== null ? (
                    <>
                      <Box textAlign="right">
                        <Box display="flex" alignItems="center" gap={0.5}>
                          <StarIcon sx={{ fontSize: 20, color: 'primary.main' }} />
                          <Typography variant="h6" color="primary">
                            {result.overall_score.toFixed(1)}
                          </Typography>
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          Overall Score
                        </Typography>
                      </Box>
                      <Chip
                        label={result.recommendation}
                        color={getRecommendationColor(result.recommendation)}
                        size="small"
                      />
                    </>
                  ) : (
                    <Chip label="Not Analyzed" size="small" />
                  )}
                </Box>
              </Box>
            </AccordionSummary>

            <AccordionDetails>
              {result.analysis ? (
                <Box>
                  <Divider sx={{ mb: 2 }} />
                  <PerformanceBreakdown 
                    performanceAnalysis={(result.analysis as unknown as Record<string, unknown>).performance_analysis as Record<string, unknown> || result.analysis as unknown as Record<string, unknown>}
                    directorNotes={(result.analysis as unknown as Record<string, unknown>).director_notes as string | undefined}
                  />
                </Box>
              ) : (
                <Alert severity="info">
                  {result.recommendation || 'Video analysis pending or not available'}
                </Alert>
              )}
            </AccordionDetails>
          </Accordion>
        ))}
      </Stack>
    </Box>
  );
}
