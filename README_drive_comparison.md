# Drive Comparison Tool

Compare files between Google Drive and iCloud Drive to find what's in both, missing from either, or different between them.

## Quick Start

```bash
# Run everything at once
./run_drive_comparison.sh

# Or run steps manually
python3 drive_scanner.py
python3 drive_analyzer.py
```

## What It Does

### 1. Scanner (`drive_scanner.py`)
- Scans your Google Drive and iCloud Drive folders
- Creates JSON files with every file's path, size, and modification date
- Handles both local and cloud-only files (where possible)

**Outputs:**
- `google_drive_files.json` - All Google Drive files
- `icloud_drive_files.json` - All iCloud Drive files

### 2. Analyzer (`drive_analyzer.py`)  
- Compares the two JSON files
- Finds files that are identical, different, or only in one drive
- Shows size and date differences

**Output:**
- `drive_analysis.json` - Detailed comparison results
- Console summary of differences

## Options

### Scanner Options
```bash
python3 drive_scanner.py --help

# Custom paths
python3 drive_scanner.py --google-drive "/path/to/Google Drive" --icloud-drive "/path/to/iCloud Drive"

# Custom output directory
python3 drive_scanner.py --output-dir ./results
```

### Analyzer Options
```bash
python3 drive_analyzer.py --help

# Custom input files
python3 drive_analyzer.py --google my_google.json --icloud my_icloud.json --output comparison.json
```

## Expected Locations

The scanner will auto-detect these common paths:

### Google Drive
- `~/Google Drive`
- `~/GoogleDrive` 
- `~/My Drive`
- `/Volumes/GoogleDrive`

### iCloud Drive
- `~/iCloud Drive`
- `~/iCloud Drive (Archive)`
- `~/Library/Mobile Documents/com~apple~CloudDocs`

## iCloud Notes

- Uses `brctl status` if available to check iCloud sync status
- Cloud-only files (not downloaded locally) may be harder to detect
- Make sure iCloud Drive is synced before running

## Results

The analyzer will show:
- **Files in both drives** (identical or different)
- **Files only in Google Drive**
- **Files only in iCloud Drive** 
- **Files with differences** (size/date mismatches)

Perfect for:
- Finding duplicate storage
- Identifying sync issues
- Planning drive cleanup
- Ensuring backups are complete

## Example Output

```
📊 DRIVE COMPARISON SUMMARY
==================================================
Google Drive files: 1,234
iCloud Drive files: 1,567
Files in both:      987
Only in Google:     247
Only in iCloud:     580
Identical files:    856
Different files:    131
```