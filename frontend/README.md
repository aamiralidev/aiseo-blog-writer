# SEO Writer Frontend

Frontend for the SEO Writer API with job management, iterations, and blog preview.

## ✨ Features

### 1. Job Listing Page (`/`)
- Lists all blog generation jobs
- Real-time status updates (auto-refresh every 5s)
- Status badges with color coding
- Progress bars for running jobs
- Restart button for failed/crashed jobs
- Click any job to view details

### 2. Job Detail Page (`/jobs/:taskId`)
- **Create Mode** (`/jobs/new`): Create new blog jobs
- **View/Edit Mode**: View existing jobs and create revisions
- **Iteration Sidebar**: Shows all iterations with status
- **Settings Form**: Complete form for all blog settings
- **Smart Buttons**: Context-aware actions (Create/Recreate/Cancel/View)
- **Real-time Updates**: Live progress tracking
- **Locked Fields**: Topic/brief cannot be changed for existing jobs

### 3. Blog Preview Page (`/preview/:jobId`)
- Full-screen HTML preview
- Renders generated blog content
- Back button to return to job details

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Backend API running at `http://localhost:8000`

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Frontend runs at: **http://localhost:3000**

### Build for Production

```bash
npm run build
```

Output in `dist/` folder.

### Preview Production Build

```bash
npm run preview
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── IterationSidebar.tsx
│   │   └── JobSettingsForm.tsx
│   ├── pages/               # Page components
│   │   ├── JobListPage.tsx
│   │   ├── JobDetailPage.tsx
│   │   └── BlogPreviewPage.tsx
│   ├── services/            # API client
│   │   └── api.ts
│   ├── types/               # TypeScript types
│   │   └── api.ts
│   ├── utils/               # Utility functions
│   │   └── status.ts
│   ├── App.tsx              # Main app with routing
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── index.html               # HTML template
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## 🎨 Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **React Router** - Client-side routing
- **TailwindCSS** - Utility-first CSS
- **Axios** - HTTP client
- **Lucide React** - Icon library

## 🔌 API Integration

The frontend connects to the backend via proxy configuration:

- **Development**: `/api/*` → `http://localhost:8000/*`
- **Production**: Configure your reverse proxy

All API calls are made through the `apiClient` service in `src/services/api.ts`.

## 🎯 User Workflows

### Create New Job
1. Click "Create New Job"
2. Fill in topic (required)
3. Optionally set generation settings, brand voice, SEO config
4. Click "Create Job"
5. Redirected to listing page
6. Job appears with status updates

### View Job Progress
1. Click any job from listing
2. See real-time progress
3. View current step and percentage
4. Wait for completion

### Create Revision
1. Open completed job
2. Modify settings (tone, voice, style, etc.)
3. "Create Revision" button appears
4. Click to create new iteration
5. New iteration reuses SERP data
6. Faster generation

### View Generated Blog
1. Open Listing Page or Job Details Page
2. Click "View Blog" button
3. Opens in new tab
4. Full-screen HTML preview

### Restart Failed Job
1. Job shows "crashed" or "failed"
2. Click "Restart" on listing page
3. Job retries from failed step

## 🔧 Configuration

### Environment Variables

Create `.env` file (optional):

```bash
VITE_API_URL=http://localhost:8000
```

### Proxy Configuration

Edit `vite.config.ts` to change backend URL:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://your-backend-url:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  },
}
```

## 📝 TypeScript Types

All types match the backend API schema exactly. See `src/types/api.ts`:

- `JobStatus`: Job status enumeration
- `JobStep`: Execution step enumeration
- `GenerationSettings`: Content generation settings
- `BrandVoice`: Brand voice configuration
- `SEOConfig`: SEO configuration
- `JobCreateRequest`: Create job request
- `JobRevisionRequest`: Create revision request
- `JobStatusResponse`: Job status response
- `JobResultResponse`: Job result response

## 🎨 Styling

- **TailwindCSS** for utility-first styling
- **Primary Color**: Blue (#3b82f6)
- **Responsive**: Works on desktop and tablet
- **Modern UI**: Clean, professional design
- **Custom Scrollbar**: Styled scrollbars
- **Prose Styling**: Beautiful blog preview

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Use different port
npm run dev -- --port 3001
```

### API Connection Error
- Ensure backend is running at `http://localhost:8000`
- Check proxy configuration in `vite.config.ts`
- Check browser console for CORS errors

### Build Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### TypeScript Errors
```bash
# Check TypeScript
npm run lint
```

## 📚 Component Documentation

### JobListPage
- Fetches and displays all jobs
- Auto-refreshes every 5 seconds
- Handles job restart
- Navigates to detail page on click

### JobDetailPage
- Dual mode: create new or edit existing
- Fetches job details and iterations
- Handles form state and validation
- Creates jobs and revisions
- Real-time status updates

### IterationSidebar
- Displays all iterations
- Color-coded status badges
- Progress indicators
- Click to switch iterations

### JobSettingsForm
- Complete form for all settings
- Conditional field locking
- Real-time validation
- Change detection

### BlogPreviewPage
- Fetches and displays HTML content
- Full-screen preview
- Safe HTML rendering

## 🚀 Deployment

### Build

```bash
npm run build
```

### Deploy to Netlify

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
netlify deploy --prod --dir=dist
```

### Deploy to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod
```

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📄 License

[Your License Here]

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

**Frontend Ready!** 🎉

Run `npm install` and `npm run dev` to get started!
