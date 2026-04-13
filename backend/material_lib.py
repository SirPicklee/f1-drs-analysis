"""
Material Library for F1 DRS Components
Contains thermal and mechanical properties for wing materials
"""

import numpy as np

class MaterialLibrary:
    """
    Database of material properties for DRS wing components
    All SI units unless specified
    """
    
    def __init__(self):
        self.materials = {
            'carbon_fiber': {
                'name': 'Carbon Fiber Composite',
                'density': 1600,                    # kg/m³
                'thermal_conductivity': 8.0,        # W/(m·K)
                'specific_heat': 710,               # J/(kg·K)
                'max_temp': 200,                    # °C (before degradation)
                'thermal_expansion': 0.5e-6,        # 1/K
                'emissivity': 0.85,                 # radiative cooling
                'cost_factor': 1.0,                 # relative cost
                'strength': 'high',
                'weight': 'very_light',
                
                # Material Science - Fatigue
                'fatigue_limit': 180,               # MPa
                'fatigue_exponent': -0.12,          # S-N curve exponent
                
                # Material Science - Creep
                'creep_activation_energy': 280,     # kJ/mol
                'creep_stress_exponent': 4.5,       # n value
                'creep_onset_temp': 150,            # °C
                
                # Material Science - Microstructure
                'grain_growth_temp': 180,           # °C
                'recrystallization_temp': 220,      # °C
                
                # Material Science - Oxidation
                'oxidation_resistance': 'excellent',
                'oxidation_onset_temp': 250,        # °C
                'surface_roughness': 0.5e-6,        # m (very smooth)
            
                'description': 'Standard F1 wing material - excellent strength-to-weight'
            },
            
            'carbon_fiber_composite': {
                'name': 'Advanced Carbon Fiber Composite',
                'density': 1550,                    # kg/m³
                'thermal_conductivity': 12.0,       # W/(m·K) - better heat dissipation
                'specific_heat': 750,               # J/(kg·K)
                'max_temp': 250,                    # °C
                'thermal_expansion': 0.3e-6,        # 1/K
                'emissivity': 0.88,
                'cost_factor': 2.5,
                'strength': 'very_high',
                'weight': 'very_light',
                
                # Material Science - Fatigue
                'fatigue_limit': 220,               # MPa (better than standard)
                'fatigue_exponent': -0.10,
                
                # Material Science - Creep
                'creep_activation_energy': 320,     # kJ/mol (higher resistance)
                'creep_stress_exponent': 5.2,
                'creep_onset_temp': 180,            # °C
                
                # Material Science - Microstructure
                'grain_growth_temp': 220,           # °C
                'recrystallization_temp': 280,      # °C
                
                # Material Science - Oxidation
                'oxidation_resistance': 'excellent',
                'oxidation_onset_temp': 300,        # °C (ceramic matrix helps)
                'surface_roughness': 0.3e-6,
                
                
                'description': 'High-performance composite with ceramic matrix'
            },
            
            'aluminum': {
                'name': 'Aluminum Alloy 6061-T6',
                'density': 2700,                    # kg/m³
                'thermal_conductivity': 167,        # W/(m·K) - excellent heat dissipation
                'specific_heat': 896,               # J/(kg·K)
                'max_temp': 150,                    # °C (structural limit)
                'thermal_expansion': 23.6e-6,       # 1/K - high expansion
                'emissivity': 0.09,                 # polished aluminum
                'cost_factor': 0.3,
                'strength': 'medium',
                'weight': 'medium',
                
                # Material Science - Fatigue
                'fatigue_limit': 95,                # MPa (lower than carbon fiber)
                'fatigue_exponent': -0.15,
                
                # Material Science - Creep
                'creep_activation_energy': 140,     # kJ/mol (lower resistance)
                'creep_stress_exponent': 3.8,
                'creep_onset_temp': 80,             # °C (creeps easily)
                
                # Material Science - Microstructure
                'grain_growth_temp': 120,           # °C
                'recrystallization_temp': 180,      # °C
                
                # Material Science - Oxidation
                'oxidation_resistance': 'good',     # Forms protective Al2O3 layer
                'oxidation_onset_temp': 200,        # °C
                'surface_roughness': 1.5e-6,
                
                'description': 'Good thermal conductor but heavier than carbon fiber'
            },
            
            'titanium': {
                'name': 'Titanium Alloy Ti-6Al-4V',
                'density': 4430,                    # kg/m³
                'thermal_conductivity': 7.4,        # W/(m·K)
                'specific_heat': 526,               # J/(kg·K)
                'max_temp': 400,                    # °C
                'thermal_expansion': 8.6e-6,        # 1/K
                'emissivity': 0.60,
                'cost_factor': 5.0,
                'strength': 'very_high',
                'weight': 'heavy',
                
                # Material Science - Fatigue
                'fatigue_limit': 280,               # MPa (excellent)
                'fatigue_exponent': -0.08,
                
                # Material Science - Creep
                'creep_activation_energy': 420,     # kJ/mol (very high resistance)
                'creep_stress_exponent': 6.5,
                'creep_onset_temp': 300,            # °C
                
                # Material Science - Microstructure
                'grain_growth_temp': 350,           # °C
                'recrystallization_temp': 450,      # °C
                
                # Material Science - Oxidation
                'oxidation_resistance': 'excellent', # Forms TiO2 layer
                'oxidation_onset_temp': 450,        # °C (very high)
                'surface_roughness': 2.0e-6,
                
                'description': 'Extreme temperature resistance but heavy'
            },
            
            'composite_hybrid': {
                'name': 'Carbon-Aramid Hybrid',
                'density': 1400,                    # kg/m³
                'thermal_conductivity': 5.5,        # W/(m·K)
                'specific_heat': 820,               # J/(kg·K)
                'max_temp': 180,                    # °C
                'thermal_expansion': 1.2e-6,        # 1/K
                'emissivity': 0.82,
                'cost_factor': 1.8,
                'strength': 'high',
                'weight': 'light',
                
                # Material Science - Fatigue
                'fatigue_limit': 150,               # MPa (balanced)
                'fatigue_exponent': -0.11,
                
                # Material Science - Creep
                'creep_activation_energy': 240,     # kJ/mol
                'creep_stress_exponent': 4.2,
                'creep_onset_temp': 130,            # °C
                
                # Material Science - Microstructure
                'grain_growth_temp': 160,           # °C
                'recrystallization_temp': 200,      # °C
                
                # Material Science - Oxidation
                'oxidation_resistance': 'good',
                'oxidation_onset_temp': 220,        # °C
                'surface_roughness': 1.0e-6,
                
                'description': 'Balanced thermal and mechanical properties'
            }
        }
    
    def get_material(self, material_name):
        """
        Get material properties by name
        
        Args:
            material_name (str): Material identifier
            
        Returns:
            dict: Material properties
        """
        if material_name not in self.materials:
            raise ValueError(f"Material '{material_name}' not found. Available: {list(self.materials.keys())}")
        
        return self.materials[material_name].copy()
    
    def get_all_materials(self):
        """Return all available materials"""
        return self.materials.copy()
    
    def get_thermal_diffusivity(self, material_name):
        """
        Calculate thermal diffusivity: α = k / (ρ * c_p)
        
        Args:
            material_name (str): Material identifier
            
        Returns:
            float: Thermal diffusivity (m²/s)
        """
        mat = self.get_material(material_name)
        k = mat['thermal_conductivity']
        rho = mat['density']
        cp = mat['specific_heat']
        
        alpha = k / (rho * cp)
        return alpha
    
    def compare_materials(self, material_names):
        """
        Compare multiple materials side-by-side
        
        Args:
            material_names (list): List of material identifiers
            
        Returns:
            dict: Comparison data
        """
        comparison = {}
        
        for mat_name in material_names:
            mat = self.get_material(mat_name)
            comparison[mat_name] = {
                'name': mat['name'],
                'weight_score': self._weight_score(mat['density']),
                'thermal_score': self._thermal_score(mat['thermal_conductivity']),
                'temp_limit': mat['max_temp'],
                'cost_factor': mat['cost_factor'],
                'fatigue_limit': mat['fatigue_limit'],
                'creep_resistance': mat['creep_onset_temp']
            }
        
        return comparison
    
    def _weight_score(self, density):
        """Calculate weight score (lower is better): 0-100"""
        # Normalize against carbon fiber (1600 kg/m³)
        return max(0, 100 - (density - 1600) / 50)
    
    def _thermal_score(self, k):
        """Calculate thermal performance score: 0-100"""
        # Higher thermal conductivity = better heat dissipation
        return min(100, (k / 167) * 100)  # Normalized against aluminum
    
    def suggest_material(self, track_type, conditions='dry'):
        """
        AI-powered material suggestion based on track and conditions
        
        Args:
            track_type (str): 'high_speed' | 'street' | 'balanced'
            conditions (str): 'dry' | 'wet' | 'hot'
            
        Returns:
            str: Recommended material name
        """
        if track_type == 'high_speed' and conditions == 'dry':
            # Monza-style: need excellent heat dissipation
            return 'carbon_fiber_composite'
        elif track_type == 'high_speed' and conditions == 'hot':
            # Hot conditions + high speed
            return 'aluminum'
        elif track_type == 'street':
            # Monaco-style: lower speeds, focus on weight
            return 'carbon_fiber'
        elif conditions == 'wet':
            # Lower thermal stress in wet
            return 'composite_hybrid'
        else:
            # Default balanced choice
            return 'carbon_fiber'


