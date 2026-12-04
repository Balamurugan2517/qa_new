# Universal Website Testing Platform - Complete Documentation

## Quick Start Guide

### Installation
```bash
# Clone the repository
git clone https://github.com/your-org/uwtp.git
cd uwtp

# Install dependencies
npm install

# Install Playwright (for testing)
npx playwright install

# For PostgreSQL/Neon
pip install -r apps/api/requirements.txt
```

### Running the Platform
```bash
# Start development servers
npm run dev

# Open browser
# Frontend: http://localhost:3000
# API: http://localhost:8000/docs
```

### Deployment to Vercel
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd apps/web
vercel

# Set environment variables in Vercel dashboard:
# - DATABASE_URL=postgresql://...
# - SECRET_KEY=your-secret-key
# - NEXT_PUBLIC_API_URL=https://api.vercel.app/api/v1
```

## Available Documentation Files

1. **README.md** - Project overview and quick start
2. **USER-GUIDE.md** - End-user instructions
3. **ADMIN-GUIDE.md** - Administrator manual
4. **TECHNICAL-DOCS.md** - System architecture and API reference
5. **TESTING-GUIDE.md** - How to run tests
6. **PLAYWRIGHT-TEST-SUITE.md** - Comprehensive Playwright test suite
7. **SELECTED-TOOLS-REFERENCE.md** - UI/UX library documentation
8. **IMPLEMENTATION-ROADMAP.md** - Development roadmap

## PDF Generation Instructions

### Option 1: Using Pandoc
```bash
# Install pandoc
# macOS: brew install pandoc
# Windows: choco install pandoc
# Linux: sudo apt-get install pandoc

# Convert to PDF
pandoc COMPLETE-DOCUMENTATION.md -o UWTP-User-Guide.pdf --pdf-engine=weasyprint
```

### Option 2: Using Markdown-PDF (Node.js)
```bash
npx markdown-pdf *.md -o UWTP-Documentation.pdf
```

### Option 3: Online Converters
- Copy content from any .md file
- Use Dillinger.io or Typora
- Export as PDF

---

## Contents Summary

### User Guide Highlights
- Dashboard navigation
- Creating projects
- Running tests
- Interpreting results
- Generating reports

### Admin Guide Highlights
- User management
- System configuration
- Worker management
- Security settings
- Monitoring

### Technical Docs Highlights
- Architecture overview
- Database schema
- API endpoints
- Worker architecture
- Environment setup

### Testing Guide Highlights
- When to retest
- Test categories
- Best practices
- Common issues
- Regression testing

---

## Support

- Email: support@uwtp.dev
- Discord: https://discord.gg/uwtp
- GitHub: https://github.com/uwtp/platform

## License

MIT License - see LICENSE file for details.