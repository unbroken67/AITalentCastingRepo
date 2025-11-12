// Script Analysis Page with Upload Component
import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  TextField,
  LinearProgress,
  Alert,
  Chip,
  Stack,
  Divider,
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';
import { useNavigate } from 'react-router-dom';
import { scriptService } from '../services/scriptService';
import type { ScriptAnalysis } from '../types/script.types';

export default function ScriptAnalysisPage() {
  const navigate = useNavigate();
  const [projectName, setProjectName] = useState('');
  const [analysis, setAnalysis] = useState<ScriptAnalysis | null>(null);

  const analyzeMutation = useMutation({
    mutationFn: ({ file, projectName }: { file: File; projectName: string }) =>
      scriptService.analyzeScript(file, projectName),
    onSuccess: (data) => {
      setAnalysis(data);
    },
  });

  const { getRootProps, getInputProps, acceptedFiles } = useDropzone({
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    onDrop: () => setAnalysis(null),
  });

  const handleAnalyze = () => {
    if (acceptedFiles[0] && projectName) {
      analyzeMutation.mutate({ file: acceptedFiles[0], projectName });
    }
  };

  const handleProceedToMatching = () => {
    if (analysis) {
      navigate('/talent', { state: { scriptAnalysis: analysis } });
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Script Analysis
      </Typography>
      <Typography variant="body1" color="text.secondary" gutterBottom sx={{ mb: 4 }}>
        Upload a casting script to extract character requirements using AI
      </Typography>

      {/* Upload Section */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <TextField
            label="Project Name"
            value={projectName}
            onChange={(e) => setProjectName(e.target.value)}
            fullWidth
            sx={{ mb: 3 }}
            placeholder="e.g., Shadow Protocol - Season 1"
          />

          <Box
            {...getRootProps()}
            sx={{
              border: '2px dashed',
              borderColor: 'primary.main',
              borderRadius: 2,
              p: 4,
              textAlign: 'center',
              cursor: 'pointer',
              bgcolor: 'background.default',
              '&:hover': {
                bgcolor: 'action.hover',
              },
            }}
          >
            <input {...getInputProps()} />
            <UploadIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              Drop script here or click to upload
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Supports PDF, DOCX, TXT (Max 10MB)
            </Typography>
          </Box>

          {acceptedFiles[0] && (
            <Box sx={{ mt: 2 }}>
              <Alert severity="info" icon={<CheckIcon />}>
                Selected: <strong>{acceptedFiles[0].name}</strong> ({(acceptedFiles[0].size / 1024).toFixed(2)} KB)
              </Alert>
            </Box>
          )}

          {analyzeMutation.isPending && (
            <Box sx={{ mt: 2 }}>
              <LinearProgress />
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                Analyzing script with AI... This may take 10-30 seconds
              </Typography>
            </Box>
          )}

          {analyzeMutation.isError && (
            <Alert severity="error" sx={{ mt: 2 }}>
              Failed to analyze script. Please try again.
            </Alert>
          )}

          <Button
            variant="contained"
            color="primary"
            onClick={handleAnalyze}
            disabled={!acceptedFiles[0] || !projectName || analyzeMutation.isPending}
            sx={{ mt: 3 }}
            fullWidth
          >
            Analyze Script
          </Button>
        </CardContent>
      </Card>

      {/* Analysis Results */}
      {analysis && (
        <Card>
          <CardContent>
            <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6" fontWeight="bold">
                Analysis Results
              </Typography>
              <Chip label={analysis.genre} color="primary" />
            </Box>

            <Typography variant="body2" color="text.secondary" gutterBottom>
              {analysis.analysis_summary}
            </Typography>

            <Divider sx={{ my: 3 }} />

            <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
              Extracted Roles ({analysis.roles.length})
            </Typography>

            <Stack spacing={2} sx={{ mt: 2 }}>
              {analysis.roles.map((role, index) => (
                <Card key={index} variant="outlined">
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="start" mb={2}>
                      <Typography variant="h6" color="primary">
                        {role.character_name}
                      </Typography>
                      <Chip
                        label={role.importance}
                        size="small"
                        color={role.importance === 'lead' ? 'error' : role.importance === 'supporting' ? 'warning' : 'default'}
                      />
                    </Box>

                    <Typography variant="body2" gutterBottom>
                      <strong>Demographics:</strong> Age {role.demographics?.age_range}, {role.demographics?.gender}, {role.demographics?.ethnicity}
                    </Typography>

                    {role.skills_required.length > 0 && (
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="body2" component="span" fontWeight="bold">
                          Skills:{' '}
                        </Typography>
                        {role.skills_required.map((skill, idx) => (
                          <Chip key={idx} label={skill} size="small" sx={{ ml: 0.5, mb: 0.5 }} />
                        ))}
                      </Box>
                    )}

                    {role.personality_traits.length > 0 && (
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="body2" component="span" fontWeight="bold">
                          Traits:{' '}
                        </Typography>
                        {role.personality_traits.map((trait, idx) => (
                          <Chip key={idx} label={trait} size="small" variant="outlined" sx={{ ml: 0.5, mb: 0.5 }} />
                        ))}
                      </Box>
                    )}
                  </CardContent>
                </Card>
              ))}
            </Stack>

            <Button
              variant="contained"
              color="success"
              onClick={handleProceedToMatching}
              fullWidth
              sx={{ mt: 3 }}
            >
              Proceed to Talent Matching
            </Button>
          </CardContent>
        </Card>
      )}
    </Box>
  );
}
