#!/usr/bin/env python3
"""
Drive Analyzer - Compare JSON files from Google Drive and iCloud Drive scans
Finds files that are in both, only in one, or have differences
"""

import json
import sys
from pathlib import Path
from datetime import datetime
import argparse


def load_drive_data(json_file):
    """Load drive data from JSON file"""
    try:
        with open(json_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ File not found: {json_file}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in {json_file}: {e}")
        return None


def normalize_path(path):
    """Normalize path for comparison (handle different separators, etc.)"""
    return Path(path).as_posix().lower()


def analyze_drives(google_data, icloud_data):
    """Compare two drive datasets and find differences"""
    
    # Create lookup dictionaries by relative path
    google_files = {normalize_path(f["relative_path"]): f for f in google_data["files"]}
    icloud_files = {normalize_path(f["relative_path"]): f for f in icloud_data["files"]}
    
    google_paths = set(google_files.keys())
    icloud_paths = set(icloud_files.keys())
    
    # Find differences
    both_drives = google_paths & icloud_paths
    only_google = google_paths - icloud_paths
    only_icloud = icloud_paths - google_paths
    
    # Analyze files in both drives for differences
    same_files = []
    different_files = []
    
    for path in both_drives:
        google_file = google_files[path]
        icloud_file = icloud_files[path]
        
        # Compare size and modification time
        size_match = google_file["size"] == icloud_file["size"]
        time_match = google_file["modified_timestamp"] == icloud_file["modified_timestamp"]
        
        file_comparison = {
            "path": path,
            "google": google_file,
            "icloud": icloud_file,
            "size_match": size_match,
            "time_match": time_match,
            "identical": size_match and time_match
        }
        
        if file_comparison["identical"]:
            same_files.append(file_comparison)
        else:
            different_files.append(file_comparison)
    
    return {
        "summary": {
            "google_total": len(google_files),
            "icloud_total": len(icloud_files),
            "in_both": len(both_drives),
            "only_google": len(only_google),
            "only_icloud": len(only_icloud),
            "identical": len(same_files),
            "different": len(different_files)
        },
        "both_drives": both_drives,
        "only_google": only_google,
        "only_icloud": only_icloud,
        "same_files": same_files,
        "different_files": different_files,
        "google_files": google_files,
        "icloud_files": icloud_files
    }


def format_size(bytes_size):
    """Format file size in human readable format"""
    if bytes_size is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.1f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.1f} PB"


def print_analysis(analysis):
    """Print detailed analysis results"""
    summary = analysis["summary"]
    
    print("📊 DRIVE COMPARISON SUMMARY")
    print("=" * 50)
    print(f"Google Drive files: {summary['google_total']:,}")
    print(f"iCloud Drive files: {summary['icloud_total']:,}")
    print(f"Files in both:      {summary['in_both']:,}")
    print(f"Only in Google:     {summary['only_google']:,}")
    print(f"Only in iCloud:     {summary['only_icloud']:,}")
    print(f"Identical files:    {summary['identical']:,}")
    print(f"Different files:    {summary['different']:,}")
    
    # Only Google Drive files
    if analysis["only_google"]:
        print(f"\n📁 FILES ONLY IN GOOGLE DRIVE ({len(analysis['only_google'])})")
        print("-" * 40)
        for path in sorted(list(analysis["only_google"]))[:20]:  # Show first 20
            file_info = analysis["google_files"][path]
            size = format_size(file_info["size"])
            print(f"  {path} ({size})")
        if len(analysis["only_google"]) > 20:
            print(f"  ... and {len(analysis['only_google']) - 20} more")
    
    # Only iCloud Drive files  
    if analysis["only_icloud"]:
        print(f"\n☁️  FILES ONLY IN ICLOUD DRIVE ({len(analysis['only_icloud'])})")
        print("-" * 40)
        for path in sorted(list(analysis["only_icloud"]))[:20]:  # Show first 20
            file_info = analysis["icloud_files"][path]
            size = format_size(file_info["size"])
            print(f"  {path} ({size})")
        if len(analysis["only_icloud"]) > 20:
            print(f"  ... and {len(analysis['only_icloud']) - 20} more")
    
    # Different files (same name, different content/date)
    if analysis["different_files"]:
        print(f"\n⚠️  FILES WITH DIFFERENCES ({len(analysis['different_files'])})")
        print("-" * 40)
        for diff in analysis["different_files"][:10]:  # Show first 10
            print(f"  📄 {diff['path']}")
            
            g_size = format_size(diff["google"]["size"])
            i_size = format_size(diff["icloud"]["size"])
            
            if not diff["size_match"]:
                print(f"     Size: Google {g_size} vs iCloud {i_size}")
            
            if not diff["time_match"]:
                g_time = diff["google"]["modified"] or "Unknown"
                i_time = diff["icloud"]["modified"] or "Unknown"
                print(f"     Modified: Google {g_time[:19]} vs iCloud {i_time[:19]}")
            print()
        
        if len(analysis["different_files"]) > 10:
            print(f"  ... and {len(analysis['different_files']) - 10} more differences")


def save_analysis(analysis, output_file):
    """Save full analysis to JSON file"""
    # Convert sets to lists for JSON serialization
    json_analysis = {
        "summary": analysis["summary"],
        "both_drives": list(analysis["both_drives"]),
        "only_google": list(analysis["only_google"]),
        "only_icloud": list(analysis["only_icloud"]),
        "different_files": analysis["different_files"],
        "analysis_date": datetime.now().isoformat()
    }
    
    with open(output_file, 'w') as f:
        json.dump(json_analysis, f, indent=2)
    
    print(f"\n💾 Full analysis saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Analyze Google Drive and iCloud Drive file differences")
    parser.add_argument("--google", default="google_drive_files.json", help="Google Drive JSON file")
    parser.add_argument("--icloud", default="icloud_drive_files.json", help="iCloud Drive JSON file") 
    parser.add_argument("--output", default="drive_analysis.json", help="Output analysis JSON file")
    
    args = parser.parse_args()
    
    print("🔍 Loading drive data...")
    
    # Load data files
    google_data = load_drive_data(args.google)
    icloud_data = load_drive_data(args.icloud)
    
    if not google_data or not icloud_data:
        print("❌ Could not load both drive data files")
        sys.exit(1)
    
    print(f"✅ Loaded Google Drive: {len(google_data['files'])} files")
    print(f"✅ Loaded iCloud Drive: {len(icloud_data['files'])} files")
    
    # Analyze
    print("\n🔄 Analyzing differences...")
    analysis = analyze_drives(google_data, icloud_data)
    
    # Print results
    print_analysis(analysis)
    
    # Save detailed results
    save_analysis(analysis, args.output)
    
    print("\n✅ Analysis complete!")


if __name__ == "__main__":
    main()