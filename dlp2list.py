#!/usr/bin/env python3
import yt_dlp
import csv
import os
import sys
import argparse
from tqdm import tqdm

# --- CONSTANTS ---
VERSION = "0.0.3"
# -----------------

class MyLogger:
    """Silences yt-dlp internal logging to keep the progress bar clean."""
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass

def harvest_youtube_urls(niche, limit=100):
    """
    Performs a YouTube search and extracts unique channel URLs.
    """
    print(f"[*] dlp2list v{VERSION} | Niche: '{niche}' | Target Width: {limit}")
    
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'logger': MyLogger(),
        'extract_flat': 'in_playlist',
        'force_generic_utils': True,
        'skip_download': True,
    }

    search_url = f"ytsearch{limit}:{niche}"
    urls = set()

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            # Extract everything in one go to ensure search accuracy
            results = ydl.extract_info(search_url, download=False)
            
            if 'entries' in results:
                entries = results['entries']
                # Progress bar runs over the returned result set
                with tqdm(total=len(entries), desc="Harvesting", unit="vid", bar_format='{l_bar}{bar:30}{r_bar}') as pbar:
                    for entry in entries:
                        url = entry.get('uploader_url')
                        if url:
                            urls.add(url)
                        pbar.update(1)
            
            print(f"\n[+] Found {len(urls)} unique channel URLs.")
            return urls

        except Exception as e:
            print(f"\n[!] Search failed: {e}")
            return set()

def save_to_csv(url_set, niche):
    """
    Saves the set of URLs to a single-column CSV file using the niche name as filename.
    """
    # Sanitize niche name for the filename
    safe_niche = "".join([c if c.isalnum() else "_" for c in niche])
    filename = f"{safe_niche}.csv"
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Raw URLs only, no header, sorted alphabetically
            for url in sorted(url_set):
                writer.writerow([url])
        
        print(f"[+] Successfully saved results to: {os.path.abspath(filename)}")
    except Exception as e:
        print(f"[!] Error saving CSV: {e}")

def main():
    parser = argparse.ArgumentParser(
        description=f"dlp2list v{VERSION} - Harvest YouTube channel URLs by niche."
    )
    
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {VERSION}"
    )
    
    parser.add_argument(
        "niche", 
        help="The search term/niche to look for"
    )
    
    parser.add_argument(
        "-n", "--number", 
        type=int, 
        default=100, 
        help="Search width: Number of results to check (default: 100)"
    )

    args = parser.parse_args()

    # Execute harvest
    url_data = harvest_youtube_urls(args.niche, limit=args.number)
    
    if url_data:
        save_to_csv(url_data, args.niche)
    else:
        print("[-] No URLs harvested.")

if __name__ == "__main__":
    main()