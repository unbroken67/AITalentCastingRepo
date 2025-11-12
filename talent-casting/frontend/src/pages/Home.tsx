// Home / Dashboard Page
import { useQuery } from '@tanstack/react-query';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  CircularProgress,
  Alert,
  Stack,
} from '@mui/material';
import {
  Description as ScriptIcon,
  People as TalentIcon,
  Assessment as ReportIcon,
  TrendingUp as TrendingIcon,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { reportService } from '../services/reportService';

export default function Home() {
  const navigate = useNavigate();

  const { data: stats, isLoading, error } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => reportService.getDashboardStats(),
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
        Failed to load dashboard stats. Please try again later.
      </Alert>
    );
  }

  const statCards = [
    {
      title: 'Total Projects',
      value: stats?.total_projects || 0,
      icon: <ScriptIcon sx={{ fontSize: 40 }} />,
      color: '#1976d2',
      action: () => navigate('/script-analysis'),
    },
    {
      title: 'Talent Profiles',
      value: stats?.total_candidates || 0,
      icon: <TalentIcon sx={{ fontSize: 40 }} />,
      color: '#4caf50',
      action: () => navigate('/talent'),
    },
    {
      title: 'Total Matches',
      value: stats?.total_matches || 0,
      icon: <TrendingIcon sx={{ fontSize: 40 }} />,
      color: '#ff9800',
      action: () => navigate('/talent'),
    },
    {
      title: 'Reports Generated',
      value: stats?.total_scripts || 0,
      icon: <ReportIcon sx={{ fontSize: 40 }} />,
      color: '#dc004e',
      action: () => navigate('/reports'),
    },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Dashboard
      </Typography>
      <Typography variant="body1" color="text.secondary" gutterBottom sx={{ mb: 4 }}>
        Welcome to TalentScout AI - Your AI-powered casting assistant
      </Typography>

      {/* Stats Cards */}
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 4 }}>
        {statCards.map((card, index) => (
          <Card
            key={index}
            sx={{
              flex: 1,
              cursor: 'pointer',
              transition: 'transform 0.2s, box-shadow 0.2s',
              '&:hover': {
                transform: 'translateY(-4px)',
                boxShadow: 4,
              },
            }}
            onClick={card.action}
          >
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography color="text.secondary" variant="body2" gutterBottom>
                    {card.title}
                  </Typography>
                  <Typography variant="h4" fontWeight="bold">
                    {card.value}
                  </Typography>
                </Box>
                <Box sx={{ color: card.color }}>{card.icon}</Box>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Stack>

      {/* Quick Actions */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight="bold">
            Quick Actions
          </Typography>
          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mt: 2 }}>
            <Button
              variant="contained"
              color="primary"
              startIcon={<ScriptIcon />}
              onClick={() => navigate('/script-analysis')}
            >
              Analyze New Script
            </Button>
            <Button
              variant="outlined"
              color="primary"
              startIcon={<TalentIcon />}
              onClick={() => navigate('/talent')}
            >
              Browse Talent
            </Button>
            <Button
              variant="outlined"
              color="primary"
              startIcon={<ReportIcon />}
              onClick={() => navigate('/reports')}
            >
              View Reports
            </Button>
          </Stack>
        </CardContent>
      </Card>

      {/* Features Overview */}
      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom fontWeight="bold">
            Platform Features
          </Typography>
          <Stack spacing={2} sx={{ mt: 2 }}>
            <Box>
              <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                🎬 Script Analysis
              </Typography>
              <Typography variant="body2" color="text.secondary">
                AI-powered extraction of character requirements, demographics, and skills from casting scripts
              </Typography>
            </Box>
            <Box>
              <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                🎭 Talent Matching
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Semantic search with LLM ranking to find the best candidates and discover overlooked talent
              </Typography>
            </Box>
            <Box>
              <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                📊 Diversity Analytics
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Comprehensive diversity metrics and bias reduction to promote inclusive casting
              </Typography>
            </Box>
          </Stack>
        </CardContent>
      </Card>
    </Box>
  );
}
