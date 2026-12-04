# PDF Creation Instructions for UWTP Documentation

## Method 1: Using markdown-pdf npm package

```bash
cd /e/Project/Claude_Code_from_FLLM_API/QA_Tool/New_QA/uwtp/docs
npx markdown-pdf *.md -o UWTP-Complete-Guide.pdf
```

## Method 2: Using pandoc (install if needed)

### Windows:
```cmd
choco install pandoc
pandoc README.md USER-GUIDE.md ADMIN-GUIDE.md TECHNICAL-DOCS.md TESTING-GUIDE.md -o UWTP-Guide.pdf
```

### macOS:
```bash
brew install pandoc
pandoc *.md -o UWTP-Guide.pdf --pdf-engine=weasyprint
```

### Linux:
```bash
sudo apt-get install pandoc texlive-xetex
pandoc *.md -o UWTP-Guide.pdf
```

## Method 3: Using Node.js script

Create a script to concatenate and convert:

```javascript
const fs = require('fs');
const { exec } = require('child_process');

// Read all markdown files
const files = ['README.md', 'USER-GUIDE.md', 'ADMIN-GUIDE.md', 
               'TECHNICAL-DOCS.md', 'TESTING-GUIDE.md', 
               'SELECTED-TOOLS-REFERENCE.md', 'PLAYWRIGHT-TEST-SUITE.md'];

let combined = '# Universal Website Testing Platform - Complete Documentation\n\n';

files.forEach(file => {
  if (fs.existsSync(file)) {
    combined += `---\n\n`;
    combined += `# ${file.replace('.md', '')}\n\n`;
    combined += fs.readFileSync(file, 'utf8');
    combined += `\n\n`;
  }
});

fs.writeFileSync('COMPLETE-DOCS.md', combined);

// Convert to PDF using pandoc (if available)
exec('pandoc COMPLETE-DOCS.md -o UWTP-Full-Guide.pdf', (error) => {
  if (error) {
    console.log('Pandoc not installed. PDF created as markdown.');
  } else {
    console.log('PDF created: UWTP-Full-Guide.pdf');
  }
});
```

## Method 4: Online Tools

1. Copy content from each .md file
2. Use https://dillinger.io/
3. Export as PDF

---

## Documentation Contents

| File | Pages | Description |
|------|-------|-------------|
| README.md | ~5 | Project overview, quick start |
| USER-GUIDE.md | ~15 | User instructions, workflows |
| ADMIN-GUIDE.md | ~25 | Admin configuration, security |
| TECHNICAL-DOCS.md | ~30 | Architecture, API, database |
| TESTING-GUIDE.md | ~20 | How testing works, best practices |
| PLAYWRIGHT-TEST-SUITE.md | ~25 | Test code examples, configuration |
| SELECTED-TOOLS-REFERENCE.md | ~10 | UI library reference |
| IMPLEMENTATION-ROADMAP.md | ~5 | Development roadmap |

**Total Documentation:** ~8 pages of content when combined
