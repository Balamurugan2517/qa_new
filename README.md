# Universal Website Testing Platform (UWTP)

A web-based platform for automated website testing and quality assurance.

## Project Structure

```
uwtp/
├── apps/
│   ├── web/           # Next.js Frontend
│   └── api/           # FastAPI Backend
├── workers/           # Test execution workers
├── packages/          # Shared packages
├── infrastructure/    # Docker, deployment
└── docs/             # Documentation
```

## Development

### Frontend (Next.js)
```bash
cd apps/web
npm install
npm run dev
```

### Backend (FastAPI)
```bash
cd apps/api
pip install -r requirements.txt
uvicorn main:app --reload
```

### Docker Compose
```bash
docker-compose up
```

## Deployment to Vercel

### Frontend
The Next.js app is optimized for Vercel deployment. Set environment variables in your Vercel project dashboard.

### Backend
Deploy as a serverless function or use Vercel's API routes. For production workloads, consider using a separate backend deployment.

## Features

- Dashboard overview
- Website registration
- Test profiles
- Automated testing
- Evidence collection
- Report generation

## MVP Testing Types

- Functional testing
- UI/responsive testing
- Performance metrics
- Security checks
- SEO analysis
- Accessibility scanning
