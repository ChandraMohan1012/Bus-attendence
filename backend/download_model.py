"""Download DeepFace FaceNet model manually"""
import os
import requests
from pathlib import Path

# DeepFace stores models in user's home directory
home = Path.home()
deepface_home = home / '.deepface' / 'weights'
deepface_home.mkdir(parents=True, exist_ok=True)

model_url = "https://github.com/serengil/deepface_models/releases/download/v1.0/facenet_weights.h5"
model_path = deepface_home / "facenet_weights.h5"

print(f"Downloading FaceNet model from GitHub...")
print(f"URL: {model_url}")
print(f"Destination: {model_path}")
print()

if model_path.exists():
    print(f"✓ Model already exists at {model_path}")
    print(f"  Size: {model_path.stat().st_size / (1024*1024):.2f} MB")
else:
    try:
        response = requests.get(model_url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        
        with open(model_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size:
                        percent = (downloaded / total_size) * 100
                        print(f"\rDownloading: {percent:.1f}% ({downloaded/(1024*1024):.2f} MB / {total_size/(1024*1024):.2f} MB)", end='')
        
        print("\n✓ Model downloaded successfully!")
        print(f"  Location: {model_path}")
        print(f"  Size: {model_path.stat().st_size / (1024*1024):.2f} MB")
        
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print("\nAlternative: You can manually download from:")
        print(f"  {model_url}")
        print(f"And save it to:")
        print(f"  {model_path}")
