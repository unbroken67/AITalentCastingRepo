// Talent Matching Page
import { useState, useEffect } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  LinearProgress,
  Alert,
  Chip,
  Stack,
  Avatar,
  Divider,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  IconButton,
  Tooltip,
  Snackbar,
} from '@mui/material';
import {
  Person as PersonIcon,
  Star as StarIcon,
  TrendingUp as TrendingIcon,
  ExpandMore as ExpandMoreIcon,
  Description as DescriptionIcon,
  CheckCircle as CheckCircleIcon,
  VideoLibrary as VideoIcon,
} from '@mui/icons-material';
import { talentService } from '../services/talentService';
import VideoAnalysisModal from '../components/VideoAnalysisModal';
import type { ScriptAnalysis } from '../types/script.types';
import type { TalentMatch, MatchedCandidate, VideoAnalysisTask } from '../types/talent.types';

export default function TalentMatchingPage() {
  const location = useLocation();
  const [scriptAnalysis, setScriptAnalysis] = useState<ScriptAnalysis | null>(null);
  const [matches, setMatches] = useState<TalentMatch[]>([]);
  const [selectedCandidate, setSelectedCandidate] = useState<MatchedCandidate | null>(null);
  const [shortlistedCandidates, setShortlistedCandidates] = useState<Set<string>>(new Set());
  const [videoAnalysisTaskId, setVideoAnalysisTaskId] = useState<string | null>(null);
  const [showVideoAnalysis, setShowVideoAnalysis] = useState(false);
  const [videoAnalysisResults, setVideoAnalysisResults] = useState<VideoAnalysisTask | null>(null);
  const [analysisProgress, setAnalysisProgress] = useState<{ current: number; total: number } | null>(null);
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' | 'info' }>({
    open: false,
    message: '',
    severity: 'info',
  });

  useEffect(() => {
    if (location.state?.scriptAnalysis) {
      setScriptAnalysis(location.state.scriptAnalysis);
    }
  }, [location.state]);

  // Poll video analysis progress
  useEffect(() => {
    if (!videoAnalysisTaskId) return;

    const pollInterval = setInterval(async () => {
      try {
        const status = await talentService.getAnalysisStatus(videoAnalysisTaskId);
        setAnalysisProgress({ current: status.progress, total: status.total });

        if (status.status === 'completed') {
          clearInterval(pollInterval);
          setSnackbar({
            open: true,
            message: `Video analysis completed! Analyzed ${status.total} candidates.`,
            severity: 'success',
          });
          setVideoAnalysisTaskId(null);
          setAnalysisProgress(null);
        } else if (status.status === 'failed') {
          clearInterval(pollInterval);
          setSnackbar({
            open: true,
            message: 'Video analysis failed. Please try again.',
            severity: 'error',
          });
          setVideoAnalysisTaskId(null);
          setAnalysisProgress(null);
        }
      } catch (error) {
        console.error('Error polling analysis status:', error);
        clearInterval(pollInterval);
        setVideoAnalysisTaskId(null);
        setAnalysisProgress(null);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(pollInterval);
  }, [videoAnalysisTaskId]);

  const handleToggleShortlist = async (candidate: MatchedCandidate) => {
    const candidateId = candidate.talent_id;
    const isCurrentlyShortlisted = shortlistedCandidates.has(candidateId);

    try {
      await talentService.shortlistCandidate(candidateId, !isCurrentlyShortlisted);
      
      setShortlistedCandidates((prev) => {
        const newSet = new Set(prev);
        if (isCurrentlyShortlisted) {
          newSet.delete(candidateId);
        } else {
          newSet.add(candidateId);
        }
        return newSet;
      });

      // Update the candidate's shortlist status in the matches
      setMatches((prevMatches) =>
        prevMatches.map((match) => ({
          ...match,
          candidates: match.candidates.map((c) =>
            c.talent_id === candidateId
              ? { ...c, is_shortlisted: !isCurrentlyShortlisted }
              : c
          ),
        }))
      );

      setSnackbar({
        open: true,
        message: isCurrentlyShortlisted
          ? `${candidate.talent_name} removed from shortlist`
          : `${candidate.talent_name} added to shortlist`,
        severity: 'success',
      });
    } catch (error) {
      console.error('Error updating shortlist:', error);
      setSnackbar({
        open: true,
        message: 'Failed to update shortlist',
        severity: 'error',
      });
    }
  };

  const handleAnalyzeVideos = async (roleMatch: TalentMatch) => {
    const shortlisted = roleMatch.candidates.filter((c) => c.is_shortlisted);
    
    if (shortlisted.length === 0) {
      setSnackbar({
        open: true,
        message: 'Please shortlist at least one candidate before analyzing videos',
        severity: 'info',
      });
      return;
    }

    try {
      const role = scriptAnalysis?.roles.find((r) => r.id === roleMatch.role_id);
      const roleRequirements = role
        ? `${role.physical_requirements.join(', ')} | ${role.skills_required.join(', ')} | ${role.personality_traits.join(', ')}`
        : '';

      const response = await talentService.analyzeShortlistedVideos(
        shortlisted.map((c) => c.talent_id),
        roleMatch.role_id,
        roleMatch.role_name,
        roleRequirements
      );

      setVideoAnalysisTaskId(response.task_id);
      setShowVideoAnalysis(true);
      setSnackbar({
        open: true,
        message: `Started video analysis for ${shortlisted.length} candidates`,
        severity: 'success',
      });
    } catch (error) {
      console.error('Error starting video analysis:', error);
      setSnackbar({
        open: true,
        message: 'Failed to start video analysis',
        severity: 'error',
      });
    }
  };

  const handleVideoAnalysisComplete = (results: VideoAnalysisTask) => {
    setVideoAnalysisResults(results);
    setSnackbar({
      open: true,
      message: 'Video analysis completed successfully!',
      severity: 'success',
    });
  };


  const matchMutation = useMutation({
    mutationFn: ({ scriptId, roleIds }: { scriptId: string; roleIds: string[] }) =>
      talentService.matchTalent(scriptId, roleIds),
    onSuccess: (data) => {
      console.log('Match success:', data);
      setMatches(data);
    },
    onError: (error) => {
      console.error('Match error:', error);
    },
  });

  const handleMatch = () => {
    if (scriptAnalysis) {
      const roleIds = scriptAnalysis.roles
        .filter(r => r.id)
        .map(r => r.id as string);
      
      matchMutation.mutate({
        scriptId: scriptAnalysis.script_id,
        roleIds: roleIds,
      });
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.7) return 'success.main';
    if (score >= 0.5) return 'warning.main';
    return 'error.main';
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Talent Matching
      </Typography>
      <Typography variant="body1" color="text.secondary" gutterBottom sx={{ mb: 4 }}>
        Find the best candidates for each role using AI-powered matching
      </Typography>

      {!scriptAnalysis && (
        <Alert severity="info">
          Please analyze a script first from the Script Analysis page
        </Alert>
      )}

      {scriptAnalysis && (
        <>
          {/* Script Content Display */}
          {scriptAnalysis.script_content && (
            <Card sx={{ mb: 4 }}>
              <CardContent>
                <Box display="flex" alignItems="center" gap={1} mb={2}>
                  <DescriptionIcon color="primary" />
                  <Typography variant="h6">Uploaded Script</Typography>
                </Box>
                <Accordion>
                  <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                    <Typography variant="body2" color="text.secondary">
                      {scriptAnalysis.filename} • Click to view full script content
                    </Typography>
                  </AccordionSummary>
                  <AccordionDetails>
                    <Box
                      sx={{
                        maxHeight: '400px',
                        overflow: 'auto',
                        bgcolor: 'grey.50',
                        p: 2,
                        borderRadius: 1,
                        fontFamily: 'monospace',
                        fontSize: '0.875rem',
                        whiteSpace: 'pre-wrap',
                        wordWrap: 'break-word',
                      }}
                    >
                      {scriptAnalysis.script_content}
                    </Box>
                  </AccordionDetails>
                </Accordion>
              </CardContent>
            </Card>
          )}

          <Card sx={{ mb: 4 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                {scriptAnalysis.project_name}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {scriptAnalysis.roles.length} roles identified
              </Typography>

              {matchMutation.isPending && (
                <Box sx={{ mt: 2 }}>
                  <LinearProgress />
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    Matching talent using vector search and LLM ranking... This may take 30-60 seconds
                  </Typography>
                </Box>
              )}

              {matchMutation.isError && (
                <Alert severity="error" sx={{ mt: 2 }}>
                  Failed to match talent. Please try again.
                  {matchMutation.error instanceof Error && (
                    <Typography variant="caption" display="block">
                      Error: {matchMutation.error.message}
                    </Typography>
                  )}
                </Alert>
              )}

              {matches.length === 0 && !matchMutation.isPending && (
                <Button
                  variant="contained"
                  color="primary"
                  onClick={handleMatch}
                  sx={{ mt: 2 }}
                >
                  Start Matching
                </Button>
              )}

              {/* Debug info */}
              {import.meta.env.DEV && matches.length > 0 && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  Debug: Received {matches.length} matches
                </Alert>
              )}
            </CardContent>
          </Card>

          {/* Matches Results */}
          {matches.length > 0 && (
            <>
              <Alert severity="success" sx={{ mb: 2 }}>
                Successfully matched {matches.length} role(s)!
              </Alert>
              <Stack spacing={3}>
                {matches.map((match, index) => (
                  <Card key={index}>
                    <CardContent>
                      <Typography variant="h6" color="primary" gutterBottom>
                        {match.role_name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" gutterBottom>
                        {match.candidates?.length || 0} candidates matched
                      </Typography>

                      <Divider sx={{ my: 2 }} />

                      {!match.candidates || match.candidates.length === 0 ? (
                        <Alert severity="info">No candidates found for this role</Alert>
                      ) : (
                        <>
                          {/* Shortlist Summary and Action Buttons */}
                          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 1 }}>
                            <Typography variant="body2" color="text.secondary">
                              {match.candidates.filter((c) => c.is_shortlisted).length} shortlisted
                            </Typography>
                            <Box sx={{ display: 'flex', gap: 1 }}>
                              <Button
                                variant="contained"
                                color="secondary"
                                startIcon={<VideoIcon />}
                                disabled={
                                  match.candidates.filter((c) => c.is_shortlisted).length === 0 ||
                                  !!videoAnalysisTaskId
                                }
                                onClick={() => handleAnalyzeVideos(match)}
                                size="small"
                              >
                                Analyze Videos
                                {videoAnalysisTaskId && ' (In Progress...)'}
                              </Button>
                            </Box>
                          </Box>

                          {/* Progress Bar for Video Analysis */}
                          {analysisProgress && (
                            <Box sx={{ mb: 2 }}>
                              <Typography variant="body2" color="text.secondary" gutterBottom>
                                Analyzing videos: {analysisProgress.current} / {analysisProgress.total}
                              </Typography>
                              <LinearProgress
                                variant="determinate"
                                value={(analysisProgress.current / analysisProgress.total) * 100}
                              />
                            </Box>
                          )}

                          <Stack spacing={2}>
                            {match.candidates.slice(0, 10).map((candidate, idx) => {
                              const isShortlisted = candidate.is_shortlisted || shortlistedCandidates.has(candidate.talent_id);
                              
                              return (
                                <Card
                                  key={idx}
                                  variant="outlined"
                                  sx={{
                                    cursor: 'pointer',
                                    '&:hover': { boxShadow: 2 },
                                    border: isShortlisted ? 2 : 1,
                                    borderColor: isShortlisted ? 'secondary.main' : 'divider',
                                  }}
                                  onClick={() => setSelectedCandidate(candidate)}
                                >
                                  <CardContent>
                                    <Box display="flex" alignItems="center" gap={2}>
                                      <Avatar sx={{ width: 56, height: 56 }}>
                                        <PersonIcon />
                                      </Avatar>

                                      <Box flexGrow={1}>
                                        <Box display="flex" alignItems="center" gap={1}>
                                          <Typography variant="subtitle1" fontWeight="bold">
                                            {candidate.talent_name}
                                          </Typography>
                                          {isShortlisted && (
                                            <Tooltip title="Shortlisted">
                                              <CheckCircleIcon color="secondary" fontSize="small" />
                                            </Tooltip>
                                          )}
                                        </Box>
                                        <Typography variant="body2" color="text.secondary">
                                          {candidate.profile?.demographics?.age || 'N/A'} • 
                                          {candidate.profile?.demographics?.gender || 'N/A'} • 
                                          {candidate.profile?.demographics?.ethnicity || 'N/A'}
                                        </Typography>
                                        <Box sx={{ mt: 0.5 }}>
                                          {(candidate.profile?.skills || []).slice(0, 3).map((skill, skillIdx) => (
                                            <Chip key={skillIdx} label={skill} size="small" sx={{ mr: 0.5, mb: 0.5 }} />
                                          ))}
                                        </Box>
                                      </Box>

                                      <Box textAlign="right">
                                        <Box display="flex" alignItems="center" gap={0.5} mb={0.5}>
                                          <StarIcon sx={{ color: getScoreColor(candidate.match_score), fontSize: 20 }} />
                                          <Typography variant="h6" sx={{ color: getScoreColor(candidate.match_score) }}>
                                            {(candidate.match_score * 100).toFixed(0)}%
                                          </Typography>
                                        </Box>
                                        {candidate.is_overlooked && (
                                          <Chip
                                            icon={<TrendingIcon />}
                                            label="Overlooked Talent"
                                            size="small"
                                            color="secondary"
                                          />
                                        )}
                                      </Box>

                                      {/* Shortlist Button */}
                                      <IconButton
                                        onClick={(e) => {
                                          e.stopPropagation();
                                          handleToggleShortlist(candidate);
                                        }}
                                        color={isShortlisted ? 'secondary' : 'default'}
                                        sx={{ ml: 1 }}
                                      >
                                        <CheckCircleIcon />
                                      </IconButton>
                                    </Box>
                                  </CardContent>
                                </Card>
                              );
                            })}
                          </Stack>
                        </>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </Stack>
            </>
          )}
        </>
      )}

      {/* Candidate Detail Dialog */}
      <Dialog
        open={!!selectedCandidate}
        onClose={() => setSelectedCandidate(null)}
        maxWidth="md"
        fullWidth
      >
        {selectedCandidate && (
          <>
            <DialogTitle>
              <Typography variant="h5" fontWeight="bold">
                {selectedCandidate.talent_name}
              </Typography>
            </DialogTitle>
            <DialogContent dividers>
              <Stack spacing={2}>
                <Box>
                  <Typography variant="subtitle2" color="text.secondary">
                    Match Score
                  </Typography>
                  <Typography variant="h4" sx={{ color: getScoreColor(selectedCandidate.match_score) }}>
                    {(selectedCandidate.match_score * 100).toFixed(0)}%
                  </Typography>
                </Box>

                <Divider />

                <Box>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Demographics
                  </Typography>
                  <Typography variant="body1">
                    Age: {selectedCandidate.profile?.demographics?.age || 'N/A'} • 
                    Gender: {selectedCandidate.profile?.demographics?.gender || 'N/A'} • 
                    Ethnicity: {selectedCandidate.profile?.demographics?.ethnicity || 'N/A'}
                  </Typography>
                </Box>

                <Box>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Skills
                  </Typography>
                  <Box>
                    {(selectedCandidate.profile?.skills || []).map((skill, idx) => (
                      <Chip key={idx} label={skill} sx={{ mr: 0.5, mb: 0.5 }} />
                    ))}
                  </Box>
                </Box>

                <Box>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Experience
                  </Typography>
                  <Typography variant="body1">
                    {selectedCandidate.profile?.experience?.years || 0} years of experience
                  </Typography>
                  {selectedCandidate.profile?.experience?.notable_work && (
                    <Typography variant="body2" color="text.secondary">
                      Notable: {selectedCandidate.profile.experience.notable_work}
                    </Typography>
                  )}
                </Box>

                <Box>
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Matching Reasoning
                  </Typography>
                  <Typography variant="body1">
                    {selectedCandidate.reasoning}
                  </Typography>
                </Box>
              </Stack>
            </DialogContent>
            <DialogActions>
              <Button onClick={() => setSelectedCandidate(null)}>Close</Button>
              <Button
                variant="contained"
                color="primary"
                onClick={() => {
                  if (selectedCandidate) {
                    handleToggleShortlist(selectedCandidate);
                  }
                }}
                startIcon={
                  (selectedCandidate?.is_shortlisted || shortlistedCandidates.has(selectedCandidate?.talent_id || '')) ? (
                    <CheckCircleIcon />
                  ) : undefined
                }
              >
                {(selectedCandidate?.is_shortlisted || shortlistedCandidates.has(selectedCandidate?.talent_id || ''))
                  ? 'Remove from Shortlist'
                  : 'Add to Shortlist'}
              </Button>
            </DialogActions>
          </>
        )}
      </Dialog>

      {/* Video Analysis Modal */}
      <VideoAnalysisModal
        open={showVideoAnalysis}
        onClose={() => {
          setShowVideoAnalysis(false);
          setVideoAnalysisTaskId(null);
        }}
        taskId={videoAnalysisTaskId}
        onComplete={handleVideoAnalysisComplete}
      />

      {/* Snackbar for notifications */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert
          onClose={() => setSnackbar({ ...snackbar, open: false })}
          severity={snackbar.severity}
          sx={{ width: '100%' }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
