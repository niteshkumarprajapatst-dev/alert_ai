"""
Location Service Module
Handles GPS extraction and emergency service finding
"""

import os
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import requests
import json

class LocationService:
    def __init__(self):
        """Initialize location services"""
        self.geolocator = Nominatim(user_agent="alertai_v1.0")
        
    def extract_gps_from_image(self, image_path):
        """Extract GPS coordinates from image EXIF data"""
        try:
            image = Image.open(image_path)
            exifdata = image.getexif()
            
            if not exifdata:
                return None
            
            # Extract GPS info
            for tag_id, value in exifdata.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag == "GPSInfo":
                    gps_data = {}
                    for gps_tag_id, gps_value in value.items():
                        gps_tag = GPSTAGS.get(gps_tag_id, gps_tag_id)
                        gps_data[gps_tag] = gps_value
                    
                    # Convert GPS coordinates
                    lat = self._convert_to_degrees(gps_data.get('GPSLatitude', []))
                    lon = self._convert_to_degrees(gps_data.get('GPSLongitude', []))
                    
                    if lat and lon:
                        # Check hemisphere
                        if gps_data.get('GPSLatitudeRef') == 'S':
                            lat = -lat
                        if gps_data.get('GPSLongitudeRef') == 'W':
                            lon = -lon
                        
                        return {'latitude': lat, 'longitude': lon}
            
            return None
            
        except Exception as e:
            print(f"Error extracting GPS: {e}")
            return None
    
    def _convert_to_degrees(self, value):
        """Convert GPS coordinates to degrees"""
        if not value:
            return None
        
        d = float(value[0])
        m = float(value[1])
        s = float(value[2])
        
        return d + (m / 60.0) + (s / 3600.0)
    
    def get_address_from_coords(self, lat, lon):
        """Get address from coordinates using Nominatim"""
        try:
            location = self.geolocator.reverse(f"{lat}, {lon}", language='en')
            
            if location:
                address = location.address
                
                # Extract components
                raw = location.raw.get('address', {})
                
                return {
                    'full_address': address,
                    'road': raw.get('road', ''),
                    'suburb': raw.get('suburb', ''),
                    'city': raw.get('city', raw.get('town', '')),
                    'state': raw.get('state', ''),
                    'country': raw.get('country', ''),
                    'postcode': raw.get('postcode', '')
                }
            
            return None
            
        except Exception as e:
            print(f"Error getting address: {e}")
            return None
    
    def find_nearby_hospitals(self, lat, lon, radius=5000):
        """Find nearby hospitals using Overpass API"""
        overpass_url = "http://overpass-api.de/api/interpreter"
        
        # Overpass query for hospitals
        overpass_query = f"""
        [out:json];
        (
          node["amenity"="hospital"](around:{radius},{lat},{lon});
          way["amenity"="hospital"](around:{radius},{lat},{lon});
          relation["amenity"="hospital"](around:{radius},{lat},{lon});
        );
        out center;
        """
        
        try:
            response = requests.get(overpass_url, params={'data': overpass_query})
            data = response.json()
            
            hospitals = []
            for element in data['elements']:
                if 'tags' in element:
                    # Get coordinates
                    if element['type'] == 'node':
                        h_lat = element['lat']
                        h_lon = element['lon']
                    else:
                        h_lat = element.get('center', {}).get('lat')
                        h_lon = element.get('center', {}).get('lon')
                    
                    if h_lat and h_lon:
                        # Calculate distance
                        distance = geodesic((lat, lon), (h_lat, h_lon)).kilometers
                        
                        hospital = {
                            'name': element['tags'].get('name', 'Unknown Hospital'),
                            'lat': h_lat,
                            'lon': h_lon,
                            'distance': round(distance, 2),
                            'phone': element['tags'].get('phone', ''),
                            'emergency': element['tags'].get('emergency', ''),
                            'address': element['tags'].get('addr:full', '')
                        }
                        hospitals.append(hospital)
            
            # Sort by distance
            hospitals.sort(key=lambda x: x['distance'])
            
            return hospitals[:10]  # Return top 10 nearest
            
        except Exception as e:
            print(f"Error finding hospitals: {e}")
            return []
    
    def find_nearby_emergency_services(self, lat, lon, radius=5000):
        """Find all emergency services nearby"""
        services = {
            'hospitals': [],
            'police_stations': [],
            'fire_stations': [],
            'pharmacies': []
        }
        
        # Service queries
        service_queries = {
            'hospitals': '[amenity=hospital]',
            'police_stations': '[amenity=police]',
            'fire_stations': '[amenity=fire_station]',
            'pharmacies': '[amenity=pharmacy]'
        }
        
        overpass_url = "http://overpass-api.de/api/interpreter"
        
        for service_type, query_filter in service_queries.items():
            overpass_query = f"""
            [out:json];
            (
              node{query_filter}(around:{radius},{lat},{lon});
              way{query_filter}(around:{radius},{lat},{lon});
              relation{query_filter}(around:{radius},{lat},{lon});
            );
            out center;
            """
            
            try:
                response = requests.get(overpass_url, params={'data': overpass_query})
                data = response.json()
                
                for element in data['elements']:
                    if 'tags' in element:
                        # Get coordinates
                        if element['type'] == 'node':
                            s_lat = element['lat']
                            s_lon = element['lon']
                        else:
                            s_lat = element.get('center', {}).get('lat')
                            s_lon = element.get('center', {}).get('lon')
                        
                        if s_lat and s_lon:
                            # Calculate distance
                            distance = geodesic((lat, lon), (s_lat, s_lon)).kilometers
                            
                            service = {
                                'name': element['tags'].get('name', f'Unknown {service_type[:-1]}'),
                                'lat': s_lat,
                                'lon': s_lon,
                                'distance': round(distance, 2),
                                'phone': element['tags'].get('phone', ''),
                                'address': self._format_address(element['tags'])
                            }
                            services[service_type].append(service)
                
                # Sort by distance
                services[service_type].sort(key=lambda x: x['distance'])
                services[service_type] = services[service_type][:5]  # Top 5 of each
                
            except Exception as e:
                print(f"Error finding {service_type}: {e}")
        
        return services
    
    def _format_address(self, tags):
        """Format address from OSM tags"""
        addr_parts = []
        
        if 'addr:housenumber' in tags:
            addr_parts.append(tags['addr:housenumber'])
        if 'addr:street' in tags:
            addr_parts.append(tags['addr:street'])
        if 'addr:city' in tags:
            addr_parts.append(tags['addr:city'])
        if 'addr:postcode' in tags:
            addr_parts.append(tags['addr:postcode'])
        
        return ', '.join(addr_parts) if addr_parts else ''
    
    def get_emergency_numbers(self, country_code='US'):
        """Get emergency numbers for a country"""
        # Emergency numbers database
        emergency_numbers = {
            'US': {'police': '911', 'fire': '911', 'ambulance': '911', 'universal': '911'},
            'UK': {'police': '999', 'fire': '999', 'ambulance': '999', 'universal': '112'},
            'IN': {'police': '100', 'fire': '101', 'ambulance': '108', 'universal': '112'},
            'CA': {'police': '911', 'fire': '911', 'ambulance': '911', 'universal': '911'},
            'AU': {'police': '000', 'fire': '000', 'ambulance': '000', 'universal': '000'},
            'DE': {'police': '110', 'fire': '112', 'ambulance': '112', 'universal': '112'},
            'FR': {'police': '17', 'fire': '18', 'ambulance': '15', 'universal': '112'},
            'JP': {'police': '110', 'fire': '119', 'ambulance': '119', 'universal': '119'},
            'CN': {'police': '110', 'fire': '119', 'ambulance': '120', 'universal': '120'},
            'BR': {'police': '190', 'fire': '193', 'ambulance': '192', 'universal': '190'},
        }
        
        # Default to US if country not found
        return emergency_numbers.get(country_code, emergency_numbers['US'])
    
    def process_location(self, image_path, fallback_coords=None):
        """Complete location processing pipeline"""
        result = {
            'gps_coords': None,
            'address': None,
            'emergency_services': None,
            'emergency_numbers': None,
            'location_source': 'unknown'
        }
        
        # Try to extract GPS from image
        gps_coords = self.extract_gps_from_image(image_path)
        
        if gps_coords:
            result['gps_coords'] = gps_coords
            result['location_source'] = 'image_exif'
        elif fallback_coords:
            result['gps_coords'] = fallback_coords
            result['location_source'] = 'user_provided'
        else:
            # Default to a sample location (can be replaced with IP-based location)
            result['gps_coords'] = {'latitude': 40.7128, 'longitude': -74.0060}  # NYC
            result['location_source'] = 'default'
        
        # Get address
        if result['gps_coords']:
            lat = result['gps_coords']['latitude']
            lon = result['gps_coords']['longitude']
            
            # Get address
            result['address'] = self.get_address_from_coords(lat, lon)
            
            # Find emergency services
            result['emergency_services'] = self.find_nearby_emergency_services(lat, lon)
            
            # Get emergency numbers based on country
            country_code = 'US'  # Default
            if result['address'] and result['address'].get('country'):
                # Simple country code mapping
                country_mapping = {
                    'United States': 'US',
                    'United Kingdom': 'UK',
                    'India': 'IN',
                    'Canada': 'CA',
                    'Australia': 'AU',
                    'Germany': 'DE',
                    'France': 'FR',
                    'Japan': 'JP',
                    'China': 'CN',
                    'Brazil': 'BR'
                }
                country = result['address']['country']
                country_code = country_mapping.get(country, 'US')
            
            result['emergency_numbers'] = self.get_emergency_numbers(country_code)
        
        return result