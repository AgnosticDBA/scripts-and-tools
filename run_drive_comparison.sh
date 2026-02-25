#!/bin/bash
# Drive Comparison Runner
# Scans both Google Drive and iCloud Drive, then analyzes differences

set -e

echo "🔍 Drive Comparison Tool"
echo "======================="
echo

# Make scripts executable
chmod +x drive_scanner.py drive_analyzer.py

echo "Step 1: Scanning drives for files..."
python3 drive_scanner.py "$@"

echo
echo "Step 2: Analyzing differences..."

if [[ -f "google_drive_files.json" && -f "icloud_drive_files.json" ]]; then
    python3 drive_analyzer.py
    echo
    echo "✅ Complete! Check these files:"
    echo "  📄 google_drive_files.json  - Google Drive file list"
    echo "  ☁️  icloud_drive_files.json  - iCloud Drive file list" 
    echo "  📊 drive_analysis.json      - Detailed comparison results"
else
    echo "⚠️  Missing JSON files - check scanner output above"
fi