#!/bin/bash

# Serebro Telegram Bot - Project Cleanup Script
# Removes temporary files, test scripts, and artifacts

echo "🧹 Starting project cleanup..."

# Remove temporary documentation files
echo "📄 Removing temporary documentation files..."
rm -f *.md 2>/dev/null || true
rm -f *_SUMMARY.md 2>/dev/null || true
rm -f *_IMPLEMENTATION*.md 2>/dev/null || true
rm -f SESSION_*.md 2>/dev/null || true
rm -f CRITICAL_*.md 2>/dev/null || true
rm -f INCIDENT_*.md 2>/dev/null || true
rm -f CONTEXT_*.md 2>/dev/null || true
rm -f UX_*.md 2>/dev/null || true
rm -f STATS_*.md 2>/dev/null || true
rm -f MONTHLY_REPORTS_*.md 2>/dev/null || true
rm -f GOOGLE_SHEETS_*.md 2>/dev/null || true
rm -f PROJECT_STATUS.md 2>/dev/null || true

# Remove test and diagnostic scripts
echo "🔧 Removing test and diagnostic scripts..."
rm -f test_*.py 2>/dev/null || true
rm -f debug_*.py 2>/dev/null || true
rm -f diagnose_*.py 2>/dev/null || true
rm -f comprehensive_*.py 2>/dev/null || true
rm -f cleanup_*.py 2>/dev/null || true
rm -f improvements_*.py 2>/dev/null || true
rm -f monthly_report_daemon.py 2>/dev/null || true

# Remove diagnostic results
echo "📊 Removing diagnostic results..."
rm -f *_results.json 2>/dev/null || true
rm -f diagnostic_*.json 2>/dev/null || true

# Remove temporary images
echo "🖼️ Removing temporary images..."
rm -f *.jpg *.jpeg *.png *.gif 2>/dev/null || true
rm -f photo_* 2>/dev/null || true

# Remove Zone.Identifier files
echo "🗑️ Removing Zone.Identifier files..."
rm -f *:Zone.Identifier 2>/dev/null || true

# Remove Python cache
echo "🐍 Removing Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "*.pyo" -delete 2>/dev/null || true

# Try to remove duplicate documentation folder
echo "📁 Attempting to remove duplicate documentation folder..."
if [ -d "Project documentation/" ]; then
    echo "⚠️  'Project documentation/' requires manual removal (root permissions needed)"
    echo "   Run: sudo rm -rf 'Project documentation/'"
fi

# Clean logs but keep directory
echo "📝 Cleaning old logs..."
if [ -d "logs/" ]; then
    find logs/ -name "*.log.*" -mtime +7 -delete 2>/dev/null || true
    echo "Kept logs/ directory and recent logs"
fi

# Remove virtual environment if it exists
if [ -d "venv/" ]; then
    echo "🌐 Removing virtual environment..."
    rm -rf venv/
    echo "✅ Virtual environment removed (can be recreated with: python -m venv venv)"
fi

# Show final project structure
echo ""
echo "📂 Final project structure:"
echo "├── config/          # Configuration files"
echo "├── handlers/        # Telegram handlers"
echo "├── services/        # Google Sheets integration"
echo "├── utils/           # Utilities and keyboards"
echo "├── docs/            # 📚 Complete documentation"
echo "├── logs/            # Application logs"
echo "├── main.py          # Main application"
echo "├── Dockerfile       # Docker configuration"
echo "├── docker-compose.yml # Docker Compose"
echo "├── deploy-beget.sh  # 🚀 VPS deployment"
echo "├── monitor-beget.sh # 📊 Monitoring"
echo "├── backup-beget.sh  # 💾 Backup system"
echo "├── restore-beget.sh # 🔄 Recovery"
echo "├── requirements*.txt # Dependencies"
echo "├── .env.example     # Environment template"
echo "└── .gitignore       # Git ignore rules"

echo ""
echo "✅ Cleanup completed!"
echo "📋 Essential files preserved:"
echo "   - Production code and configuration"
echo "   - Complete documentation in docs/"
echo "   - Deployment and monitoring scripts"
echo "   - Docker configuration"
echo ""
echo "🗑️  Removed:"
echo "   - Temporary documentation files"
echo "   - Test and diagnostic scripts" 
echo "   - Debug and analysis files"
echo "   - Temporary images"
echo "   - Virtual environment"
echo "   - Python cache files"
echo ""
echo "🚀 Project is now clean and ready for production deployment!"