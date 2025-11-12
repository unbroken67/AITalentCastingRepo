// Reports Page
import { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Box,
  Card,
  CardContent,
  Typography,
  CircularProgress,
  Alert,
  Paper,
  Stack,
  Button,
  Chip,
  Avatar,
} from '@mui/material';
import {
  Summarize as SummarizeIcon,
  Article as ArticleIcon,
  CheckCircle as CheckCircleIcon,
  Schedule as ScheduleIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { reportService } from '../services/reportService';
import CompleteProjectReport from '../components/CompleteProjectReport';

interface Script {
  id: string;
  filename: string;
  project_id: string;
  created_at: string;
}

export default function ReportsPage() {
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);

  const { data: reports, isLoading, error, refetch } = useQuery({
    queryKey: ['reports'],
    queryFn: () => reportService.getAllReports(),
  });

  // Fetch all scripts to get available projects
  const { data: scriptsData, refetch: refetchScripts } = useQuery({
    queryKey: ['scripts'],
    queryFn: async () => {
      const response = await fetch('http://localhost:8000/api/v1/scripts/');
      if (!response.ok) throw new Error('Failed to fetch scripts');
      return response.json();
    },
  });

  // Auto-select first project for video analysis
  useEffect(() => {
    // First try to use reports if available
    if (reports && reports.length > 0 && !selectedProjectId) {
      setSelectedProjectId(reports[0].project_id);
    }
    // Otherwise use the latest script's project (scripts are ordered by created_at DESC)
    else if (scriptsData?.scripts && scriptsData.scripts.length > 0 && !selectedProjectId) {
      // Get the first script (most recent, since ordered DESC)
      const latestScript = scriptsData.scripts[0];
      setSelectedProjectId(latestScript.project_id);
    }
  }, [reports, scriptsData, selectedProjectId]);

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
        Failed to load reports. Please try again later.
      </Alert>
    );
  }

  // Get last 5 scripts
  const recentScripts = scriptsData?.scripts?.slice(0, 5) || [];

  // Format date helper
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} min${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
    
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined,
    });
  };

  const getProjectName = (filename: string) => {
    // Extract project name from filename (before timestamp)
    const parts = filename.split('_');
    if (parts.length >= 2) {
      // Remove file extension and timestamp
      return parts.slice(0, -2).join(' ').replace(/\.(txt|pdf|docx)$/i, '');
    }
    return filename.replace(/\.(txt|pdf|docx)$/i, '');
  };

  const handleRefresh = () => {
    refetch();
    refetchScripts();
  };

  return (
    <Box>
      {/* Header Section */}
      <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <Box>
          <Typography variant="h4" gutterBottom fontWeight="bold" sx={{ mb: 1 }}>
            📊 Project Reports
          </Typography>
          <Typography variant="body1" color="text.secondary">
            View comprehensive analysis reports for your casting projects
          </Typography>
        </Box>
        <Button
          variant="outlined"
          startIcon={<RefreshIcon />}
          onClick={handleRefresh}
          sx={{ mt: 1 }}
        >
          Refresh
        </Button>
      </Box>

      {recentScripts.length === 0 ? (
        // Empty State
        <Card elevation={0} sx={{ border: '2px dashed', borderColor: 'divider' }}>
          <CardContent sx={{ textAlign: 'center', py: 8 }}>
            <SummarizeIcon sx={{ fontSize: 80, color: 'text.secondary', mb: 2, opacity: 0.5 }} />
            <Typography variant="h5" color="text.secondary" gutterBottom fontWeight="medium">
              No Reports Yet
            </Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 3, maxWidth: 500, mx: 'auto' }}>
              Upload a script and run the talent matching process to generate your first casting report
            </Typography>
            <Button variant="contained" size="large" href="/scripts">
              Upload Your First Script
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Stack spacing={4}>
          {/* Recent Projects Section */}
          <Paper elevation={2} sx={{ borderRadius: 2, overflow: 'hidden' }}>
            {/* Section Header */}
            <Box sx={{ 
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              p: 3,
              color: 'white'
            }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 1 }}>
                <ArticleIcon sx={{ fontSize: 28 }} />
                <Typography variant="h6" fontWeight="bold">
                  Recent Projects
                </Typography>
                <Chip 
                  label={`${recentScripts.length} ${recentScripts.length === 1 ? 'Project' : 'Projects'}`}
                  size="small"
                  sx={{ 
                    bgcolor: 'rgba(255,255,255,0.2)', 
                    color: 'white',
                    fontWeight: 'bold',
                  }}
                />
              </Box>
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                Click on any project to view its complete analysis report
              </Typography>
            </Box>

            {/* Projects Grid */}
            <Box sx={{ p: 3 }}>
              <Box sx={{ 
                display: 'grid', 
                gridTemplateColumns: { 
                  xs: '1fr', 
                  sm: 'repeat(2, 1fr)', 
                  md: 'repeat(3, 1fr)',
                  lg: 'repeat(5, 1fr)' 
                },
                gap: 2,
              }}>
                {recentScripts.map((script: Script, index: number) => {
                  const isSelected = selectedProjectId === script.project_id;
                  const projectName = getProjectName(script.filename);
                  
                  return (
                    <Card
                      key={script.id}
                      onClick={() => setSelectedProjectId(script.project_id)}
                      sx={{
                        cursor: 'pointer',
                        transition: 'all 0.3s ease',
                        border: '2px solid',
                        borderColor: isSelected ? 'primary.main' : 'divider',
                        bgcolor: isSelected ? 'primary.light' : 'background.paper',
                        transform: isSelected ? 'scale(1.02)' : 'scale(1)',
                        boxShadow: isSelected ? 6 : 1,
                        '&:hover': {
                          borderColor: 'primary.main',
                          boxShadow: 4,
                          transform: 'scale(1.02)',
                        },
                      }}
                    >
                      <CardContent sx={{ p: 2.5, position: 'relative' }}>
                        {/* Selected Indicator */}
                        {isSelected && (
                          <Box sx={{ position: 'absolute', top: 8, right: 8 }}>
                            <CheckCircleIcon sx={{ color: 'primary.main', fontSize: 24 }} />
                          </Box>
                        )}

                        {/* Project Number */}
                        <Avatar
                          sx={{
                            width: 48,
                            height: 48,
                            bgcolor: isSelected ? 'primary.main' : 'grey.300',
                            color: isSelected ? 'white' : 'text.secondary',
                            fontWeight: 'bold',
                            fontSize: '1.25rem',
                            mb: 2,
                          }}
                        >
                          {index + 1}
                        </Avatar>

                        {/* Project Name */}
                        <Box sx={{ mb: 1.5 }}>
                          <Typography
                            variant="subtitle1"
                            fontWeight="bold"
                            sx={{
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              display: '-webkit-box',
                              WebkitLineClamp: 2,
                              WebkitBoxOrient: 'vertical',
                              minHeight: '2.8em',
                              mb: 0.5,
                            }}
                          >
                            {projectName}
                          </Typography>
                          
                          {index === 0 && (
                            <Chip
                              label="LATEST"
                              size="small"
                              color="success"
                              sx={{
                                height: 20,
                                fontSize: '0.65rem',
                                fontWeight: 'bold',
                              }}
                            />
                          )}
                        </Box>

                        {/* Timestamp */}
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mb: 1 }}>
                          <ScheduleIcon sx={{ fontSize: 14, color: 'text.secondary' }} />
                          <Typography variant="caption" color="text.secondary">
                            {formatDate(script.created_at)}
                          </Typography>
                        </Box>

                        {/* Filename */}
                        <Typography
                          variant="caption"
                          sx={{
                            color: 'text.secondary',
                            display: 'block',
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                            whiteSpace: 'nowrap',
                            fontStyle: 'italic',
                          }}
                        >
                          {script.filename}
                        </Typography>
                      </CardContent>
                    </Card>
                  );
                })}
              </Box>
            </Box>
          </Paper>

          {/* Selected Report Section */}
          {selectedProjectId ? (
            <Box>
              <CompleteProjectReport projectId={selectedProjectId} />
            </Box>
          ) : (
            <Card elevation={0} sx={{ border: '2px dashed', borderColor: 'divider' }}>
              <CardContent sx={{ textAlign: 'center', py: 6 }}>
                <SummarizeIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2, opacity: 0.3 }} />
                <Typography variant="h6" color="text.secondary" gutterBottom fontWeight="medium">
                  Select a Project Above
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Click on any project card to view its detailed casting report
                </Typography>
              </CardContent>
            </Card>
          )}
        </Stack>
      )}
    </Box>
  );
}
