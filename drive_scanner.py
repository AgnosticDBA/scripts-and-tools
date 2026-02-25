#!/usr/bin/env python3
"""
Drive Scanner - Compare Google Drive and iCloud Drive files
Generates JSON files with file metadata for comparison analysis
"""

import os
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import argparse


def get_file_info(filepath):
    """Get file metadata (size, modification date)"""
    try:
        stat = filepath.stat()
        return {
            "path": str(filepath),
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "modified_timestamp": stat.st_mtime
        }
    except (OSError, IOError) as e:
        return {
            "path": str(filepath),
            "size": None,
            "modified": None,
            "modified_timestamp": None,
            "error": str(e)
        }


def scan_directory_recursive(root_path, output_file, drive_name):
    """Recursively scan directory and generate JSON file"""
    files_data = []
    root_path = Path(root_path).expanduser().resolve()
    
    print(f"Scanning {drive_name}: {root_path}")
    
    if not root_path.exists():
        print(f"❌ Path does not exist: {root_path}")
        return
    
    total_files = 0
    
    try:
        for item in root_path.rglob("*"):
            if item.is_file():
                file_info = get_file_info(item)
                # Make path relative to root for cleaner comparison
                relative_path = item.relative_to(root_path)
                file_info["relative_path"] = str(relative_path)
                files_data.append(file_info)
                total_files += 1
                
                if total_files % 100 == 0:
                    print(f"  Processed {total_files} files...")
                    
    except KeyboardInterrupt:
        print(f"\n⏹️  Scan interrupted. Processed {total_files} files.")
    except Exception as e:
        print(f"❌ Error scanning: {e}")
    
    # Write JSON file
    output_data = {
        "drive_name": drive_name,
        "root_path": str(root_path),
        "scan_date": datetime.now().isoformat(),
        "total_files": len(files_data),
        "files": files_data
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2, default=str)
    
    print(f"✅ {drive_name} scan complete: {len(files_data)} files → {output_file}")


def get_icloud_status():
    """Check iCloud Drive status and get sync info"""
    try:
        # Try to get iCloud status using brctl
        result = subprocess.run(['brctl', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            print("📱 iCloud Drive Status:")
            print(result.stdout)
            return True
    except FileNotFoundError:
        print("⚠️  brctl not found - some iCloud files might be cloud-only and not detected")
        return False


def find_icloud_drive_path():
    """Find the iCloud Drive path"""
    possible_paths = [
        Path.home() / "iCloud Drive (Archive)",
        Path.home() / "iCloud Drive",
        Path.home() / "Library" / "Mobile Documents" / "com~apple~CloudDocs",
    ]
    
    for path in possible_paths:
        if path.exists():
            print(f"📁 Found iCloud Drive at: {path}")
            return path
    
    print("❌ Could not find iCloud Drive path")
    return None


def find_google_drive_path():
    """Find Google Drive path"""
    possible_paths = [
        Path.home() / "Google Drive",
        Path.home() / "GoogleDrive", 
        Path.home() / "My Drive",
        Path("/Volumes/GoogleDrive"),
    ]
    
    for path in possible_paths:
        if path.exists():
            print(f"📁 Found Google Drive at: {path}")
            return path
    
    # Ask user for custom path
    print("❓ Google Drive not found in common locations.")
    custom_path = input("Enter Google Drive path (or press Enter to skip): ").strip()
    if custom_path:
        custom_path = Path(custom_path).expanduser()
        if custom_path.exists():
            return custom_path
        else:
            print(f"❌ Path does not exist: {custom_path}")
    
    return None


def main():
    parser = argparse.ArgumentParser(description="Scan Google Drive and iCloud Drive for file comparison")
    parser.add_argument("--google-drive", help="Path to Google Drive folder")
    parser.add_argument("--icloud-drive", help="Path to iCloud Drive folder")
    parser.add_argument("--output-dir", default=".", help="Directory for output JSON files")
    
    args = parser.parse_args()
    
    print("🔍 Drive Scanner Starting...")
    print("=" * 50)
    
    # Find Google Drive
    if args.google_drive:
        google_path = Path(args.google_drive).expanduser()
    else:
        google_path = find_google_drive_path()
    
    # Find iCloud Drive  
    if args.icloud_drive:
        icloud_path = Path(args.icloud_drive).expanduser()
    else:
        icloud_path = find_icloud_drive_path()
    
    # Check iCloud status
    get_icloud_status()
    
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # Scan Google Drive
    if google_path:
        google_output = output_dir / "google_drive_files.json"
        scan_directory_recursive(google_path, google_output, "Google Drive")
    else:
        print("⏭️  Skipping Google Drive scan (path not found)")
    
    # Scan iCloud Drive
    if icloud_path:
        icloud_output = output_dir / "icloud_drive_files.json"
        scan_directory_recursive(icloud_path, icloud_output, "iCloud Drive")
    else:
        print("⏭️  Skipping iCloud Drive scan (path not found)")
    
    print("\n" + "=" * 50)
    print("✅ Scan complete! JSON files ready for analysis.")
    
    if google_path and icloud_path:
        print("\nNext steps:")
        print("1. Review the generated JSON files")
        print("2. Run analysis script to find differences")


if __name__ == "__main__":
    main()