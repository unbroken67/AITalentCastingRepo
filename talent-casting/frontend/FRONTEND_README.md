# TalentScout AI - Frontend

React + TypeScript frontend for the AI-powered Talent Casting Agent.

## Tech Stack

- **React 19** - UI library
- **Vite** - Build tool and dev server
- **TypeScript** - Type safety
- **Material-UI (MUI)** - Component library
- **React Router** - Client-side routing
- **TanStack Query** - Server state management
- **Axios** - HTTP client
- **React Dropzone** - File upload
- **Recharts** - Data visualization
- **date-fns** - Date formatting

## Getting Started

### Install Dependencies

```bash
npm install
```

### Start Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Build for Production

```bash
npm run build
```

## Project Structure

```
src/
├── components/          # Reusable components
│   └── layout/         # Layout components (Navbar, Sidebar)
├── pages/              # Page components
│   ├── Home.tsx        # Dashboard page
│   ├── ScriptAnalysis.tsx
│   ├── TalentMatching.tsx
│   └── Reports.tsx
├── services/           # API service layer
│   ├── api.ts          # Axios configuration
│   ├── scriptService.ts
│   ├── talentService.ts
│   └── reportService.ts
├── types/              # TypeScript type definitions
│   ├── script.types.ts
│   ├── talent.types.ts
│   └── report.types.ts
├── theme.ts            # MUI theme configuration
├── App.tsx             # Main app with routing
└── main.tsx            # Entry point
```

## Features

### 1. Script Analysis
- Drag-and-drop script upload (PDF, DOCX, TXT)
- AI-powered role extraction
- Character requirements visualization
- Navigate to talent matching

### 2. Talent Matching
- Vector search + LLM ranking
- View matched candidates for each role
- Match score visualization
- Candidate profile details
- "Overlooked Talent" highlighting

### 3. Reports
- View generated casting reports
- Diversity metrics
- Export options
- Historical reports

### 4. Dashboard
- Quick stats overview
- Quick actions
- Recent activity

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000/api/v1`.

Configure the API URL in `.env`:

```
VITE_API_URL=http://localhost:8000/api/v1
```

## Development

### Hot Module Replacement (HMR)

Vite provides instant HMR. Changes to components will update in the browser without full page reload.

### Type Checking

```bash
npm run type-check
```

### Linting

```bash
npm run lint
```

## Deployment

Build the production bundle:

```bash
npm run build
```

The build output will be in the `dist/` directory.

## Environment Variables

- `VITE_API_URL` - Backend API base URL (default: `http://localhost:8000/api/v1`)

## Troubleshooting

### Port Already in Use

If port 5173 is in use, Vite will automatically try the next available port.

### API Connection Issues

1. Ensure the backend is running on port 8000
2. Check CORS configuration in the backend
3. Verify the `VITE_API_URL` in `.env`

### Build Errors

Clear node_modules and reinstall:

```bash
rm -rf node_modules package-lock.json
npm install
```

## Browser Support

- Chrome/Edge (last 2 versions)
- Firefox (last 2 versions)
- Safari (last 2 versions)
