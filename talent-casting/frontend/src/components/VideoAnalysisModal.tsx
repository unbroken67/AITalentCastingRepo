import { useEffect, useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  LinearProgress,
  Card,
  CardContent,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Alert,
  Stack,
  CircularProgress,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  PlayCircle as PlayIcon,
  Psychology as SkillIcon,
  Mood as EmotionIcon,
  Build as TechIcon,
  Star as FitIcon,
  AutoAwesome as PresenceIcon,
} from '@mui/icons-material';
import { talentService } from '../services/talentService';
import type { VideoAnalysisTask, VideoAnalysisDimension } from '../types/talent.types';

interface VideoAnalysisModalProps {
  open: boolean;
  onClose: () => void;
  taskId: string | null;
  onComplete?: (results: VideoAnalysisTask) => void;
}

const VideoAnalysisModal: React.FC<VideoAnalysisModalProps> = ({
  open,
  onClose,
  taskId,
  onComplete,
}) => {
  const [analysisData, setAnalysisData] = useState<VideoAnalysisTask | null>(null);
  const [polling, setPolling] = useState(false);
  const [expandedAccordions, setExpandedAccordions] = useState<Set<number>>(new Set());

  const pollAnalysisStatus = async () => {
    if (!taskId) return;

    const pollInterval = setInterval(async () => {
      try {
        const status = await talentService.getAnalysisStatus(taskId);
        setAnalysisData(status);

        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(pollInterval);
          setPolling(false);

          // Fetch complete results with full analysis data
          if (status.status === 'completed') {
            try {
              const fullResults = await talentService.getAnalysisResults(taskId);
              setAnalysisData(fullResults);
              console.log('✅ Loaded complete video analysis results:', fullResults);
              if (onComplete) {
                onComplete(fullResults);
              }
            } catch (error) {
              console.error('Error fetching complete results:', error);
              // Fall back to status data if results fetch fails
              if (onComplete) {
                onComplete(status);
              }
            }
          }
        }
      } catch (error) {
        console.error('Error polling analysis status:', error);
        clearInterval(pollInterval);
        setPolling(false);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(pollInterval);
  };

  useEffect(() => {
    if (open && taskId) {
      setPolling(true);
      pollAnalysisStatus();
    } else {
      setPolling(false);
      setAnalysisData(null);
      setExpandedAccordions(new Set());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, taskId]);

  // Auto-expand first accordion when data loads
  useEffect(() => {
    if (analysisData && analysisData.results.length === 1) {
      setExpandedAccordions(new Set([0]));
    } else if (analysisData && analysisData.results.length > 1) {
      // Don't auto-expand if multiple results
      setExpandedAccordions(new Set());
    }
  }, [analysisData]);

  const getRecommendationColor = (rec: string) => {
    switch (rec) {
      case 'strong_yes':
        return 'success';
      case 'yes':
        return 'info';
      case 'maybe':
        return 'warning';
      case 'no':
        return 'error';
      default:
        return 'default';
    }
  };

  const getRecommendationLabel = (rec: string) => {
    switch (rec) {
      case 'strong_yes':
        return 'Strong Yes';
      case 'yes':
        return 'Yes';
      case 'maybe':
        return 'Maybe';
      case 'no':
        return 'No';
      default:
        return rec;
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 8.5) return 'success.main';
    if (score >= 7.0) return 'info.main';
    if (score >= 5.0) return 'warning.main';
    return 'error.main';
  };

  const renderDimensionCard = (
    icon: React.ReactNode,
    title: string,
    dimension: VideoAnalysisDimension & { strengths?: string[]; improvements?: string[]; match_points?: string[]; emotions_demonstrated?: string[] } | undefined
  ) => {
    if (!dimension) return null;

    return (
      <Card variant="outlined" sx={{ height: '100%' }}>
        <CardContent>
          <Box display="flex" alignItems="center" gap={1} mb={1}>
            {icon}
            <Typography variant="subtitle2" fontWeight="bold">
              {title}
            </Typography>
          </Box>
          <Box display="flex" alignItems="baseline" gap={1} mb={1}>
            <Typography variant="h4" sx={{ color: getScoreColor(dimension.score) }}>
              {dimension.score.toFixed(1)}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              / 10
            </Typography>
          </Box>
          <Typography variant="body2" color="text.secondary" paragraph>
            {dimension.reasoning}
          </Typography>
          
          {dimension.strengths && dimension.strengths.length > 0 && (
            <Box sx={{ mt: 1 }}>
              <Typography variant="caption" color="success.main" fontWeight="bold">
                Strengths:
              </Typography>
              {dimension.strengths.map((strength: string, idx: number) => (
                <Typography key={idx} variant="caption" display="block" sx={{ ml: 1 }}>
                  • {strength}
                </Typography>
              ))}
            </Box>
          )}
          
          {dimension.improvements && dimension.improvements.length > 0 && (
            <Box sx={{ mt: 1 }}>
              <Typography variant="caption" color="warning.main" fontWeight="bold">
                Areas for Improvement:
              </Typography>
              {dimension.improvements.map((improvement: string, idx: number) => (
                <Typography key={idx} variant="caption" display="block" sx={{ ml: 1 }}>
                  • {improvement}
                </Typography>
              ))}
            </Box>
          )}

          {dimension.key_moments && dimension.key_moments.length > 0 && (
            <Box sx={{ mt: 2 }}>
              <Typography variant="caption" color="text.secondary" fontWeight="bold">
                Key Moments:
              </Typography>
              {dimension.key_moments.map((moment: string, idx: number) => (
                <Chip
                  key={idx}
                  label={moment}
                  size="small"
                  sx={{ mr: 0.5, mb: 0.5, mt: 0.5 }}
                  variant="outlined"
                />
              ))}
            </Box>
          )}
        </CardContent>
      </Card>
    );
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="lg" fullWidth>
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          <PlayIcon />
          Video Analysis Results
        </Box>
      </DialogTitle>
      
      <DialogContent>
        {!analysisData && polling && (
          <Box display="flex" justifyContent="center" alignItems="center" py={4}>
            <CircularProgress />
            <Typography sx={{ ml: 2 }}>Loading analysis...</Typography>
          </Box>
        )}

        {analysisData && (
          <Box>
            {/* Progress Bar */}
            {analysisData.status !== 'completed' && (
              <Box sx={{ mb: 3 }}>
                <Box display="flex" justifyContent="space-between" mb={1}>
                  <Typography variant="body2">
                    Processing: {analysisData.progress} / {analysisData.total}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {Math.round((analysisData.progress / analysisData.total) * 100)}%
                  </Typography>
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={(analysisData.progress / analysisData.total) * 100}
                />
              </Box>
            )}

            {/* Results */}
            <Stack spacing={3}>
              {analysisData.results.map((result, index) => (
                <Accordion 
                  key={index} 
                  expanded={expandedAccordions.has(index)}
                  onChange={(_, isExpanded) => {
                    const newExpanded = new Set(expandedAccordions);
                    if (isExpanded) {
                      newExpanded.add(index);
                    } else {
                      newExpanded.delete(index);
                    }
                    setExpandedAccordions(newExpanded);
                  }}
                >
                  <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                    <Box display="flex" alignItems="center" gap={2} width="100%">
                      {result.status === 'completed' ? (
                        <CheckIcon color="success" />
                      ) : result.status === 'failed' ? (
                        <ErrorIcon color="error" />
                      ) : (
                        <CircularProgress size={20} />
                      )}
                      
                      <Typography variant="h6" sx={{ flex: 1 }}>
                        {result.candidate_name}
                      </Typography>

                      {result.overall_score !== undefined && (
                        <Chip
                          label={`Score: ${result.overall_score.toFixed(1)}`}
                          color="primary"
                          size="small"
                        />
                      )}

                      {result.recommendation && (
                        <Chip
                          label={getRecommendationLabel(result.recommendation)}
                          color={getRecommendationColor(result.recommendation)}
                          size="small"
                        />
                      )}
                    </Box>
                  </AccordionSummary>

                  <AccordionDetails>
                    {result.status === 'failed' && (
                      <Alert severity="error" sx={{ mb: 2 }}>
                        {result.error || 'Analysis failed'}
                      </Alert>
                    )}

                    {result.status === 'completed' && result.analysis_results && (
                      <Box>
                        {/* Director Notes */}
                        {result.analysis_results.director_notes && (
                          <Alert severity="info" sx={{ mb: 3 }}>
                            <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                              Director's Notes
                            </Typography>
                            <Typography variant="body2">
                              {result.analysis_results.director_notes}
                            </Typography>
                          </Alert>
                        )}

                        {/* Performance Dimensions */}
                        {result.analysis_results.performance_analysis && (
                          <Box sx={{ mb: 3 }}>
                            <Typography variant="h6" gutterBottom>
                              Performance Analysis
                            </Typography>
                            <Stack spacing={2}>
                              {renderDimensionCard(
                                <SkillIcon color="primary" />,
                                'Acting Skills',
                                result.analysis_results.performance_analysis.acting_skills
                              )}
                              {renderDimensionCard(
                                <EmotionIcon color="secondary" />,
                                'Emotional Range',
                                result.analysis_results.performance_analysis.emotional_range
                              )}
                              {renderDimensionCard(
                                <TechIcon color="info" />,
                                'Technical Skills',
                                result.analysis_results.performance_analysis.technical_skills
                              )}
                              {renderDimensionCard(
                                <FitIcon color="success" />,
                                'Character Fit',
                                result.analysis_results.performance_analysis.character_fit
                              )}
                              {renderDimensionCard(
                                <PresenceIcon color="warning" />,
                                'Presence & Charisma',
                                result.analysis_results.performance_analysis.presence_charisma
                              )}
                            </Stack>
                          </Box>
                        )}

                        {/* Standout Qualities */}
                        {result.analysis_results.performance_analysis?.standout_qualities && (
                          <Box sx={{ mb: 2 }}>
                            <Typography variant="subtitle2" gutterBottom>
                              Standout Qualities:
                            </Typography>
                            <Box display="flex" gap={1} flexWrap="wrap">
                              {result.analysis_results.performance_analysis.standout_qualities.map(
                                (quality: string, idx: number) => (
                                  <Chip key={idx} label={quality} color="success" size="small" />
                                )
                              )}
                            </Box>
                          </Box>
                        )}

                        {/* Development Areas */}
                        {result.analysis_results.performance_analysis?.development_areas && (
                          <Box>
                            <Typography variant="subtitle2" gutterBottom>
                              Development Areas:
                            </Typography>
                            <Box display="flex" gap={1} flexWrap="wrap">
                              {result.analysis_results.performance_analysis.development_areas.map(
                                (area: string, idx: number) => (
                                  <Chip key={idx} label={area} color="warning" size="small" />
                                )
                              )}
                            </Box>
                          </Box>
                        )}
                      </Box>
                    )}
                  </AccordionDetails>
                </Accordion>
              ))}
            </Stack>
          </Box>
        )}
      </DialogContent>

      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default VideoAnalysisModal;
