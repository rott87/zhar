# Quick Start Guide - Documentation Site

## 🚀 Activation Steps

### 1. Activate GitHub Pages

1. Go to repository settings on GitHub
2. Navigate to **Pages** section (left sidebar)
3. Under **Source**, select **GitHub Actions**
4. Click **Save**

### 2. Set up DNS (Optional - for custom domain)

1. Create a CNAME record in your DNS provider:
   - **Type**: CNAME
   - **Name**: `docs`
   - **Value**: `username.github.io` (or your GitHub Pages URL)
   - **TTL**: 3600 (or default)

2. Wait for DNS propagation (usually 5-60 minutes)

### 3. Verify Deployment

After activation, the site will be automatically deployed on the next push to `main` branch.

Check deployment status:
- Go to **Actions** tab in GitHub
- Look for **Generate and Publish Documentation** workflow
- Check **Publish Documentation Site** job status

### 4. Access the Site

- **GitHub Pages URL**: `https://username.github.io/repository-name/`
- **Custom Domain** (after DNS setup): `https://docs.zhar.bg`

## 📋 Local Testing

### Prerequisites

```bash
pip install -e .[docs]
```

### Build Site Locally

```bash
# Generate documentation
python tools/stdlib_doc_generator.py --root . --json

# Build site
mkdocs build

# Serve locally
mkdocs serve
```

Then open http://localhost:8000 in your browser.

## 🔍 Troubleshooting

### Site Not Deploying

1. Check GitHub Actions workflow status
2. Verify `mkdocs.yml` is valid: `python3 -c "import yaml; yaml.safe_load(open('mkdocs.yml'))"`
3. Check for errors in workflow logs

### DNS Not Working

1. Verify CNAME record is correct
2. Wait for DNS propagation (can take up to 24 hours)
3. Check DNS with: `dig docs.zhar.bg` or `nslookup docs.zhar.bg`

### Documentation Not Generating

1. Check if `tools/stdlib_doc_generator.py` runs successfully
2. Verify `std/**/*.zhar` files exist
3. Check for syntax errors in `.zhar` files

## 📚 Documentation Structure

```
docs/
├── index.md          # Main index page
├── STATUS.md         # Status page
├── DEPLOYMENT.md     # Deployment guide
├── QUICKSTART.md     # This file
├── CNAME             # Custom domain configuration
└── stdlib/
    ├── bg/           # Bulgarian documentation (86 files)
    ├── en/           # English documentation (86 files)
    └── metadata.json # Metadata for programmatic access
```

## 🔗 Useful Links

- [MkDocs Documentation](https://www.mkdocs.org/)
- [MkDocs Material Theme](https://squidfunk.github.io/mkdocs-material/)
- [GitHub Pages Documentation](https://docs.github.com/en/pages)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

## 📝 Next Steps

1. ✅ Activate GitHub Pages
2. ✅ Set up DNS (if using custom domain)
3. ⚠️ Add type annotations to stdlib functions
4. ⚠️ Add examples to function comments
5. ⚠️ Improve documentation quality

## ✅ Status

- ✅ Documentation generator: Complete
- ✅ MkDocs site: Configured
- ✅ GitHub Pages workflow: Ready
- ✅ CNAME file: Created
- ⚠️ GitHub Pages: Needs activation
- ⚠️ DNS: Needs setup
