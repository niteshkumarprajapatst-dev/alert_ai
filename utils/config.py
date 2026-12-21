"""
Configuration Module
Central configuration for ALERTAI system
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / 'data'
    UPLOAD_DIR = DATA_DIR / 'uploads'
    PROCESSED_DIR = DATA_DIR / 'processed'
    MODEL_DIR = DATA_DIR / 'models'
    STATIC_DIR = BASE_DIR / 'static'
    
    # Create directories if they don't exist
    for dir_path in [DATA_DIR, UPLOAD_DIR, PROCESSED_DIR, MODEL_DIR, STATIC_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # API Keys (from environment variables)
    GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    
    # Model Configuration
    YOLO_MODEL = 'yolov8m.pt'
    CLIP_MODEL = 'ViT-B/32'
    CONFIDENCE_THRESHOLD = 0.5
    
    # Location Service Configuration
    DEFAULT_SEARCH_RADIUS = 5000  # meters
    MAX_NEARBY_SERVICES = 10
    
    # Upload Configuration
    MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    
    # Emergency Numbers by Country
    EMERGENCY_NUMBERS = {
        'US': {'police': '911', 'fire': '911', 'ambulance': '911'},
        'UK': {'police': '999', 'fire': '999', 'ambulance': '999'},
        'IN': {'police': '100', 'fire': '101', 'ambulance': '108'},
        'CA': {'police': '911', 'fire': '911', 'ambulance': '911'},
        'AU': {'police': '000', 'fire': '000', 'ambulance': '000'},
        'DE': {'police': '110', 'fire': '112', 'ambulance': '112'},
        'FR': {'police': '17', 'fire': '18', 'ambulance': '15'},
        'JP': {'police': '110', 'fire': '119', 'ambulance': '119'},
        'CN': {'police': '110', 'fire': '119', 'ambulance': '120'},
        'BR': {'police': '190', 'fire': '193', 'ambulance': '192'}
    }
    
    # UI Configuration
    PAGE_TITLE = "ALERTAI - Emergency Detection System"
    PAGE_ICON = "🚨"
    THEME_COLOR = "#FF4B4B"
    
    # Response Time Estimates
    RESPONSE_TIMES = {
        'critical': '5-10 minutes',
        'major': '10-15 minutes',
        'minor': '15-30 minutes'
    }
    
    # Severity Colors
    SEVERITY_COLORS = {
        'critical': '#FF0000',  # Red
        'major': '#FF8C00',     # Dark Orange
        'minor': '#FFD700',     # Gold
        'low': '#32CD32'        # Lime Green
    }
    
    # Detection Labels
    VEHICLE_CLASSES = ['car', 'truck', 'bus', 'motorcycle', 'bicycle']
    EMERGENCY_CLASSES = ['fire', 'smoke', 'person', 'accident']
    
    @classmethod
    def get_upload_path(cls, filename):
        """Get full upload path for a file"""
        return cls.UPLOAD_DIR / filename
    
    @classmethod
    def get_processed_path(cls, filename):
        """Get full processed path for a file"""
        return cls.PROCESSED_DIR / filename
    
    @classmethod
    def is_allowed_file(cls, filename):
        """Check if file extension is allowed"""
        return Path(filename).suffix.lower() in cls.ALLOWED_EXTENSIONS

# Create global config instance
config = Config()