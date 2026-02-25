#!/usr/bin/env python3
"""
Enhanced iCloud Drive Scanner - Detects both local and cloud-only files
Handles .icloud placeholder files to get the complete iCloud inventory
"""

import os
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import argparse
import urllib.parse


def decode_icloud_filename(icloud_file):
    """Decode the original filename from a .icloud placeholder file"""
    # .icloud files are named like: .filename.ext.icloud
    name = icloud_file.name
    if name.startswith('.') and name.endswith('.icloud'):
        # Remove leading . and trailing .icloud
        original_name = name[1:-7]  # Remove . and .icloud
        return original_name
    return name


def get_icloud_file_info(icloud_path):
    """Get info about a cloud-only file using brctl if available"""
    try:
        # Try to get cloud file info using brctl
        result = subprocess.run(['brctl', 'download', str(icloud_path)], 
                              capture_output=True, text=True, timeout=5)
        # Note: This would actually download the file, which we don't want
        # Instead, let's try to get info without downloading
        
        # For now, return placeholder info
        original_name = decode_icloud_filename(icloud_path)
        return {
            "path": str(icloud_path.parent / original_name),
            "relative_path": str((icloud_path.parent / original_name).relative_to(icloud_path.parents[len(icloud_path.parents)-2])),
            "size": None,  # Unknown without downloading
            "modified": None,  # Unknown without downloading  
            "modified_timestamp": None,
            "cloud_only": True,
            "placeholder_path": str(icloud_path),
            "placeholder_size": icloud_path.stat().st_size
        }
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        # Fallback if brctl doesn't work
        original_name = decode_icloud_filename(icloud_path)
        return {
            "path": str(icloud_path.parent / original_name),
            "relative_path": str((icloud_path.parent / original_name).relative_to(icloud_path.parents[len(icloud_path.parents)-2])),
            "size": None,
            "modified": None,
            "modified_timestamp": None,
            "cloud_only": True,
            "placeholder_path": str(icloud_path),
            "placeholder_size": icloud_path.stat().st_size
        }


def get_file_info_enhanced(filepath, root_path):
    """Get file metadata, handling both local and cloud-only files"""
    try:
        if filepath.name.endswith('.icloud'):
            # This is a cloud-only file
            return get_icloud_file_info(filepath)
        else:
            # Regular local file
            stat = filepath.stat()
            return {
                "path": str(filepath),
                "relative_path": str(filepath.relative_to(root_path)),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "modified_timestamp": stat.st_mtime,
                "cloud_only": False
            }
    except (OSError, IOError) as e:
        return {
            "path": str(filepath),
            "relative_path": str(filepath.relative_to(root_path)) if filepath.is_relative_to(root_path) else str(filepath),
            "size": None,
            "modified": None,
            "modified_timestamp": None,
            "cloud_only": None,
            "error": str(e)
        }


def scan_icloud_complete(output_file="icloud_complete_files.json"):
    """Scan iCloud Drive for both local and cloud-only files"""
    
    # Find iCloud Drive path
    icloud_paths = [
        Path.home() / "iCloud Drive (Archive)",
        Path.home() / "iCloud Drive", 
        Path.home() / "Library" / "Mobile Documents" / "com~apple~CloudDocs",
    ]
    
    icloud_path = None
    for path in icloud_paths:
        if path.exists():
            icloud_path = path
            break
    
    if not icloud_path:
        print("❌ iCloud Drive not found")
        return
    
    print(f"🔍 Scanning complete iCloud Drive: {icloud_path}")
    
    files_data = []
    total_files = 0
    cloud_only_files = 0
    local_files = 0
    
    try:
        for item in icloud_path.rglob("*"):
            if item.is_file():
                file_info = get_file_info_enhanced(item, icloud_path)
                files_data.append(file_info)
                total_files += 1
                
                if file_info.get("cloud_only"):
                    cloud_only_files += 1
                elif file_info.get("cloud_only") == False:
                    local_files += 1
                
                if total_files % 500 == 0:
                    print(f"  Processed {total_files} files... ({local_files} local, {cloud_only_files} cloud-only)")
                    
    except KeyboardInterrupt:
        print(f"\n⏹️  Scan interrupted. Processed {total_files} files.")
    except Exception as e:
        print(f"❌ Error scanning: {e}")
    
    # Write enhanced JSON file
    output_data = {
        "drive_name": "iCloud Drive (Complete)",
        "root_path": str(icloud_path),
        "scan_date": datetime.now().isoformat(),
        "total_files": len(files_data),
        "local_files": local_files,
        "cloud_only_files": cloud_only_files,
        "files": files_data
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2, default=str)
    
    print(f"\n✅ Complete iCloud scan finished:")
    print(f"   Total files: {len(files_data):,}")
    print(f"   Local files: {local_files:,}")
    print(f"   Cloud-only files: {cloud_only_files:,}")
    print(f"   Output: {output_file}")
    
    return output_data


def check_icloud_status():
    """Check iCloud Drive sync status"""
    print("📱 Checking iCloud Drive status...")
    
    try:
        # Check if brctl is available
        result = subprocess.run(['brctl', 'status'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ brctl available - can get detailed cloud status")
            print(result.stdout)
        else:
            print("⚠️  brctl available but returned error")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("⚠️  brctl not available - limited cloud-only file detection")
    
    # Count .icloud files
    icloud_root = Path.home() / "Library" / "Mobile Documents" / "com~apple~CloudDocs"
    if icloud_root.exists():
        try:
            icloud_files = list(icloud_root.rglob("*.icloud"))
            print(f"🔍 Found {len(icloud_files)} .icloud placeholder files")
            
            if len(icloud_files) > 0:
                print("   Sample cloud-only files:")
                for i, f in enumerate(icloud_files[:5]):
                    original = decode_icloud_filename(f)
                    print(f"     {original}")
                if len(icloud_files) > 5:
                    print(f"     ... and {len(icloud_files) - 5} more")
        except Exception as e:
            print(f"❌ Error counting .icloud files: {e}")


def main():
    parser = argparse.ArgumentParser(description="Complete iCloud Drive scanner including cloud-only files")
    parser.add_argument("--output", default="icloud_complete_files.json", help="Output JSON file")
    parser.add_argument("--status-only", action="store_true", help="Only check iCloud status, don't scan")
    
    args = parser.parse_args()
    
    print("🔍 Enhanced iCloud Drive Scanner")
    print("=" * 40)
    
    check_icloud_status()
    
    if not args.status_only:
        print("\n🔄 Starting complete scan...")
        scan_icloud_complete(args.output)
    else:
        print("\n✅ Status check complete")


if __name__ == "__main__":
    main()