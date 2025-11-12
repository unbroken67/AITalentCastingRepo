#!/usr/bin/env python3
"""
Download and prepare open-source talent datasets
Supports IMDb, Kaggle Movies Dataset, and Cornell Movie Dialogs
"""

import os
import sys
import requests
import gzip
import shutil
from pathlib import Path
from typing import Optional
import argparse

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class DatasetDownloader:
    """Download and prepare external datasets for TalentScout AI"""
    
    def __init__(self, data_dir: str = "data/external"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def download_imdb_datasets(self):
        """
        Download IMDb non-commercial datasets
        Source: https://datasets.imdbws.com/
        License: Free for non-commercial use
        """
        print("📥 Downloading IMDb datasets...")
        
        imdb_dir = self.data_dir / "imdb"
        imdb_dir.mkdir(exist_ok=True)
        
        datasets = {
            'name.basics': 'https://datasets.imdbws.com/name.basics.tsv.gz',
            'title.basics': 'https://datasets.imdbws.com/title.basics.tsv.gz',
            'title.principals': 'https://datasets.imdbws.com/title.principals.tsv.gz',
            'title.ratings': 'https://datasets.imdbws.com/title.ratings.tsv.gz',
        }
        
        for name, url in datasets.items():
            gz_file = imdb_dir / f"{name}.tsv.gz"
            tsv_file = imdb_dir / f"{name}.tsv"
            
            if tsv_file.exists():
                print(f"  ℹ️  {name}.tsv already exists, skipping...")
                continue
            
            print(f"  📦 Downloading {name}...")
            try:
                response = requests.get(url, stream=True)
                response.raise_for_status()
                
                # Download with progress
                total_size = int(response.headers.get('content-length', 0))
                with open(gz_file, 'wb') as f:
                    downloaded = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size:
                            percent = (downloaded / total_size) * 100
                            print(f"    {percent:.1f}%", end='\r')
                
                print(f"\n  📦 Decompressing {name}...")
                with gzip.open(gz_file, 'rb') as f_in:
                    with open(tsv_file, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
                
                # Clean up compressed file
                gz_file.unlink()
                
                file_size = tsv_file.stat().st_size / (1024 * 1024)
                print(f"  ✅ {name}.tsv ready ({file_size:.1f} MB)")
                
            except Exception as e:
                print(f"  ❌ Error downloading {name}: {e}")
                continue
        
        print("\n✅ IMDb datasets download complete!")
        print(f"📁 Location: {imdb_dir.absolute()}")
        
    def download_cornell_dialogs(self):
        """
        Download Cornell Movie-Dialogs Corpus
        Source: https://www.cs.cornell.edu/~cristian/Cornell_Movie-Dialogs_Corpus.html
        License: Free for research
        """
        print("\n📥 Downloading Cornell Movie-Dialogs Corpus...")
        
        cornell_dir = self.data_dir / "cornell_dialogs"
        cornell_dir.mkdir(exist_ok=True)
        
        url = "http://www.cs.cornell.edu/~cristian/data/cornell_movie_dialogs_corpus.zip"
        zip_file = cornell_dir / "cornell_movie_dialogs_corpus.zip"
        
        if (cornell_dir / "movie_lines.txt").exists():
            print("  ℹ️  Cornell dialogs already downloaded")
            return
        
        try:
            print("  📦 Downloading...")
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            with open(zip_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print("  📦 Extracting...")
            import zipfile
            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(cornell_dir)
            
            zip_file.unlink()
            print(f"  ✅ Cornell dialogs ready")
            print(f"  📁 Location: {cornell_dir.absolute()}")
            
        except Exception as e:
            print(f"  ❌ Error downloading Cornell dialogs: {e}")
    
    def setup_kaggle_instructions(self):
        """
        Print instructions for downloading Kaggle datasets
        (Requires Kaggle API credentials)
        """
        print("\n📥 Kaggle Datasets Setup")
        print("=" * 60)
        print("\nKaggle datasets require API credentials. Follow these steps:")
        print("\n1. Create a Kaggle account: https://www.kaggle.com/")
        print("2. Go to Account Settings > API > Create New API Token")
        print("3. Download kaggle.json to ~/.kaggle/kaggle.json")
        print("4. Install Kaggle CLI: pip install kaggle")
        print("\n5. Download datasets using:")
        print("\n   # The Movies Dataset")
        print("   kaggle datasets download -d rounakbanik/the-movies-dataset")
        print("   unzip the-movies-dataset.zip -d data/external/movies/")
        print("\n   # IMDb Data")
        print("   kaggle datasets download -d PromptCloudHQ/imdb-data")
        print("   unzip imdb-data.zip -d data/external/imdb_kaggle/")
        print("\n   # Broadway Shows")
        print("   kaggle datasets download -d jessemostipak/broadway-weekly-grosses")
        print("   unzip broadway-weekly-grosses.zip -d data/external/broadway/")
        print("\n" + "=" * 60)

def main():
    parser = argparse.ArgumentParser(
        description="Download external datasets for TalentScout AI"
    )
    parser.add_argument(
        '--imdb', 
        action='store_true',
        help='Download IMDb datasets (1.5GB compressed, ~5GB extracted)'
    )
    parser.add_argument(
        '--cornell',
        action='store_true',
        help='Download Cornell Movie-Dialogs Corpus'
    )
    parser.add_argument(
        '--kaggle-info',
        action='store_true',
        help='Show instructions for downloading Kaggle datasets'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Download all available datasets (IMDb + Cornell)'
    )
    parser.add_argument(
        '--data-dir',
        default='data/external',
        help='Directory to store downloaded datasets (default: data/external)'
    )
    
    args = parser.parse_args()
    
    # If no specific dataset selected, show help
    if not any([args.imdb, args.cornell, args.kaggle_info, args.all]):
        parser.print_help()
        print("\n💡 Tip: Start with --cornell (small, 9MB) or --kaggle-info")
        print("⚠️  Warning: --imdb downloads ~1.5GB of data")
        return
    
    downloader = DatasetDownloader(data_dir=args.data_dir)
    
    print("🎬 TalentScout AI - Dataset Downloader")
    print("=" * 60)
    
    if args.all or args.imdb:
        print("\n⚠️  IMDb datasets are large (~1.5GB compressed, ~5GB extracted)")
        confirm = input("Continue? (y/N): ")
        if confirm.lower() == 'y':
            downloader.download_imdb_datasets()
        else:
            print("Skipped IMDb download")
    
    if args.all or args.cornell:
        downloader.download_cornell_dialogs()
    
    if args.kaggle_info:
        downloader.setup_kaggle_instructions()
    
    print("\n✅ Dataset download complete!")
    print(f"\n📁 All datasets stored in: {Path(args.data_dir).absolute()}")
    print("\n📚 Next steps:")
    print("  1. Process datasets: python utils/process_external_data.py")
    print("  2. Generate embeddings: python utils/generate_sample_data.py --source external")
    print("  3. Import to database: python database/init_db.py")
    print("\n📖 Documentation: See DATASETS.md for details")

if __name__ == "__main__":
    main()