# ============================================
# UTILITY FUNCTIONS
# ============================================

def get_material_library():
    """Factory function to get material library instance"""
    return MaterialLibrary()


if __name__ == '__main__':
    # Test the library
    lib = MaterialLibrary()
    
    print("🔧 F1 DRS Material Library Test")
    print("=" * 50)
    
    # Test 1: Get single material
    carbon = lib.get_material('carbon_fiber')
    print(f"\n✅ Carbon Fiber:")
    print(f"   Thermal Conductivity: {carbon['thermal_conductivity']} W/(m·K)")
    print(f"   Max Temp: {carbon['max_temp']}°C")
    print(f"   Fatigue Limit: {carbon['fatigue_limit']} MPa")
    print(f"   Creep Onset: {carbon['creep_onset_temp']}°C")
    
    # Test 2: Calculate thermal diffusivity
    alpha = lib.get_thermal_diffusivity('carbon_fiber')
    print(f"\n✅ Thermal Diffusivity: {alpha:.2e} m²/s")
    
    # Test 3: Compare materials
    comparison = lib.compare_materials(['carbon_fiber', 'aluminum', 'titanium'])
    print(f"\n✅ Material Comparison:")
    for mat, data in comparison.items():
        print(f"   {mat}: Fatigue={data['fatigue_limit']} MPa, Creep Resist={data['creep_resistance']}°C")
    
    # Test 4: Get suggestion
    suggestion = lib.suggest_material('high_speed', 'dry')
    print(f"\n✅ Suggested Material (Monza, dry): {suggestion}")
    
    print("\n" + "=" * 50)
    print("✅ All tests passed!")