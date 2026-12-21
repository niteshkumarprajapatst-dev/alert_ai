"""
Response Generator Module
Generates emergency responses and first aid instructions
"""

import json
import os
from datetime import datetime

class ResponseGenerator:
    def __init__(self):
        """Initialize response generator"""
        self.emergency_protocols = self._load_emergency_protocols()
        
    def _load_emergency_protocols(self):
        """Load emergency protocols"""
        protocols = {
            'road_accident': {
                'critical': {
                    'immediate_actions': [
                        "🚨 Call emergency services immediately (911/112)",
                        "⚠️ Do not move injured persons unless in immediate danger",
                        "🚗 Turn on hazard lights and set up warning triangles",
                        "✋ Stop any bleeding by applying direct pressure",
                        "🧊 Keep injured persons warm and calm"
                    ],
                    'first_aid': [
                        "Check for breathing and pulse",
                        "If no breathing, start CPR if trained",
                        "Apply pressure to bleeding wounds with clean cloth",
                        "Do not remove embedded objects",
                        "Support any broken bones without moving them"
                    ],
                    'safety': [
                        "Move to a safe location away from traffic",
                        "Watch for leaking fuel or fire hazards",
                        "Do not smoke or use open flames",
                        "Keep bystanders at safe distance"
                    ]
                },
                'major': {
                    'immediate_actions': [
                        "📞 Call emergency services (911/112)",
                        "🚨 Turn on hazard lights",
                        "📍 Note exact location for responders",
                        "✅ Check on all involved persons",
                        "📸 Document the scene if safe"
                    ],
                    'first_aid': [
                        "Help anyone out of immediate danger",
                        "Check for injuries",
                        "Keep injured persons still",
                        "Monitor breathing and consciousness"
                    ],
                    'safety': [
                        "Set up warning triangles 50-100m away",
                        "Move vehicles off road if possible",
                        "Exchange information with other drivers"
                    ]
                },
                'minor': {
                    'immediate_actions': [
                        "🚗 Move vehicles to safe location",
                        "📞 Call police if required",
                        "📸 Take photos of damage",
                        "📝 Exchange insurance information",
                        "✅ Check for injuries"
                    ],
                    'first_aid': [
                        "Check for any minor injuries",
                        "Apply basic first aid if needed"
                    ],
                    'safety': [
                        "Stay calm and courteous",
                        "Do not admit fault",
                        "Get witness contact information"
                    ]
                }
            },
            'fire': {
                'critical': {
                    'immediate_actions': [
                        "🚨 EVACUATE IMMEDIATELY",
                        "📞 Call fire department (911/112)",
                        "🚪 Close doors behind you to slow fire spread",
                        "🏃 Use stairs, NEVER elevators",
                        "📢 Alert others as you evacuate"
                    ],
                    'safety': [
                        "Stay low if smoke present",
                        "Feel doors before opening",
                        "Do not return for belongings",
                        "Go to designated meeting point",
                        "Do not re-enter building"
                    ],
                    'if_trapped': [
                        "Close doors between you and fire",
                        "Seal door gaps with wet towels",
                        "Call 911 and give exact location",
                        "Signal from window with bright cloth",
                        "Stay near window for fresh air"
                    ]
                },
                'major': {
                    'immediate_actions': [
                        "🔥 Evacuate the area",
                        "📞 Call fire department",
                        "💨 Stay clear of smoke",
                        "🚨 Activate fire alarm if available",
                        "👥 Help others evacuate safely"
                    ],
                    'safety': [
                        "Know your evacuation routes",
                        "Check doors for heat before opening",
                        "Keep low in smoke",
                        "Meet at safe distance from building"
                    ]
                },
                'minor': {
                    'immediate_actions': [
                        "🧯 Use fire extinguisher if trained",
                        "📞 Call fire department for any fire",
                        "🚪 Evacuate if fire grows",
                        "💨 Ventilate area after extinguishing"
                    ],
                    'safety': [
                        "Only fight small, contained fires",
                        "Always have exit route",
                        "Never turn back on fire"
                    ]
                }
            }
        }
        
        return protocols
    
    def generate_response(self, emergency_type, severity, location_data, detected_objects):
        """Generate comprehensive emergency response"""
        
        response = {
            'timestamp': datetime.now().isoformat(),
            'emergency_type': emergency_type,
            'severity': severity,
            'immediate_actions': [],
            'first_aid_instructions': [],
            'safety_protocols': [],
            'emergency_contacts': {},
            'nearby_services': {},
            'estimated_response_time': self._estimate_response_time(severity),
            'additional_info': []
        }
        
        # Get protocols based on emergency type and severity
        if emergency_type in self.emergency_protocols:
            if severity in self.emergency_protocols[emergency_type]:
                protocols = self.emergency_protocols[emergency_type][severity]
                
                response['immediate_actions'] = protocols.get('immediate_actions', [])
                response['first_aid_instructions'] = protocols.get('first_aid', [])
                response['safety_protocols'] = protocols.get('safety', [])
                
                # Add special instructions
                if emergency_type == 'fire' and severity == 'critical':
                    response['additional_info'] = protocols.get('if_trapped', [])
        
        # Add location-based information
        if location_data:
            # Emergency contacts
            if location_data.get('emergency_numbers'):
                response['emergency_contacts'] = location_data['emergency_numbers']
            
            # Nearby services
            if location_data.get('emergency_services'):
                response['nearby_services'] = location_data['emergency_services']
        
        # Add context-specific advice based on detections
        response['context_advice'] = self._generate_context_advice(
            emergency_type, severity, detected_objects
        )
        
        return response
    
    def _estimate_response_time(self, severity):
        """Estimate emergency response time based on severity"""
        estimates = {
            'critical': '5-10 minutes',
            'major': '10-15 minutes',
            'minor': '15-30 minutes'
        }
        return estimates.get(severity, '15-20 minutes')
    
    def _generate_context_advice(self, emergency_type, severity, detected_objects):
        """Generate context-specific advice based on what was detected"""
        advice = []
        
        if emergency_type == 'road_accident':
            # Count vehicles and people
            vehicle_count = sum(1 for obj in detected_objects 
                               if obj['class'] in ['car', 'truck', 'bus', 'motorcycle'])
            person_count = sum(1 for obj in detected_objects 
                              if obj['class'] == 'person')
            
            if vehicle_count > 2:
                advice.append("⚠️ Multiple vehicles involved - expect traffic backup")
                advice.append("🚗 Emergency vehicles will need clear path")
            
            if person_count > 0:
                advice.append(f"👥 {person_count} person(s) visible - check each for injuries")
                advice.append("🏥 Be ready to provide person count to emergency services")
        
        elif emergency_type == 'fire':
            # Check for vehicles near fire
            vehicles_near = any(obj['class'] in ['car', 'truck'] for obj in detected_objects)
            
            if vehicles_near:
                advice.append("🚗 Vehicles near fire - risk of explosion")
                advice.append("📏 Maintain safe distance (minimum 100 feet)")
        
        return advice
    
    def get_quick_actions(self, emergency_type, severity):
        """Get quick action buttons for UI"""
        actions = []
        
        # Emergency call button
        actions.append({
            'label': '📞 Call 911',
            'action': 'call_emergency',
            'priority': 1,
            'color': 'red'
        })
        
        if emergency_type == 'road_accident':
            actions.extend([
                {
                    'label': '🏥 Find Hospital',
                    'action': 'find_hospital',
                    'priority': 2,
                    'color': 'orange'
                },
                {
                    'label': '📸 Document Scene',
                    'action': 'take_photos',
                    'priority': 3,
                    'color': 'blue'
                }
            ])
        elif emergency_type == 'fire':
            actions.extend([
                {
                    'label': '🚨 Evacuate',
                    'action': 'evacuate',
                    'priority': 2,
                    'color': 'red'
                },
                {
                    'label': '🧯 Fire Safety',
                    'action': 'fire_safety',
                    'priority': 3,
                    'color': 'orange'
                }
            ])
        
        return sorted(actions, key=lambda x: x['priority'])