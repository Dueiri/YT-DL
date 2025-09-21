# CLI Module for the YouTube downloader with built-in compression
from yt_dlp import YoutubeDL
import argparse
import json
import os
import subprocess
import sys

class Downloader:
    def __init__(self, url, path, name, compress=False):
        self.url = url
        self.path = path
        self.compress = compress
        self.name = name

    def download(self):
        # Ensure the path exists
        os.makedirs(self.path, exist_ok=True)

        # Build output template
        filename_template = self.name if self.name else '%(title)s'
        outtmpl = os.path.join(self.path, f"{filename_template}.%(ext)s")

        # YoutubeDL options (default: mp3)
        ydl_opts = {
            'outtmpl': outtmpl,
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '128' if self.compress else '256',
            }],
        }

        with YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(self.url)
            ext = 'mp3'
            downloaded_file = os.path.join(self.path, f"{info_dict.get('title')}.{ext}")

        # Rename if name provided
        if self.name:
            new_file_path = os.path.join(self.path, f"{self.name}.{ext}")
            if os.path.exists(downloaded_file):
                os.rename(downloaded_file, new_file_path)
            downloaded_file = new_file_path

        return downloaded_file


CONFIG_FILE = "config.json"

# Load config
if os.path.exists(CONFIG_FILE):
    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)
else:
    config = {"default_path": ""}

# Arg parser
parser = argparse.ArgumentParser(description="YT_DLP powered YouTube downloader (MP3 only)")
parser.add_argument("URL", nargs="?", help="Enter a YouTube URL")
parser.add_argument("Path", nargs="?", help="Enter the File Path (optional, overrides default)")
parser.add_argument("Name", nargs="?", help="Desired name for your downloaded file (defaults to video title)")
parser.add_argument("-d", "--default", metavar="PATH", help="Set default download path", type=str)
parser.add_argument("-c", "--compress", action="store_true", help="Download with compression (128 kbps instead of 256 kbps)")

args = parser.parse_args()

# Handle default path flag
if args.default:
    if not os.path.exists(args.default):
        print(f"Error: Path '{args.default}' does not exist.")
        sys.exit(1)
    config["default_path"] = args.default
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)
    print(f"Default path set to: {args.default}")
    sys.exit(0)

# Determine download path
download_path = args.Path or config.get("default_path")
if not download_path:
    print("Error: No path provided and no default path set. Use -d PATH to configure a default.")
    sys.exit(1)

if not os.path.exists(download_path):
    print(f"Invalid File Path at {download_path}!")
    sys.exit(1)

# Validate URL
if not args.URL:
    print("Error: No URL provided.")
    args.URL = input("URL: ")
    if not args.URL:
        sys.exit(1)

print("Arguments:", args)
print(f"Download path: {download_path}")

download = Downloader(url=args.URL, path=download_path, name=args.Name, compress=args.compress)
file_path = download.download()
print(f"Downloaded file to: {file_path}")
