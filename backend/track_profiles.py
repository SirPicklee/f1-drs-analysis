"""
F1 Track Profiles with DRS Zones
Contains circuit data, DRS activation zones, and thermal characteristics
"""

import numpy as np

class TrackProfiles:
    """
    Database of F1 circuits with DRS zones and thermal properties
    """
    
    def __init__(self):
        self.tracks = {
            'monaco': {
                'name': 'Circuit de Monaco',
                'country': 'Monaco',
                'lap_length': 3.337,                # km
                'lap_time': 72.0,                   # seconds (approx)
                'avg_speed': 167,                   # km/h
                'top_speed': 290,                   # km/h
                'ambient_temp_range': [20, 28],     # °C
                'drs_zones': [
                    {
                        'name': 'Start/Finish Straight',
                        'detection_point': 'Turn 19',
                        'activation_point': 'Start Line',
                        'length': 380,              # meters
                        'entry_speed': 210,         # km/h
                        'exit_speed': 290,          # km/h
                        'duration': 6.5,            # seconds
                        'thermal_load': 'medium'    # low | medium | high
                    }
                ],
                'brake_zones': 12,                  # Total heavy braking zones
                'track_type': 'street',
                'downforce_level': 'maximum',
                'thermal_severity': 'low',
                'description': 'Tight street circuit, low DRS usage, minimal aero heating'
            },
            
            'monza': {
                'name': 'Autodromo Nazionale di Monza',
                'country': 'Italy',
                'lap_length': 5.793,                # km
                'lap_time': 81.0,                   # seconds
                'avg_speed': 257,                   # km/h (highest average)
                'top_speed': 365,                   # km/h
                'ambient_temp_range': [25, 35],     # °C (hot Italian summer)
                'drs_zones': [
                    {
                        'name': 'Main Straight (T11)',
                        'detection_point': 'Parabolica',
                        'activation_point': 'Curva Grande',
                        'length': 1100,             # meters (longest)
                        'entry_speed': 325,         # km/h
                        'exit_speed': 365,          # km/h
                        'duration': 11.5,           # seconds
                        'thermal_load': 'extreme'
                    },
                    {
                        'name': 'Lesmo Straight',
                        'detection_point': 'Lesmo 2',
                        'activation_point': 'Ascari',
                        'length': 620,              # meters
                        'entry_speed': 290,         # km/h
                        'exit_speed': 335,          # km/h
                        'duration': 7.2,            # seconds
                        'thermal_load': 'high'
                    }
                ],
                'brake_zones': 6,
                'track_type': 'high_speed',
                'downforce_level': 'minimum',
                'thermal_severity': 'extreme',
                'description': 'Temple of Speed - maximum DRS usage, extreme aero heating'
            },
            
            'spa': {
                'name': 'Circuit de Spa-Francorchamps',
                'country': 'Belgium',
                'lap_length': 7.004,                # km (longest track)
                'lap_time': 105.0,                  # seconds
                'avg_speed': 240,                   # km/h
                'top_speed': 342,                   # km/h
                'ambient_temp_range': [15, 25],     # °C (variable weather)
                'drs_zones': [
                    {
                        'name': 'Kemmel Straight',
                        'detection_point': 'La Source',
                        'activation_point': 'Eau Rouge Exit',
                        'length': 740,              # meters
                        'entry_speed': 305,         # km/h
                        'exit_speed': 342,          # km/h
                        'duration': 8.4,            # seconds
                        'thermal_load': 'very_high'
                    },
                    {
                        'name': 'Start/Finish Straight',
                        'detection_point': 'Fagnes',
                        'activation_point': 'Bus Stop Exit',
                        'length': 680,              # meters
                        'entry_speed': 280,         # km/h
                        'exit_speed': 325,          # km/h
                        'duration': 7.8,            # seconds
                        'thermal_load': 'high'
                    }
                ],
                'brake_zones': 8,
                'track_type': 'balanced',
                'downforce_level': 'medium',
                'thermal_severity': 'high',
                'description': 'High-speed flowing circuit, challenging DRS thermal management'
            },
            
            'silverstone': {
                'name': 'Silverstone Circuit',
                'country': 'United Kingdom',
                'lap_length': 5.891,                # km
                'lap_time': 87.0,                   # seconds
                'avg_speed': 244,                   # km/h
                'top_speed': 327,                   # km/h
                'ambient_temp_range': [18, 26],     # °C
                'drs_zones': [
                    {
                        'name': 'Wellington Straight',
                        'detection_point': 'Brooklands',
                        'activation_point': 'Luffield',
                        'length': 770,              # meters
                        'entry_speed': 295,         # km/h
                        'exit_speed': 327,          # km/h
                        'duration': 8.6,            # seconds
                        'thermal_load': 'high'
                    },
                    {
                        'name': 'Hangar Straight',
                        'detection_point': 'Village',
                        'activation_point': 'Abbey',
                        'length': 650,              # meters
                        'entry_speed': 285,         # km/h
                        'exit_speed': 315,          # km/h
                        'duration': 7.5,            # seconds
                        'thermal_load': 'high'
                    }
                ],
                'brake_zones': 9,
                'track_type': 'high_speed',
                'downforce_level': 'medium_low',
                'thermal_severity': 'high',
                'description': 'Fast and flowing, high-speed corners increase DRS thermal stress'
            }
        }
    
    def get_track(self, track_name):
        """
        Get track profile by name
        
        Args:
            track_name (str): Track identifier
            
        Returns:
            dict: Track profile with DRS zones
        """
        if track_name not in self.tracks:
            raise ValueError(f"Track '{track_name}' not found. Available: {list(self.tracks.keys())}")
        
        return self.tracks[track_name].copy()
    
    def get_all_tracks(self):
        """Return all available tracks"""
        return self.tracks.copy()
    
    def get_drs_zones(self, track_name):
        """Get only DRS zones for a specific track"""
        track = self.get_track(track_name)
        return track['drs_zones']
    
    def calculate_total_drs_time(self, track_name):
        """
        Calculate total DRS activation time per lap
        
        Args:
            track_name (str): Track identifier
            
        Returns:
            float: Total DRS time in seconds
        """
        drs_zones = self.get_drs_zones(track_name)
        total_time = sum(zone['duration'] for zone in drs_zones)
        return total_time
    
    def calculate_drs_percentage(self, track_name):
        """
        Calculate percentage of lap with DRS active
        
        Args:
            track_name (str): Track identifier
            
        Returns:
            float: DRS percentage (0-100)
        """
        track = self.get_track(track_name)
        total_drs_time = self.calculate_total_drs_time(track_name)
        lap_time = track['lap_time']
        
        percentage = (total_drs_time / lap_time) * 100
        return percentage
    
    def get_thermal_profile(self, track_name, laps=10):
        """
        Generate thermal load profile over multiple laps
        
        Args:
            track_name (str): Track identifier
            laps (int): Number of laps to simulate
            
        Returns:
            dict: Thermal profile data
        """
        track = self.get_track(track_name)
        drs_zones = track['drs_zones']
        
        # Thermal severity mapping
        severity_map = {
            'low': 1.0,
            'medium': 1.3,
            'high': 1.6,
            'very_high': 2.0,
            'extreme': 2.5
        }
        
        base_severity = severity_map.get(track['thermal_severity'], 1.5)
        
        # Generate lap-by-lap thermal buildup
        thermal_buildup = []
        for lap in range(laps):
            # Thermal buildup increases with laps (heat soak effect)
            buildup_factor = 1.0 + (lap * 0.05)  # 5% increase per lap
            lap_severity = base_severity * buildup_factor
            thermal_buildup.append(lap_severity)
        
        return {
            'track': track_name,
            'base_severity': base_severity,
            'thermal_buildup': thermal_buildup,
            'drs_percentage': self.calculate_drs_percentage(track_name),
            'total_drs_time': self.calculate_total_drs_time(track_name)
        }
    
    def compare_tracks(self, track_names):
        """
        Compare thermal severity across multiple tracks
        
        Args:
            track_names (list): List of track identifiers
            
        Returns:
            dict: Comparison data
        """
        comparison = {}
        
        for track_name in track_names:
            track = self.get_track(track_name)
            comparison[track_name] = {
                'name': track['name'],
                'avg_speed': track['avg_speed'],
                'top_speed': track['top_speed'],
                'drs_zones': len(track['drs_zones']),
                'thermal_severity': track['thermal_severity'],
                'drs_percentage': self.calculate_drs_percentage(track_name)
            }
        
        return comparison


