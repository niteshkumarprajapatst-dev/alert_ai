"""
Setup script to download all required models
Run this first: python setup_models.py
"""

import os
import sys
from ultralytics import YOLO
import torch

def setup_models():
    """Download and setup all AI models"""
    
    print("="*60)
    print("🚀 ALERTAI Model Setup")
    print("="*60)
    
    # Create directories
    os.makedirs('data/models', exist_ok=True)
    os.makedirs('data/uploads', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    
    # 1. Download YOLOv8
    print("\n📦 Downloading YOLOv8 model...")
    try:
        model = YOLO('yolov8m.pt')  # Auto-downloads
        print("✅ YOLOv8 model downloaded successfully!")
    except Exception as e:
        print(f"❌ Error downloading YOLOv8: {e}")
        sys.exit(1)
    
    print("\n✅ All models downloaded successfully!")
    print("🎯 You can now run: streamlit run main.py")

if __name__ == "__main__":
    setup_models()