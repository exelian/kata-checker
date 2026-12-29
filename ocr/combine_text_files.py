#!/usr/bin/env python3
"""Export every page of a scanned PDF as a lossless PNG.

Usage:     python pdf_to_png.py "My Book.pdf"
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

PAGE_NR = re.compile(r"page_(\d+).json")

def main():
    parser = argparse.ArgumentParser(description="Combine NDLOCR-lite output files")
    parser.add_argument("folder", type=Path, help="Folder with NDLOCR files")
    args = parser.parse_args()

    if not args.folder.is_dir():
        sys.exit(f"Folder not found: {args.folder}")

    combined_file = args.folder / "combined.txt"
    
    with combined_file.open('w', encoding="UTF-8") as f:
        for file_path in args.folder.glob("page_*.json"):
            page_nr = PAGE_NR.match(file_path.name).group(1)
            f.write(f"\n\n--- page {page_nr} ---\n\n")
            
            with file_path.open(encoding="UTF-8") as json_file:
                json_data = json.load(json_file)
                if len(json_data["contents"]) > 1:
                    sys.exit(f"Strange format JSON, check input for {file_path}")
                for bounding_box in json_data["contents"][0]:
                    f.write(f"{bounding_box['text']} # Confidence: {bounding_box['confidence']}\n")


    print("Done.")


if __name__ == "__main__":
    main()