"""
Accident Detection Module
Handles AI-based accident and fire detection
"""

from ultralytics import YOLO
import torch
from PIL import Image
import numpy as np
import cv2

class AccidentDetector:
    def __init__(self):
        """Initialize detection models"""
        # Load YOLOv8
        self.yolo_model = YOLO('yolov8m.pt')
        
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Accident-related classes
        self.vehicle_classes = ['car', 'truck', 'bus', 'motorcycle', 'bicycle']
        self.emergency_indicators = ['person', 'fire', 'smoke']
        
        # Lower confidence threshold for better detection
        self.confidence_threshold = 0.15
        
    def detect_objects(self, image_path):
        """Detect objects using YOLOv8"""
        # Run with lower confidence for better detection
        results = self.yolo_model(image_path, conf=self.confidence_threshold)
        
        detections = []
        for r in results:
            boxes = r.boxes
            if boxes is not None:
                for box in boxes:
                    class_id = int(box.cls)
                    class_name = self.yolo_model.names[class_id]
                    confidence = float(box.conf)
                    bbox = box.xyxy[0].tolist()
                    
                    detections.append({
                        'class': class_name,
                        'confidence': confidence,
                        'bbox': bbox
                    })
        
        return detections
    
    def check_for_injury_indicators(self, image_path):
        """Check for visual indicators of injury or accident"""
        # Load image
        image = cv2.imread(image_path)
        
        # Convert to HSV for blood/injury detection
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Define range for red colors (potential blood)
        lower_red1 = np.array([0, 50, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 50, 50])
        upper_red2 = np.array([180, 255, 255])
        
        # Create masks for red regions
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = mask1 + mask2
        
        # Calculate percentage of red in image
        red_pixels = np.sum(red_mask > 0)
        total_pixels = image.shape[0] * image.shape[1]
        red_percentage = (red_pixels / total_pixels) * 100
        
        # Check for injury indicators
        has_injury_signs = red_percentage > 0.5  # If more than 0.5% red
        
        return has_injury_signs, red_percentage
    
    def classify_scene(self, image_path, detections):
        """Classify scene based on detections and visual analysis"""
        # Count detected objects
        vehicle_count = sum(1 for d in detections if d['class'] in self.vehicle_classes)
        person_count = sum(1 for d in detections if d['class'] == 'person')
        
        # Check for injury indicators
        has_injury_signs, red_percentage = self.check_for_injury_indicators(image_path)
        
        # Determine scenario
        scenario = "normal scene"
        confidence = 0.3
        
        # Emergency detection logic
        if has_injury_signs and person_count > 0:
            scenario = "person with potential injuries detected"
            confidence = 0.9
        elif person_count > 0 and vehicle_count > 0:
            scenario = "potential vehicle-pedestrian accident"
            confidence = 0.8
        elif person_count > 0 and has_injury_signs:
            scenario = "injured person detected"
            confidence = 0.85
        elif vehicle_count >= 2:
            scenario = "potential vehicle collision"
            confidence = 0.7
        elif vehicle_count == 1 and person_count > 0:
            scenario = "vehicle and pedestrian interaction"
            confidence = 0.6
        elif person_count > 0:
            # Even single person could be in distress
            scenario = "person detected - potential emergency"
            confidence = 0.5
        
        return {
            'scenario': scenario,
            'confidence': confidence,
            'has_injury_signs': has_injury_signs,
            'red_percentage': red_percentage
        }
    
    def analyze_image(self, image_path):
        """Complete accident analysis"""
        # Object detection
        objects = self.detect_objects(image_path)
        
        # Scene classification
        scene = self.classify_scene(image_path, objects)
        
        # Count vehicles and people
        vehicle_count = sum(1 for obj in objects if obj['class'] in self.vehicle_classes)
        person_detected = any(obj['class'] == 'person' for obj in objects)
        person_count = sum(1 for obj in objects if obj['class'] == 'person')
        
        # Determine if emergency
        is_emergency = False
        emergency_type = None
        severity = "minor"
        
        # Enhanced emergency detection logic
        if scene['has_injury_signs'] and person_detected:
            is_emergency = True
            emergency_type = 'injury_accident'
            severity = 'critical'
        elif 'injuries' in scene['scenario'] or 'injured' in scene['scenario']:
            is_emergency = True
            emergency_type = 'injury_accident'
            severity = 'critical'
        elif person_detected and vehicle_count > 0:
            is_emergency = True
            emergency_type = 'road_accident'
            severity = 'major'
        elif vehicle_count >= 2:
            is_emergency = True
            emergency_type = 'road_accident'
            severity = 'major'
        elif person_detected and scene['confidence'] >= 0.5:
            is_emergency = True
            emergency_type = 'person_emergency'
            severity = 'major'
        elif scene['confidence'] >= 0.6:
            is_emergency = True
            emergency_type = 'potential_accident'
            severity = 'minor'
        
        # Create annotated image
        annotated_image = self.create_annotated_image(image_path, objects)
        
        # Add debug information
        print(f"Debug - Objects detected: {[obj['class'] for obj in objects]}")
        print(f"Debug - Person count: {person_count}, Vehicle count: {vehicle_count}")
        print(f"Debug - Injury signs: {scene['has_injury_signs']}, Red %: {scene['red_percentage']:.2f}")
        print(f"Debug - Scenario: {scene['scenario']}")
        print(f"Debug - Is Emergency: {is_emergency}, Type: {emergency_type}, Severity: {severity}")
        
        return {
            'is_emergency': is_emergency,
            'emergency_type': emergency_type,
            'severity': severity,
            'objects_detected': objects,
            'scene_classification': scene,
            'vehicle_count': vehicle_count,
            'person_detected': person_detected,
            'person_count': person_count,
            'annotated_image': annotated_image,
            'confidence': scene['confidence']
        }
    
    def create_annotated_image(self, image_path, detections):
        """Create image with bounding boxes"""
        image = cv2.imread(image_path)
        
        # Add emergency overlay if needed
        overlay = image.copy()
        
        for detection in detections:
            bbox = detection['bbox']
            class_name = detection['class']
            confidence = detection['confidence']
            
            # Draw bounding box
            x1, y1, x2, y2 = map(int, bbox)
            
            # Set color based on class
            if class_name == 'person':
                color = (0, 0, 255)  # Red for person
            elif class_name in self.vehicle_classes:
                color = (255, 0, 0)  # Blue for vehicles
            else:
                color = (0, 255, 0)  # Green for others
            
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 3)
            
            # Add label with background
            label = f"{class_name} ({confidence:.2f})"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            thickness = 2
            
            # Get text size
            (text_width, text_height), _ = cv2.getTextSize(label, font, font_scale, thickness)
            
            # Draw background rectangle
            cv2.rectangle(image, (x1, y1-text_height-10), (x1+text_width+10, y1), color, -1)
            
            # Draw text
            cv2.putText(image, label, (x1+5, y1-5), font, font_scale, (255, 255, 255), thickness)
        
        return image