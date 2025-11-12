# Quick Guide: Setup Test Videos

## The Issue
Network is too slow to download videos automatically. You'll need to manually download them.

## Solution: Manual Download (5-10 minutes)

### Step 1: Download Sample Videos

Visit one of these sites and download **5-10 short videos** (30-60 seconds each):

**Recommended sites (free, no account needed):**
1. **Pexels** (easiest): https://www.pexels.com/videos/
   - Search for: "acting" or "portrait" or "person talking"
   - Click any video → Click "Free Download" → Select "HD" or "SD"
   - Download 5-10 different videos

2. **Pixabay**: https://pixabay.com/videos/
   - Search for: "acting" or "person"
   - Free download, no account

3. **YouTube** (if you have youtube-dl):
   - Search "acting audition sample"
   - Download short clips using: `yt-dlp "URL" -f mp4`

### Step 2: Save Videos

Save downloaded videos to this folder:
```
/workspaces/agentx-hackathon-gcp-template-opus5/talent-casting/data/auditions/samples/
```

**Rename them as:**
- `sample_1.mp4`
- `sample_2.mp4`
- `sample_3.mp4`
- etc.

### Step 3: Run Setup Script

```bash
cd /workspaces/agentx-hackathon-gcp-template-opus5/talent-casting
python utils/setup_test_videos.py
```

This will:
- Copy videos for 20 candidates
- Create VideoAudition database records
- Prepare everything for testing

### Step 4: Test the Flow

1. **Frontend**: Open http://localhost:5173
2. **Talent Matching**: Shortlist some candidates (click ✓)
3. **Analyze Videos**: Click "Analyze Videos" button
4. **Watch Progress**: See the progress bar update
5. **View Results**: Go to Reports → Video Analysis tab

---

## Alternative: Use Browser to Upload

If downloading is still too slow, you can:

1. Use your **local computer** to download videos
2. Use VS Code's **file upload** feature:
   - Right-click on `data/auditions/samples/` folder in VS Code
   - Select "Upload"
   - Upload the videos from your computer

---

## What Videos to Look For

**Good options:**
- Acting monologues
- Portrait videos of people talking
- Interview clips
- Any video with a person's face clearly visible

**Video specs:**
- Length: 30-60 seconds (shorter is fine)
- Format: .mp4
- Size: Under 50MB each (smaller is better)
- Quality: 720p or 1080p

---

## Quick Test (if you have 1 video)

If you just want to test with 1 video:

1. Download **just 1 video**
2. Save as `sample_1.mp4` in the samples folder
3. Run the setup script
4. It will reuse that same video for all 20 candidates
5. Test the complete flow!

(Having 1 video is enough for testing - the script will copy it multiple times)

---

## Files Structure

After setup, your structure will be:

```
data/auditions/
├── samples/           # Your downloaded videos
│   ├── sample_1.mp4
│   ├── sample_2.mp4
│   └── ...
├── talent_001_audition.mp4    # Copied for each candidate
├── talent_002_audition.mp4
└── ...
```

---

## Need Help?

If you're still having issues:

1. **Just download 1 video** to test
2. Or use a **very small file** (even a 1MB video works)
3. The analysis will work with any video content

The goal is to test the **workflow**, not the video quality!
