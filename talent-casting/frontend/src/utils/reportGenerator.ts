import jsPDF from 'jspdf';
import type { ScriptAnalysis } from '../types/script.types';
import type { TalentMatch, VideoAnalysisTask } from '../types/talent.types';

interface ReportData {
  scriptAnalysis: ScriptAnalysis;
  matches: TalentMatch[];
  videoAnalysis?: VideoAnalysisTask;
}

export const generateComprehensiveReport = (data: ReportData): void => {
  const doc = new jsPDF();
  let yPos = 20;
  const pageHeight = doc.internal.pageSize.height;
  const margin = 20;
  const lineHeight = 7;

  const checkPageBreak = () => {
    if (yPos > pageHeight - 30) {
      doc.addPage();
      yPos = 20;
    }
  };

  // Title
  doc.setFontSize(20);
  doc.setFont('helvetica', 'bold');
  doc.text('Comprehensive Casting Report', margin, yPos);
  yPos += lineHeight * 2;

  // Script Information
  doc.setFontSize(16);
  doc.text('Script Analysis', margin, yPos);
  yPos += lineHeight;
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  doc.text(`Project: ${data.scriptAnalysis.project_name}`, margin, yPos);
  yPos += lineHeight;
  doc.text(`Genre: ${data.scriptAnalysis.genre}`, margin, yPos);
  yPos += lineHeight;
  doc.text(`Script: ${data.scriptAnalysis.filename}`, margin, yPos);
  yPos += lineHeight;
  doc.text(`Total Roles: ${data.scriptAnalysis.roles.length}`, margin, yPos);
  yPos += lineHeight * 2;

  checkPageBreak();

  // Analysis Summary
  doc.setFontSize(12);
  doc.setFont('helvetica', 'bold');
  doc.text('Analysis Summary:', margin, yPos);
  yPos += lineHeight;
  doc.setFontSize(10);
  doc.setFont('helvetica', 'normal');
  const summaryLines = doc.splitTextToSize(data.scriptAnalysis.analysis_summary, 170);
  summaryLines.forEach((line: string) => {
    checkPageBreak();
    doc.text(line, margin, yPos);
    yPos += lineHeight;
  });
  yPos += lineHeight;

  // Roles and Matches
  data.scriptAnalysis.roles.forEach((role, roleIndex) => {
    checkPageBreak();
    
    // Role Header
    doc.setFontSize(14);
    doc.setFont('helvetica', 'bold');
    doc.setTextColor(33, 150, 243); // Blue color
    doc.text(`Role ${roleIndex + 1}: ${role.character_name}`, margin, yPos);
    yPos += lineHeight;

    doc.setFontSize(10);
    doc.setTextColor(0, 0, 0);
    doc.setFont('helvetica', 'normal');
    
    // Role Type
    doc.text(`Type: ${role.importance}`, margin + 5, yPos);
    yPos += lineHeight * 0.5;

    // Character Arc if available
    if (role.character_arc) {
      const arcLines = doc.splitTextToSize(role.character_arc, 170);
      arcLines.forEach((line: string) => {
        checkPageBreak();
        doc.text(line, margin + 5, yPos);
        yPos += lineHeight;
      });
      yPos += lineHeight * 0.5;
    }

    // Role Requirements
    checkPageBreak();
    doc.setFont('helvetica', 'bold');
    doc.text('Age Range:', margin + 5, yPos);
    doc.setFont('helvetica', 'normal');
    doc.text(role.demographics.age_range || 'Not specified', margin + 35, yPos);
    yPos += lineHeight;

    checkPageBreak();
    doc.setFont('helvetica', 'bold');
    doc.text('Gender:', margin + 5, yPos);
    doc.setFont('helvetica', 'normal');
    doc.text(role.demographics.gender || 'Not specified', margin + 35, yPos);
    yPos += lineHeight;

    if (role.skills_required.length > 0) {
      checkPageBreak();
      doc.setFont('helvetica', 'bold');
      doc.text('Required Skills:', margin + 5, yPos);
      yPos += lineHeight;
      doc.setFont('helvetica', 'normal');
      role.skills_required.forEach((skill) => {
        checkPageBreak();
        doc.text(`• ${skill}`, margin + 10, yPos);
        yPos += lineHeight;
      });
    }

    if (role.personality_traits.length > 0) {
      checkPageBreak();
      doc.setFont('helvetica', 'bold');
      doc.text('Personality Traits:', margin + 5, yPos);
      yPos += lineHeight;
      doc.setFont('helvetica', 'normal');
      role.personality_traits.forEach((trait) => {
        checkPageBreak();
        doc.text(`• ${trait}`, margin + 10, yPos);
        yPos += lineHeight;
      });
    }

    yPos += lineHeight;

    // Matched Candidates
    const roleMatch = data.matches.find((m) => m.role_id === role.character_name);
    
    if (roleMatch && roleMatch.candidates.length > 0) {
      checkPageBreak();
      doc.setFontSize(12);
      doc.setFont('helvetica', 'bold');
      doc.setTextColor(76, 175, 80); // Green color
      doc.text('Matched Candidates:', margin + 5, yPos);
      yPos += lineHeight;
      doc.setTextColor(0, 0, 0);

      // Show top 5 candidates
      const topCandidates = roleMatch.candidates
        .filter((c) => c.is_shortlisted)
        .slice(0, 5);
      
      if (topCandidates.length === 0) {
        topCandidates.push(...roleMatch.candidates.slice(0, 5));
      }

      topCandidates.forEach((candidate, idx) => {
        checkPageBreak();
        doc.setFontSize(11);
        doc.setFont('helvetica', 'bold');
        doc.text(`${idx + 1}. ${candidate.talent_name}`, margin + 10, yPos);
        doc.setFont('helvetica', 'normal');
        yPos += lineHeight;

        doc.setFontSize(9);
        doc.text(`Match Score: ${(candidate.match_score * 100).toFixed(1)}%`, margin + 15, yPos);
        
        if (candidate.is_shortlisted) {
          doc.setTextColor(76, 175, 80);
          doc.text('★ SHORTLISTED', margin + 80, yPos);
          doc.setTextColor(0, 0, 0);
        }
        yPos += lineHeight;

        // Profile Information
        if (candidate.profile) {
          checkPageBreak();
          const profile = candidate.profile;
          
          // Demographics
          if (profile.demographics) {
            const demo = profile.demographics;
            const demoInfo = [
              demo.age ? `Age: ${demo.age}` : null,
              demo.gender ? `Gender: ${demo.gender}` : null,
              demo.ethnicity ? `Ethnicity: ${demo.ethnicity}` : null,
              demo.location ? `Location: ${demo.location}` : null,
            ].filter(Boolean).join(', ');
            
            if (demoInfo) {
              doc.setFont('helvetica', 'italic');
              doc.text(demoInfo, margin + 15, yPos);
              doc.setFont('helvetica', 'normal');
              yPos += lineHeight;
            }
          }

          // Experience
          if (profile.experience?.years !== undefined) {
            checkPageBreak();
            doc.text(`Experience: ${profile.experience.years} years`, margin + 15, yPos);
            yPos += lineHeight;
          }

          // Skills
          if (profile.skills && profile.skills.length > 0) {
            const skillsText = `Skills: ${profile.skills.slice(0, 5).join(', ')}${profile.skills.length > 5 ? '...' : ''}`;
            checkPageBreak();
            const skillLines = doc.splitTextToSize(skillsText, 160);
            skillLines.forEach((line: string) => {
              checkPageBreak();
              doc.text(line, margin + 15, yPos);
              yPos += lineHeight - 1;
            });
            yPos += lineHeight * 0.3;
          }
        } else {
          checkPageBreak();
          doc.setFont('helvetica', 'italic');
          doc.setTextColor(128, 128, 128);
          doc.text(`Talent ID: ${candidate.talent_id || 'N/A'}`, margin + 15, yPos);
          doc.setTextColor(0, 0, 0);
          doc.setFont('helvetica', 'normal');
          yPos += lineHeight;
        }

        // Reasoning
        checkPageBreak();
        doc.setFont('helvetica', 'bold');
        doc.text('Why This Match:', margin + 15, yPos);
        yPos += lineHeight;
        doc.setFont('helvetica', 'normal');
        const reasoningLines = doc.splitTextToSize(candidate.reasoning, 160);
        reasoningLines.forEach((line: string) => {
          checkPageBreak();
          doc.text(line, margin + 15, yPos);
          yPos += lineHeight - 1;
        });
        yPos += lineHeight * 0.5;

        // Video Analysis if available
        if (data.videoAnalysis) {
          const videoResult = data.videoAnalysis.results.find(
            (r) => r.candidate_id === candidate.talent_id
          );

          if (videoResult && videoResult.status === 'completed') {
            checkPageBreak();
            doc.setFont('helvetica', 'bold');
            doc.setTextColor(255, 152, 0); // Orange color
            doc.text('📹 Video Analysis Results:', margin + 15, yPos);
            yPos += lineHeight;
            doc.setTextColor(0, 0, 0);
            doc.setFont('helvetica', 'normal');

            doc.text(`Overall Score: ${videoResult.overall_score?.toFixed(1) || 'N/A'} / 10`, margin + 20, yPos);
            yPos += lineHeight;

            if (videoResult.recommendation) {
              const recText = videoResult.recommendation.replace('_', ' ').toUpperCase();
              doc.setFont('helvetica', 'bold');
              doc.text(`Recommendation: ${recText}`, margin + 20, yPos);
              doc.setFont('helvetica', 'normal');
              yPos += lineHeight;
            }

            // Performance Analysis Breakdown
            if (videoResult.analysis_results?.performance_analysis) {
              const perf = videoResult.analysis_results.performance_analysis;
              
              checkPageBreak();
              yPos += lineHeight * 0.5;
              doc.setFont('helvetica', 'bold');
              doc.text('Performance Breakdown:', margin + 20, yPos);
              yPos += lineHeight;
              doc.setFont('helvetica', 'normal');

              // Acting Skills
              if (perf.acting_skills) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.text(`• Acting Skills: ${perf.acting_skills.score?.toFixed(1) || 'N/A'}/10`, margin + 25, yPos);
                yPos += lineHeight;
                doc.setFont('helvetica', 'normal');
                if (perf.acting_skills.reasoning) {
                  const reasonLines = doc.splitTextToSize(perf.acting_skills.reasoning, 145);
                  reasonLines.forEach((line: string) => {
                    checkPageBreak();
                    doc.text(line, margin + 28, yPos);
                    yPos += lineHeight - 1;
                  });
                }
                yPos += lineHeight * 0.3;
              }

              // Emotional Range
              if (perf.emotional_range) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.text(`• Emotional Range: ${perf.emotional_range.score?.toFixed(1) || 'N/A'}/10`, margin + 25, yPos);
                yPos += lineHeight;
                doc.setFont('helvetica', 'normal');
                if (perf.emotional_range.reasoning) {
                  const reasonLines = doc.splitTextToSize(perf.emotional_range.reasoning, 145);
                  reasonLines.forEach((line: string) => {
                    checkPageBreak();
                    doc.text(line, margin + 28, yPos);
                    yPos += lineHeight - 1;
                  });
                }
                yPos += lineHeight * 0.3;
              }

              // Technical Skills
              if (perf.technical_skills) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.text(`• Technical Skills: ${perf.technical_skills.score?.toFixed(1) || 'N/A'}/10`, margin + 25, yPos);
                yPos += lineHeight;
                doc.setFont('helvetica', 'normal');
                if (perf.technical_skills.reasoning) {
                  const reasonLines = doc.splitTextToSize(perf.technical_skills.reasoning, 145);
                  reasonLines.forEach((line: string) => {
                    checkPageBreak();
                    doc.text(line, margin + 28, yPos);
                    yPos += lineHeight - 1;
                  });
                }
                yPos += lineHeight * 0.3;
              }

              // Character Fit
              if (perf.character_fit) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.text(`• Character Fit: ${perf.character_fit.score?.toFixed(1) || 'N/A'}/10`, margin + 25, yPos);
                yPos += lineHeight;
                doc.setFont('helvetica', 'normal');
                if (perf.character_fit.reasoning) {
                  const reasonLines = doc.splitTextToSize(perf.character_fit.reasoning, 145);
                  reasonLines.forEach((line: string) => {
                    checkPageBreak();
                    doc.text(line, margin + 28, yPos);
                    yPos += lineHeight - 1;
                  });
                }
                yPos += lineHeight * 0.3;
              }

              // Presence & Charisma
              if (perf.presence_charisma) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.text(`• Presence & Charisma: ${perf.presence_charisma.score?.toFixed(1) || 'N/A'}/10`, margin + 25, yPos);
                yPos += lineHeight;
                doc.setFont('helvetica', 'normal');
                if (perf.presence_charisma.reasoning) {
                  const reasonLines = doc.splitTextToSize(perf.presence_charisma.reasoning, 145);
                  reasonLines.forEach((line: string) => {
                    checkPageBreak();
                    doc.text(line, margin + 28, yPos);
                    yPos += lineHeight - 1;
                  });
                }
                yPos += lineHeight * 0.3;
              }

              // Standout Qualities
              if (perf.standout_qualities && perf.standout_qualities.length > 0) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.setTextColor(76, 175, 80); // Green
                doc.text('✓ Standout Qualities:', margin + 20, yPos);
                yPos += lineHeight;
                doc.setTextColor(0, 0, 0);
                doc.setFont('helvetica', 'normal');
                perf.standout_qualities.forEach((quality: string) => {
                  checkPageBreak();
                  doc.text(`  • ${quality}`, margin + 25, yPos);
                  yPos += lineHeight;
                });
                yPos += lineHeight * 0.3;
              }

              // Development Areas
              if (perf.development_areas && perf.development_areas.length > 0) {
                checkPageBreak();
                doc.setFont('helvetica', 'bold');
                doc.setTextColor(255, 152, 0); // Orange
                doc.text('⚠ Development Areas:', margin + 20, yPos);
                yPos += lineHeight;
                doc.setTextColor(0, 0, 0);
                doc.setFont('helvetica', 'normal');
                perf.development_areas.forEach((area: string) => {
                  checkPageBreak();
                  doc.text(`  • ${area}`, margin + 25, yPos);
                  yPos += lineHeight;
                });
                yPos += lineHeight * 0.3;
              }
            }

            // Director's Notes
            if (videoResult.analysis_results?.director_notes) {
              checkPageBreak();
              doc.setFont('helvetica', 'bold');
              doc.text('Director\'s Notes:', margin + 20, yPos);
              yPos += lineHeight;
              doc.setFont('helvetica', 'italic');
              const notesLines = doc.splitTextToSize(
                `"${videoResult.analysis_results.director_notes}"`,
                155
              );
              notesLines.forEach((line: string) => {
                checkPageBreak();
                doc.text(line, margin + 20, yPos);
                yPos += lineHeight - 1;
              });
              doc.setFont('helvetica', 'normal');
              yPos += lineHeight;
            }
          }
        }

        yPos += lineHeight;
      });
    }

    yPos += lineHeight;
  });

  // Footer on last page
  doc.setFontSize(8);
  doc.setTextColor(128, 128, 128);
  checkPageBreak();
  doc.text(`Report generated on ${new Date().toLocaleString()}`, margin, yPos);

  // Save the PDF
  const filename = `Casting_Report_${data.scriptAnalysis.project_name.replace(/[^a-z0-9]/gi, '_')}_${Date.now()}.pdf`;
  doc.save(filename);
};

export const downloadJSON = (data: ReportData): void => {
  const json = JSON.stringify(data, null, 2);
  const blob = new Blob([json], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `Casting_Data_${data.scriptAnalysis.project_name.replace(/[^a-z0-9]/gi, '_')}_${Date.now()}.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};