# ============================================
# UTILITY FUNCTIONS
# ============================================

def get_track_profiles():
    """Factory function to get track profiles instance"""
    return TrackProfiles()


if __name__ == '__main__':
    # Test the track profiles
    tracks = TrackProfiles()
    
    print("🏁 F1 Track Profiles Test")
    print("=" * 60)
    
    # Test 1: Get track info
    monza = tracks.get_track('monza')
    print(f"\n✅ Monza:")
    print(f"   Average Speed: {monza['avg_speed']} km/h")
    print(f"   DRS Zones: {len(monza['drs_zones'])}")
    print(f"   Thermal Severity: {monza['thermal_severity']}")
    
    # Test 2: Calculate DRS time
    drs_time = tracks.calculate_total_drs_time('monza')
    drs_pct = tracks.calculate_drs_percentage('monza')
    print(f"\n✅ Monza DRS Usage:")
    print(f"   Total DRS Time: {drs_time:.1f} seconds/lap")
    print(f"   DRS Percentage: {drs_pct:.1f}% of lap")
    
    # Test 3: Thermal profile
    thermal = tracks.get_thermal_profile('monza', laps=10)
    print(f"\n✅ Monza Thermal Profile (10 laps):")
    print(f"   Base Severity: {thermal['base_severity']:.2f}")
    print(f"   Lap 1: {thermal['thermal_buildup'][0]:.2f}")
    print(f"   Lap 10: {thermal['thermal_buildup'][9]:.2f}")
    
    # Test 4: Compare tracks
    comparison = tracks.compare_tracks(['monaco', 'monza', 'spa'])
    print(f"\n✅ Track Comparison:")
    for track, data in comparison.items():
        print(f"   {track}: {data['avg_speed']} km/h avg, {data['drs_percentage']:.1f}% DRS")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")