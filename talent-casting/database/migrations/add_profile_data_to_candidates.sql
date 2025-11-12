-- Migration: Add profile_data column to candidates table
-- Date: 2025-11-03
-- Description: Adds JSONB column to store complete talent profile information

-- Add profile_data column
ALTER TABLE candidates 
ADD COLUMN IF NOT EXISTS profile_data JSONB;

-- Add comment to document the column
COMMENT ON COLUMN candidates.profile_data IS 'Complete talent profile data including demographics, physical attributes, experience, and skills';
