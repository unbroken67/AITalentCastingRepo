// Complete Project Report Component - Shows Script, Candidates, and Video Analysis
import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Alert,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Divider,
  Stack,
  LinearProgress,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Person as PersonIcon,
  VideoLibrary as VideoIcon,
  Movie as MovieIcon,
  Assessment as AssessmentIcon,
} from '@mui/icons-material';
import { reportService } from '../services/reportService';
import type { CompleteProjectReport } from '../types/report.types';

interface CompleteProjectReportProps {
  projectId: string;
}

export default function CompleteProjectReport({ projectId }: CompleteProjectReportProps) {
  const [expandedRole, setExpandedRole] = useState<string | null>(null);
  const [expandedCandidate, setExpandedCandidate] = useState<string | null>(null);

  const { data, isLoading, error } = useQuery<CompleteProjectReport>({
    queryKey: ['complete-project-report', projectId],
    queryFn: () => reportService.getCompleteProjectReport(projectId),
  });

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error">
        Failed to load project report. Please try again later.
      </Alert>
    );
  }

  if (!data) {
    return (
      <Alert severity="info">
        No project data available
      </Alert>
    );
  }

  const getScoreColor = (score: number | null) => {
    if (!score) return 'default';
    if (score >= 8.5) return 'success';
    if (score >= 7.0) return 'info';
    if (score >= 5.0) return 'warning';
    return 'error';
  };

  const getRecommendationColor = (recommendation: string) => {
    if (recommendation.toLowerCase().includes('strong')) return 'success';
    if (recommendation.toLowerCase().includes('yes')) return 'info';
    if (recommendation.toLowerCase().includes('maybe')) return 'warning';
    return 'default';
  };

  return (
    <Box>
      {/* Project Header */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" justifyContent="space-between" alignItems="start">
            <Box>
              <Typography variant="h4" fontWeight="bold" gutterBottom>
                {data.project.name}
              </Typography>
              <Typography variant="body1" color="text.secondary">
                {data.script.filename}
              </Typography>
              <Box display="flex" gap={1} mt={1}>
                <Chip label={data.project.genre} size="small" color="primary" />
                <Chip label={data.project.status} size="small" />
              </Box>
            </Box>
            <Box textAlign="right">
              <Typography variant="caption" color="text.secondary" display="block">
                Created: {data.project.created_at ? new Date(data.project.created_at).toLocaleDateString() : 'N/A'}
              </Typography>
            </Box>
          </Box>

          {/* Summary Stats */}
          <Box display="flex" gap={2} sx={{ mt: 2, flexWrap: 'wrap' }}>
            <Card variant="outlined" sx={{ flex: '1 1 200px' }}>
              <CardContent>
                <Typography variant="caption" color="text.secondary">Total Roles</Typography>
                <Typography variant="h5" fontWeight="bold">{data.summary.total_roles}</Typography>
              </CardContent>
            </Card>
            <Card variant="outlined" sx={{ flex: '1 1 200px' }}>
              <CardContent>
                <Typography variant="caption" color="text.secondary">Total Candidates</Typography>
                <Typography variant="h5" fontWeight="bold">{data.summary.total_candidates}</Typography>
              </CardContent>
            </Card>
            <Card variant="outlined" sx={{ flex: '1 1 200px' }}>
              <CardContent>
                <Typography variant="caption" color="text.secondary">Shortlisted</Typography>
                <Typography variant="h5" fontWeight="bold" color="primary.main">
                  {data.summary.total_shortlisted}
                </Typography>
              </CardContent>
            </Card>
            <Card variant="outlined" sx={{ flex: '1 1 200px' }}>
              <CardContent>
                <Typography variant="caption" color="text.secondary">Analyzed</Typography>
                <Typography variant="h5" fontWeight="bold" color="success.main">
                  {data.summary.total_analyzed}
                </Typography>
                <LinearProgress 
                  variant="determinate" 
                  value={data.summary.completion_rate} 
                  sx={{ mt: 1 }}
                  color={data.summary.completion_rate === 100 ? 'success' : 'primary'}
                />
                <Typography variant="caption" color="text.secondary">
                  {data.summary.completion_rate}% Complete
                </Typography>
              </CardContent>
            </Card>
          </Box>
        </CardContent>
      </Card>

      {/* Script Content */}
      {data.script.content && (
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h5" fontWeight="bold" gutterBottom>
              <MovieIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
              Script
            </Typography>
            <Divider sx={{ my: 2 }} />
            <Box sx={{
              maxHeight: '400px',
              overflow: 'auto',
              bgcolor: 'grey.50',
              p: 2,
              borderRadius: 1,
              fontFamily: 'monospace',
              fontSize: '0.875rem',
              whiteSpace: 'pre-wrap'
            }}>
              {data.script.content}
            </Box>
          </CardContent>
        </Card>
      )}

      {/* Roles and Candidates */}
      <Typography variant="h5" fontWeight="bold" gutterBottom>
        <MovieIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        Roles & Casting
      </Typography>

      <Stack spacing={2}>
        {data.roles.map((role) => (
          <Accordion
            key={role.id}
            expanded={expandedRole === role.id}
            onChange={(_, isExpanded) => setExpandedRole(isExpanded ? role.id : null)}
          >
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box display="flex" alignItems="center" justifyContent="space-between" width="100%" pr={2}>
                <Box>
                  <Typography variant="h6" fontWeight="bold">
                    {role.character_name}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {role.importance} • {role.total_candidates} candidates
                  </Typography>
                </Box>
                <Box display="flex" gap={1}>
                  <Chip 
                    label={`${role.shortlisted_count} Shortlisted`} 
                    size="small" 
                    color="primary"
                  />
                  <Chip 
                    label={`${role.analyzed_count} Analyzed`} 
                    size="small" 
                    color="success"
                  />
                </Box>
              </Box>
            </AccordionSummary>

            <AccordionDetails>
              <Divider sx={{ mb: 2 }} />
              
              {/* Role Requirements */}
              {role.requirements && (
                <Card variant="outlined" sx={{ mb: 2, bgcolor: 'background.paper' }}>
                  <CardContent>
                    <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                      <AssessmentIcon sx={{ fontSize: 18, mr: 1, verticalAlign: 'middle' }} />
                      Role Requirements
                    </Typography>
                    
                    <Stack spacing={2}>
                      {/* Character Name */}
                      {role.requirements.character_name && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Character Name:
                          </Typography>
                          <Typography variant="body2">
                            {String(role.requirements.character_name)}
                          </Typography>
                        </Box>
                      )}

                      {/* Importance */}
                      {role.requirements.importance && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Importance:
                          </Typography>
                          <Typography variant="body2">
                            {String(role.requirements.importance)}
                          </Typography>
                        </Box>
                      )}

                      {/* Demographics */}
                      {role.requirements.demographics && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Demographics:
                          </Typography>
                          <Typography variant="body2">
                            {typeof role.requirements.demographics === 'object' 
                              ? Object.entries(role.requirements.demographics as Record<string, unknown>)
                                  .map(([key, value]) => `${key}: ${value}`)
                                  .join(', ')
                              : String(role.requirements.demographics)
                            }
                          </Typography>
                        </Box>
                      )}

                      {/* Physical Requirements */}
                      {role.requirements.physical_requirements && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Physical Requirements:
                          </Typography>
                          <Typography variant="body2">
                            {typeof role.requirements.physical_requirements === 'object'
                              ? Object.entries(role.requirements.physical_requirements as Record<string, unknown>)
                                  .map(([key, value]) => `${key}: ${value}`)
                                  .join(', ')
                              : String(role.requirements.physical_requirements)
                            }
                          </Typography>
                        </Box>
                      )}

                      {/* Personality Traits */}
                      {role.requirements.personality_traits && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Personality Traits:
                          </Typography>
                          <Typography variant="body2">
                            {Array.isArray(role.requirements.personality_traits)
                              ? role.requirements.personality_traits.join(', ')
                              : typeof role.requirements.personality_traits === 'object'
                              ? Object.entries(role.requirements.personality_traits as Record<string, unknown>)
                                  .map(([key, value]) => `${key}: ${value}`)
                                  .join(', ')
                              : String(role.requirements.personality_traits)
                            }
                          </Typography>
                        </Box>
                      )}

                      {/* Skills Required */}
                      {role.requirements.skills_required && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Skills Required:
                          </Typography>
                          <Typography variant="body2">
                            {Array.isArray(role.requirements.skills_required)
                              ? role.requirements.skills_required.join(', ')
                              : String(role.requirements.skills_required)
                            }
                          </Typography>
                        </Box>
                      )}

                      {/* Emotional Range */}
                      {role.requirements.emotional_range && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Emotional Range:
                          </Typography>
                          <Typography variant="body2">
                            {Array.isArray(role.requirements.emotional_range)
                              ? role.requirements.emotional_range.join(', ')
                              : String(role.requirements.emotional_range)
                            }
                          </Typography>
                        </Box>
                      )}

                      {/* Character Arc */}
                      {role.requirements.character_arc && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Character Arc:
                          </Typography>
                          <Typography variant="body2">
                            {String(role.requirements.character_arc)}
                          </Typography>
                        </Box>
                      )}

                      {/* Key Scenes */}
                      {role.requirements.key_scenes && (
                        <Box>
                          <Typography variant="caption" fontWeight="bold" color="primary">
                            Key Scenes:
                          </Typography>
                          <Typography variant="body2">
                            {Array.isArray(role.requirements.key_scenes)
                              ? role.requirements.key_scenes.join(', ')
                              : String(role.requirements.key_scenes)
                            }
                          </Typography>
                        </Box>
                      )}
                    </Stack>
                  </CardContent>
                </Card>
              )}

              {/* Candidates */}
              <Typography variant="subtitle1" fontWeight="bold" gutterBottom sx={{ mt: 2 }}>
                Candidates
              </Typography>
              <Stack spacing={1}>
                {role.candidates
                  .filter(c => c.is_shortlisted)
                  .sort((a, b) => (b.match_score || 0) - (a.match_score || 0))
                  .map((candidate) => (
                    <Accordion
                      key={candidate.id}
                      expanded={expandedCandidate === candidate.id}
                      onChange={(_, isExpanded) => setExpandedCandidate(isExpanded ? candidate.id : null)}
                      sx={{ border: '1px solid', borderColor: 'divider' }}
                    >
                      <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                        <Box display="flex" alignItems="center" justifyContent="space-between" width="100%" pr={2}>
                          <Box display="flex" alignItems="center" gap={2}>
                            <PersonIcon color={candidate.is_shortlisted ? 'primary' : 'disabled'} />
                            <Box>
                              <Typography variant="subtitle1" fontWeight="bold">
                                {candidate.talent_name}
                              </Typography>
                              <Typography variant="caption" color="text.secondary">
                                {candidate.talent_id}
                              </Typography>
                            </Box>
                          </Box>

                          <Box display="flex" alignItems="center" gap={2}>
                            {candidate.match_score && (
                              <Box textAlign="center">
                                <Typography variant="body2" fontWeight="bold" color="primary">
                                  {(candidate.match_score * 100).toFixed(0)}%
                                </Typography>
                                <Typography variant="caption" color="text.secondary">
                                  Match
                                </Typography>
                              </Box>
                            )}
                            {candidate.video_analysis && (
                              <Box textAlign="center">
                                <Box display="flex" alignItems="center" gap={0.5}>
                                  <VideoIcon sx={{ fontSize: 16, color: 'success.main' }} />
                                  <Typography variant="body2" fontWeight="bold" color="success.main">
                                    {candidate.video_analysis.overall_score?.toFixed(1) || 'N/A'}
                                  </Typography>
                                </Box>
                                <Typography variant="caption" color="text.secondary">
                                  Video Score
                                </Typography>
                              </Box>
                            )}
                            {candidate.video_analysis && (
                              <Chip
                                label={candidate.video_analysis.recommendation}
                                size="small"
                                color={getRecommendationColor(candidate.video_analysis.recommendation)}
                              />
                            )}
                          </Box>
                        </Box>
                      </AccordionSummary>

                      <AccordionDetails>
                        <Divider sx={{ mb: 2 }} />
                        
                        {/* Match Reasoning */}
                        {candidate.match_reasoning && (
                          <Box sx={{ mb: 2 }}>
                            <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                              Match Reasoning
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                              {candidate.match_reasoning}
                            </Typography>
                          </Box>
                        )}

                        {/* Video Analysis */}
                        {candidate.video_analysis && candidate.video_analysis.analysis_results && (
                          <Card variant="outlined" sx={{ mt: 2, bgcolor: 'success.50' }}>
                            <CardContent>
                              <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                                <VideoIcon sx={{ fontSize: 18, mr: 1, verticalAlign: 'middle' }} />
                                Video Analysis Results
                              </Typography>
                              
                              {/* Director's Notes */}
                              {(() => {
                                const results = candidate.video_analysis?.analysis_results as Record<string, unknown>;
                                const directorNotes = results?.director_notes;
                                if (directorNotes && typeof directorNotes === 'string') {
                                  return (
                                    <Box sx={{ mb: 2 }}>
                                      <Typography variant="caption" fontWeight="bold" color="text.secondary">
                                        Director's Notes:
                                      </Typography>
                                      <Typography variant="body2" sx={{ mt: 0.5, fontStyle: 'italic' }}>
                                        "{directorNotes}"
                                      </Typography>
                                    </Box>
                                  );
                                }
                                return null;
                              })()}

                              {/* Performance Analysis */}
                              {(() => {
                                const results = candidate.video_analysis?.analysis_results as Record<string, unknown>;
                                const perfAnalysis = results?.performance_analysis;
                                if (perfAnalysis && typeof perfAnalysis === 'object') {
                                  return (
                                    <Box sx={{ mt: 2 }}>
                                      <Typography variant="caption" fontWeight="bold" color="text.secondary" display="block" gutterBottom>
                                        Performance Breakdown:
                                      </Typography>
                                      <Box display="flex" gap={1} flexWrap="wrap">
                                        {Object.entries(perfAnalysis as Record<string, unknown>).map(([key, value]) => {
                                          if (typeof value === 'object' && value !== null && 'score' in value) {
                                            const score = (value as { score: number }).score;
                                            return (
                                              <Chip
                                                key={key}
                                                label={`${key.replace(/_/g, ' ')}: ${score}/10`}
                                                size="small"
                                                color={getScoreColor(score)}
                                              />
                                            );
                                          }
                                          return null;
                                        })}
                                      </Box>
                                    </Box>
                                  );
                                }
                                return null;
                              })()}

                              <Typography variant="caption" color="text.secondary" sx={{ mt: 2, display: 'block' }}>
                                Analyzed: {candidate.video_analysis.analyzed_at ? new Date(candidate.video_analysis.analyzed_at).toLocaleString() : 'N/A'}
                              </Typography>
                            </CardContent>
                          </Card>
                        )}

                        {!candidate.video_analysis && (
                          <Alert severity="info" sx={{ mt: 2 }}>
                            No video analysis available for this candidate
                          </Alert>
                        )}
                      </AccordionDetails>
                    </Accordion>
                  ))}
              </Stack>

              {role.candidates.filter(c => c.is_shortlisted).length === 0 && (
                <Alert severity="info">
                  No shortlisted candidates for this role
                </Alert>
              )}
            </AccordionDetails>
          </Accordion>
        ))}
      </Stack>
    </Box>
  );
}
