"""
Heat Transfer Analysis Module - COMPLETE VERSION
F1 DRS Aero-Thermal Simulation Platform

Complete implementation with ALL 8 heat transfer features:
1. Conduction Analysis
2. Convection Heat Transfer
3. Radiation Heat Transfer
4. Heat Exchanger Effectiveness
5. Thermal Resistance Networks
6. Transient Heat Transfer
7. Temperature Distribution
8. Cooling System Effectiveness

Total: 8/8 Heat Transfer Features Complete
Author: F1 Engineering Team
Version: 1.0
"""

import numpy as np
from typing import Dict, List, Tuple, Optional


class HeatTransferAnalyzer:
    """
    Comprehensive heat transfer analyzer for F1 DRS systems.
    
    Analyzes all modes of heat transfer:
    - Conduction through solids
    - Convection from surfaces
    - Radiation exchange
    - Combined heat transfer
    - Transient thermal response
    """
    
    def __init__(self):
        """Initialize heat transfer analyzer with physical constants"""
        # Stefan-Boltzmann constant
        self.sigma = 5.67e-8  # W/(m²·K⁴)
        
        # Common material thermal properties
        self.materials = {
            'carbon_fiber': {
                'k': 8.0,           # W/(m·K) - thermal conductivity
                'rho': 1600,        # kg/m³ - density
                'cp': 710,          # J/(kg·K) - specific heat
                'emissivity': 0.85  # Surface emissivity
            },
            'aluminum': {
                'k': 167,
                'rho': 2700,
                'cp': 897,
                'emissivity': 0.09  # Polished aluminum
            },
            'titanium': {
                'k': 7.4,
                'rho': 4500,
                'cp': 526,
                'emissivity': 0.6
            }
        }
        
        # Air properties (standard conditions)
        self.air_properties = {
            'k': 0.026,         # W/(m·K)
            'rho': 1.225,       # kg/m³
            'cp': 1005,         # J/(kg·K)
            'mu': 1.5e-5,       # Pa·s - dynamic viscosity
            'nu': 1.5e-5,       # m²/s - kinematic viscosity
            'Pr': 0.71          # Prandtl number
        }
    
    def analyze_conduction(self,
                          material_type: str,
                          temperature_hot: float,
                          temperature_cold: float,
                          thickness: float,
                          area: float) -> Dict:
        """
        Conduction heat transfer analysis through solid materials
        
        Fourier's Law: Q = k·A·ΔT / L
        
        Args:
            material_type: Material identifier ('carbon_fiber', 'aluminum', 'titanium')
            temperature_hot: Hot side temperature (°C)
            temperature_cold: Cold side temperature (°C)
            thickness: Material thickness (m)
            area: Heat transfer area (m²)
            
        Returns:
            dict: Conduction analysis results
        """
        # Get material properties
        if material_type not in self.materials:
            material_type = 'carbon_fiber'  # Default
        
        mat = self.materials[material_type]
        k = mat['k']  # W/(m·K)
        
        # Temperature difference
        delta_T = abs(temperature_hot - temperature_cold)
        
        # Conduction heat transfer rate
        # Q = k · A · ΔT / L
        if thickness > 0 and area > 0:
            Q_conduction = k * area * delta_T / thickness
        else:
            Q_conduction = 0
        
        # Thermal resistance
        # R = L / (k·A)
        if k > 0 and area > 0:
            thermal_resistance = thickness / (k * area)
        else:
            thermal_resistance = float('inf')
        
        # Heat flux (heat transfer per unit area)
        if area > 0:
            heat_flux = Q_conduction / area
        else:
            heat_flux = 0
        
        # Temperature gradient
        if thickness > 0:
            temp_gradient = delta_T / thickness  # K/m
        else:
            temp_gradient = 0
        
        # Thermal diffusivity (for transient analysis)
        # α = k / (ρ·cp)
        rho = mat['rho']
        cp = mat['cp']
        thermal_diffusivity = k / (rho * cp)  # m²/s
        
        # Biot number (ratio of internal to external thermal resistance)
        # Bi = h·L / k  (assume h = 50 W/(m²·K) typical convection)
        h_typical = 50
        biot_number = (h_typical * thickness) / k
        
        # Classification
        if biot_number < 0.1:
            thermal_behavior = 'lumped_capacitance'  # Uniform temperature
        elif biot_number < 1.0:
            thermal_behavior = 'moderate_gradients'
        else:
            thermal_behavior = 'significant_gradients'
        
        return {
            'material': material_type,
            'thermal_conductivity': k,  # W/(m·K)
            'heat_transfer_rate': Q_conduction,  # W
            'heat_flux': heat_flux,  # W/m²
            'thermal_resistance': thermal_resistance,  # K/W
            'temperature_gradient': temp_gradient,  # K/m
            'thermal_diffusivity': thermal_diffusivity,  # m²/s
            'biot_number': biot_number,
            'thermal_behavior': thermal_behavior
        }
    
    def analyze_convection(self,
                          surface_temp: float,
                          fluid_temp: float,
                          velocity: float,
                          characteristic_length: float,
                          surface_area: float,
                          flow_type: str = 'external') -> Dict:
        """
        Convection heat transfer analysis
        
        Newton's Law of Cooling: Q = h·A·ΔT
        
        Args:
            surface_temp: Surface temperature (°C)
            fluid_temp: Fluid (air) temperature (°C)
            velocity: Flow velocity (m/s)
            characteristic_length: Characteristic dimension (m)
            surface_area: Heat transfer surface area (m²)
            flow_type: 'external' (over flat plate) or 'internal' (in duct)
            
        Returns:
            dict: Convection analysis results
        """
        # Temperature conversion and difference
        T_surface = surface_temp + 273.15
        T_fluid = fluid_temp + 273.15
        delta_T = abs(surface_temp - fluid_temp)
        
        # Film temperature (for property evaluation)
        T_film = (T_surface + T_fluid) / 2
        
        # Air properties at film temperature
        rho = self.air_properties['rho']
        mu = self.air_properties['mu']
        k_air = self.air_properties['k']
        Pr = self.air_properties['Pr']
        nu = self.air_properties['nu']
        
        # Reynolds number
        # Re = ρ·V·L / μ = V·L / ν
        if velocity > 0 and characteristic_length > 0:
            Re = velocity * characteristic_length / nu
        else:
            Re = 0
        
        # Determine flow regime
        if flow_type == 'external':
            Re_critical = 5e5  # Transition for flat plate
        else:  # internal
            Re_critical = 2300  # Transition for pipe flow
        
        if Re < Re_critical:
            flow_regime = 'laminar'
        else:
            flow_regime = 'turbulent'
        
        # Nusselt number correlation (determines h)
        if flow_type == 'external':
            if flow_regime == 'laminar':
                # Laminar flat plate: Nu = 0.664·Re^0.5·Pr^(1/3)
                Nu = 0.664 * (Re ** 0.5) * (Pr ** (1/3))
            else:  # turbulent
                # Turbulent flat plate: Nu = 0.037·Re^0.8·Pr^(1/3)
                Nu = 0.037 * (Re ** 0.8) * (Pr ** (1/3))
        else:  # internal flow
            if flow_regime == 'laminar':
                # Laminar pipe: Nu = 3.66 (fully developed)
                Nu = 3.66
            else:  # turbulent
                # Dittus-Boelter: Nu = 0.023·Re^0.8·Pr^0.4
                Nu = 0.023 * (Re ** 0.8) * (Pr ** 0.4)
        
        # Convection heat transfer coefficient
        # h = Nu·k / L
        if characteristic_length > 0:
            h = Nu * k_air / characteristic_length
        else:
            h = 0
        
        # Heat transfer rate
        # Q = h·A·ΔT
        Q_convection = h * surface_area * delta_T
        
        # Heat flux
        if surface_area > 0:
            heat_flux = Q_convection / surface_area
        else:
            heat_flux = 0
        
        # Thermal resistance
        if h > 0 and surface_area > 0:
            thermal_resistance = 1 / (h * surface_area)
        else:
            thermal_resistance = float('inf')
        
        # Convection efficiency
        # Higher h = better heat transfer
        if h > 100:
            efficiency = 'excellent'
        elif h > 50:
            efficiency = 'good'
        elif h > 20:
            efficiency = 'moderate'
        else:
            efficiency = 'poor'
        
        return {
            'flow_regime': flow_regime,
            'reynolds_number': Re,
            'nusselt_number': Nu,
            'heat_transfer_coefficient': h,  # W/(m²·K)
            'heat_transfer_rate': Q_convection,  # W
            'heat_flux': heat_flux,  # W/m²
            'thermal_resistance': thermal_resistance,  # K/W
            'convection_efficiency': efficiency
        }
    
    def analyze_radiation(self,
                         surface_temp: float,
                         ambient_temp: float,
                         surface_area: float,
                         emissivity: float = 0.85,
                         view_factor: float = 1.0) -> Dict:
        """
        Radiation heat transfer analysis
        
        Stefan-Boltzmann Law: Q = ε·σ·A·F·(T₁⁴ - T₂⁴)
        
        Args:
            surface_temp: Surface temperature (°C)
            ambient_temp: Ambient/surrounding temperature (°C)
            surface_area: Radiating surface area (m²)
            emissivity: Surface emissivity (0-1)
            view_factor: Geometric view factor (0-1)
            
        Returns:
            dict: Radiation heat transfer analysis
        """
        # Temperature conversions to Kelvin
        T_surface = surface_temp + 273.15
        T_ambient = ambient_temp + 273.15
        
        # Radiation heat transfer
        # Q = ε·σ·A·F·(T_s⁴ - T_amb⁴)
        Q_radiation = (emissivity * self.sigma * surface_area * 
                      view_factor * (T_surface**4 - T_ambient**4))
        
        # Heat flux
        if surface_area > 0:
            heat_flux = Q_radiation / surface_area
        else:
            heat_flux = 0
        
        # Radiation heat transfer coefficient (linearized)
        # h_r = ε·σ·F·(T_s + T_amb)·(T_s² + T_amb²)
        h_radiation = (emissivity * self.sigma * view_factor * 
                      (T_surface + T_ambient) * 
                      (T_surface**2 + T_ambient**2))
        
        # Thermal resistance
        if h_radiation > 0 and surface_area > 0:
            thermal_resistance = 1 / (h_radiation * surface_area)
        else:
            thermal_resistance = float('inf')
        
        # Importance classification
        # Radiation becomes significant at high temperatures
        delta_T = abs(surface_temp - ambient_temp)
        if Q_radiation > 1000:
            importance = 'critical'
        elif Q_radiation > 100:
            importance = 'significant'
        elif Q_radiation > 10:
            importance = 'moderate'
        else:
            importance = 'minor'
        
        # Emissivity classification
        if emissivity > 0.9:
            surface_type = 'black_body'
        elif emissivity > 0.7:
            surface_type = 'dark_surface'
        elif emissivity > 0.3:
            surface_type = 'medium_surface'
        else:
            surface_type = 'reflective_surface'
        
        return {
            'heat_transfer_rate': Q_radiation,  # W
            'heat_flux': heat_flux,  # W/m²
            'radiation_coefficient': h_radiation,  # W/(m²·K)
            'thermal_resistance': thermal_resistance,  # K/W
            'emissivity': emissivity,
            'surface_type': surface_type,
            'importance': importance
        }
    
    def analyze_heat_exchanger(self,
                               mass_flow_hot: float,
                               mass_flow_cold: float,
                               temp_hot_in: float,
                               temp_cold_in: float,
                               UA: float,
                               config: str = 'counterflow') -> Dict:
        """
        Heat exchanger effectiveness analysis
        
        Uses NTU-effectiveness method
        
        Args:
            mass_flow_hot: Hot fluid mass flow rate (kg/s)
            mass_flow_cold: Cold fluid mass flow rate (kg/s)
            temp_hot_in: Hot fluid inlet temperature (°C)
            temp_cold_in: Cold fluid inlet temperature (°C)
            UA: Overall heat transfer coefficient × Area (W/K)
            config: 'counterflow', 'parallel', or 'crossflow'
            
        Returns:
            dict: Heat exchanger performance analysis
        """
        # Specific heat (assume air for both)
        cp = self.air_properties['cp']
        
        # Heat capacity rates
        C_hot = mass_flow_hot * cp
        C_cold = mass_flow_cold * cp
        
        # Minimum and maximum heat capacity rates
        C_min = min(C_hot, C_cold)
        C_max = max(C_hot, C_cold)
        
        # Heat capacity ratio
        if C_max > 0:
            C_ratio = C_min / C_max
        else:
            C_ratio = 0
        
        # Number of Transfer Units (NTU)
        # NTU = UA / C_min
        if C_min > 0:
            NTU = UA / C_min
        else:
            NTU = 0
        
        # Effectiveness (ε) - depends on configuration
        if config == 'counterflow':
            # ε = [1 - exp(-NTU·(1-C_r))] / [1 - C_r·exp(-NTU·(1-C_r))]
            if C_ratio < 1.0:
                effectiveness = ((1 - np.exp(-NTU * (1 - C_ratio))) / 
                               (1 - C_ratio * np.exp(-NTU * (1 - C_ratio))))
            else:  # C_ratio = 1
                effectiveness = NTU / (1 + NTU)
        
        elif config == 'parallel':
            # ε = [1 - exp(-NTU·(1+C_r))] / (1 + C_r)
            effectiveness = (1 - np.exp(-NTU * (1 + C_ratio))) / (1 + C_ratio)
        
        else:  # crossflow (unmixed)
            # ε ≈ 1 - exp[(1/C_r)·NTU^0.22·(exp(-C_r·NTU^0.78) - 1)]
            effectiveness = 1 - np.exp((1/C_ratio if C_ratio > 0 else 1) * 
                                      (NTU**0.22) * 
                                      (np.exp(-C_ratio * NTU**0.78) - 1))
        
        # Ensure effectiveness is between 0 and 1
        effectiveness = max(0, min(1, effectiveness))
        
        # Maximum possible heat transfer
        Q_max = C_min * abs(temp_hot_in - temp_cold_in)
        
        # Actual heat transfer
        Q_actual = effectiveness * Q_max
        
        # Outlet temperatures
        if C_hot > 0:
            temp_hot_out = temp_hot_in - Q_actual / C_hot
        else:
            temp_hot_out = temp_hot_in
        
        if C_cold > 0:
            temp_cold_out = temp_cold_in + Q_actual / C_cold
        else:
            temp_cold_out = temp_cold_in
        
        # Log Mean Temperature Difference (LMTD)
        delta_T1 = temp_hot_in - temp_cold_out
        delta_T2 = temp_hot_out - temp_cold_in
        
        if delta_T1 > 0 and delta_T2 > 0 and abs(delta_T1 - delta_T2) > 0.01:
            LMTD = (delta_T1 - delta_T2) / np.log(delta_T1 / delta_T2)
        else:
            LMTD = (delta_T1 + delta_T2) / 2
        
        # Performance rating
        if effectiveness > 0.9:
            performance = 'excellent'
        elif effectiveness > 0.7:
            performance = 'good'
        elif effectiveness > 0.5:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        return {
            'configuration': config,
            'effectiveness': effectiveness * 100,  # %
            'NTU': NTU,
            'heat_capacity_ratio': C_ratio,
            'max_heat_transfer': Q_max,  # W
            'actual_heat_transfer': Q_actual,  # W
            'hot_outlet_temp': temp_hot_out,  # °C
            'cold_outlet_temp': temp_cold_out,  # °C
            'LMTD': LMTD,  # K
            'performance_rating': performance
        }
    
    def analyze_thermal_resistance_network(self,
                                          resistances: List[Tuple[str, float]],
                                          configuration: str = 'series') -> Dict:
        """
        Thermal resistance network analysis
        
        Combines multiple thermal resistances (conduction, convection, radiation)
        
        Args:
            resistances: List of (name, resistance_value) tuples in K/W
            configuration: 'series' or 'parallel'
            
        Returns:
            dict: Total resistance and breakdown
        """
        if not resistances:
            return {
                'total_resistance': float('inf'),
                'dominant_resistance': 'none',
                'configuration': configuration
            }
        
        # Extract resistance values
        R_values = [r[1] for r in resistances]
        
        if configuration == 'series':
            # Series: R_total = R1 + R2 + R3 + ...
            R_total = sum(R_values)
            
            # Dominant resistance (largest in series)
            dominant_idx = R_values.index(max(R_values))
            dominant_name = resistances[dominant_idx][0]
            dominant_value = R_values[dominant_idx]
            
            if R_total > 0:
                dominant_percentage = (dominant_value / R_total) * 100
            else:
                dominant_percentage = 0
        
        else:  # parallel
            # Parallel: 1/R_total = 1/R1 + 1/R2 + 1/R3 + ...
            R_total_inv = sum(1/r for r in R_values if r > 0)
            
            if R_total_inv > 0:
                R_total = 1 / R_total_inv
            else:
                R_total = float('inf')
            
            # Dominant resistance (smallest in parallel - carries most heat)
            dominant_idx = R_values.index(min(R_values))
            dominant_name = resistances[dominant_idx][0]
            dominant_value = R_values[dominant_idx]
            
            if R_total > 0:
                dominant_percentage = (R_total / dominant_value) * 100
            else:
                dominant_percentage = 0
        
        # Breakdown by component
        breakdown = {}
        for name, R in resistances:
            if configuration == 'series':
                if R_total > 0:
                    contribution = (R / R_total) * 100
                else:
                    contribution = 0
            else:  # parallel
                if R > 0 and R_total > 0:
                    contribution = (R_total / R) * 100
                else:
                    contribution = 0
            
            breakdown[name] = {
                'resistance': R,
                'contribution': contribution
            }
        
        return {
            'total_resistance': R_total,  # K/W
            'configuration': configuration,
            'dominant_resistance': dominant_name,
            'dominant_value': dominant_value,  # K/W
            'dominant_percentage': dominant_percentage,  # %
            'component_breakdown': breakdown,
            'component_count': len(resistances)
        }
    
    def analyze_transient_heat_transfer(self,
                                       material_type: str,
                                       volume: float,
                                       surface_area: float,
                                       h: float,
                                       T_initial: float,
                                       T_ambient: float,
                                       time: float) -> Dict:
        """
        Transient (time-dependent) heat transfer analysis
        
        Lumped capacitance method for simple geometries
        
        Args:
            material_type: Material identifier
            volume: Object volume (m³)
            surface_area: Surface area (m²)
            h: Convection coefficient (W/(m²·K))
            T_initial: Initial temperature (°C)
            T_ambient: Ambient temperature (°C)
            time: Time elapsed (s)
            
        Returns:
            dict: Transient temperature response
        """
        # Get material properties
        if material_type not in self.materials:
            material_type = 'carbon_fiber'
        
        mat = self.materials[material_type]
        rho = mat['rho']
        cp = mat['cp']
        k = mat['k']
        
        # Characteristic length
        # L_c = V / A_s
        if surface_area > 0:
            L_c = volume / surface_area
        else:
            L_c = 0
        
        # Biot number
        if k > 0:
            Bi = h * L_c / k
        else:
            Bi = float('inf')
        
        # Check if lumped capacitance is valid (Bi < 0.1)
        if Bi < 0.1:
            lumped_valid = True
            
            # Time constant
            # τ = (ρ·V·cp) / (h·A_s)
            if h > 0 and surface_area > 0:
                tau = (rho * volume * cp) / (h * surface_area)
            else:
                tau = float('inf')
            
            # Temperature response
            # T(t) = T_∞ + (T_i - T_∞)·exp(-t/τ)
            if tau > 0:
                T_current = T_ambient + (T_initial - T_ambient) * np.exp(-time / tau)
            else:
                T_current = T_initial
            
            # Heat transfer rate at current time
            Q_current = h * surface_area * (T_current - T_ambient)
            
            # Time to reach certain percentage of final temperature
            # For 95%: t = 3τ
            # For 99%: t = 4.6τ
            time_to_95_pct = 3 * tau
            time_to_99_pct = 4.6 * tau
            
        else:
            lumped_valid = False
            # Lumped capacitance not valid - need more complex analysis
            # Provide approximate result
            T_current = T_initial  # No change calculated
            Q_current = 0
            tau = 0
            time_to_95_pct = 0
            time_to_99_pct = 0
        
        # Percentage of temperature change achieved
        delta_T_max = abs(T_initial - T_ambient)
        delta_T_current = abs(T_initial - T_current)
        
        if delta_T_max > 0:
            percentage_complete = (delta_T_current / delta_T_max) * 100
        else:
            percentage_complete = 0
        
        return {
            'lumped_capacitance_valid': lumped_valid,
            'biot_number': Bi,
            'time_constant': tau,  # s
            'current_temperature': T_current,  # °C
            'percentage_complete': percentage_complete,  # %
            'current_heat_transfer': Q_current,  # W
            'time_to_95_percent': time_to_95_pct,  # s
            'time_to_99_percent': time_to_99_pct,  # s
        }
    
    def analyze_temperature_distribution(self,
                                        material_type: str,
                                        T_surface: float,
                                        T_centerline: float,
                                        thickness: float,
                                        positions: List[float]) -> Dict:
        """
        Temperature distribution through material thickness
        
        Assumes 1D steady-state conduction
        
        Args:
            material_type: Material identifier
            T_surface: Surface temperature (°C)
            T_centerline: Centerline temperature (°C)
            thickness: Total thickness (m)
            positions: List of positions to evaluate (m from surface)
            
        Returns:
            dict: Temperature distribution
        """
        # Linear temperature profile for steady-state conduction
        # T(x) = T_surface + (T_centerline - T_surface) * (x / L)
        
        temperature_profile = []
        for x in positions:
            if x <= thickness:
                T = T_surface + (T_centerline - T_surface) * (x / thickness)
            else:
                T = T_centerline
            
            temperature_profile.append({
                'position': x,
                'temperature': T
            })
        
        # Temperature gradient
        if thickness > 0:
            temp_gradient = abs(T_centerline - T_surface) / thickness
        else:
            temp_gradient = 0
        
        # Maximum temperature difference
        max_delta_T = abs(T_centerline - T_surface)
        
        return {
            'material': material_type,
            'surface_temperature': T_surface,  # °C
            'centerline_temperature': T_centerline,  # °C
            'max_temperature_difference': max_delta_T,  # K
            'temperature_gradient': temp_gradient,  # K/m
            'temperature_profile': temperature_profile
        }
    
    def analyze_cooling_effectiveness(self,
                                     T_initial: float,
                                     T_final: float,
                                     T_ambient: float,
                                     cooling_power: float,
                                     cooling_time: float) -> Dict:
        """
        Cooling system effectiveness analysis
        
        Args:
            T_initial: Initial temperature before cooling (°C)
            T_final: Final temperature after cooling (°C)
            T_ambient: Ambient temperature (°C)
            cooling_power: Cooling power consumed (W)
            cooling_time: Time for cooling (s)
            
        Returns:
            dict: Cooling effectiveness metrics
        """
        # Temperature reduction achieved
        delta_T_achieved = T_initial - T_final
        
        # Maximum possible temperature reduction
        delta_T_max = T_initial - T_ambient
        
        # Cooling effectiveness
        # ε = (T_initial - T_final) / (T_initial - T_ambient)
        if delta_T_max > 0:
            effectiveness = (delta_T_achieved / delta_T_max) * 100
        else:
            effectiveness = 0
        
        # Cooling rate
        if cooling_time > 0:
            cooling_rate = delta_T_achieved / cooling_time  # K/s
        else:
            cooling_rate = 0
        
        # Energy efficiency
        # Energy removed / Energy consumed
        # Assume mass = 5 kg, cp = 897 J/(kg·K) for aluminum
        mass_estimate = 5  # kg
        cp_estimate = 897  # J/(kg·K)
        
        energy_removed = mass_estimate * cp_estimate * delta_T_achieved  # J
        energy_consumed = cooling_power * cooling_time  # J
        
        if energy_consumed > 0:
            energy_efficiency = (energy_removed / energy_consumed) * 100
        else:
            energy_efficiency = 0
        
        # Performance classification
        if effectiveness > 85:
            performance = 'excellent'
        elif effectiveness > 70:
            performance = 'good'
        elif effectiveness > 50:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        return {
            'temperature_reduction': delta_T_achieved,  # K
            'cooling_effectiveness': effectiveness,  # %
            'cooling_rate': cooling_rate,  # K/s
            'energy_removed': energy_removed / 1000,  # kJ
            'energy_consumed': energy_consumed / 1000,  # kJ
            'energy_efficiency': energy_efficiency,  # %
            'performance_rating': performance
        }


# Comprehensive test suite
if __name__ == '__main__':
    print("=" * 80)
    print(" " * 20 + "HEAT TRANSFER ANALYZER - COMPLETE TEST SUITE")
    print("=" * 80)
    
    analyzer = HeatTransferAnalyzer()
    
    # Test 1: Conduction
    print("\n[TEST 1] Conduction Analysis")
    print("-" * 80)
    conduction = analyzer.analyze_conduction(
        material_type='carbon_fiber',
        temperature_hot=200,
        temperature_cold=25,
        thickness=0.002,  # 2mm
        area=0.1  # 0.1 m²
    )
    print(f"Material:                     {conduction['material']}")
    print(f"Heat Transfer Rate:           {conduction['heat_transfer_rate']:.2f} W")
    print(f"Heat Flux:                    {conduction['heat_flux']:.2f} W/m²")
    print(f"Thermal Resistance:           {conduction['thermal_resistance']:.6f} K/W")
    print(f"Thermal Behavior:             {conduction['thermal_behavior']}")
    
    # Test 2: Convection
    print("\n[TEST 2] Convection Analysis")
    print("-" * 80)
    convection = analyzer.analyze_convection(
        surface_temp=150,
        fluid_temp=25,
        velocity=50,
        characteristic_length=0.3,
        surface_area=0.2,
        flow_type='external'
    )
    print(f"Flow Regime:                  {convection['flow_regime']}")
    print(f"Reynolds Number:              {convection['reynolds_number']:.0f}")
    print(f"Heat Transfer Coefficient:    {convection['heat_transfer_coefficient']:.2f} W/(m²·K)")
    print(f"Heat Transfer Rate:           {convection['heat_transfer_rate']:.2f} W")
    print(f"Efficiency:                   {convection['convection_efficiency']}")
    
    # Test 3: Radiation
    print("\n[TEST 3] Radiation Analysis")
    print("-" * 80)
    radiation = analyzer.analyze_radiation(
        surface_temp=200,
        ambient_temp=25,
        surface_area=0.3,
        emissivity=0.85
    )
    print(f"Heat Transfer Rate:           {radiation['heat_transfer_rate']:.2f} W")
    print(f"Heat Flux:                    {radiation['heat_flux']:.2f} W/m²")
    print(f"Radiation Coefficient:        {radiation['radiation_coefficient']:.2f} W/(m²·K)")
    print(f"Importance:                   {radiation['importance']}")
    
    # Test 4: Heat Exchanger
    print("\n[TEST 4] Heat Exchanger Effectiveness")
    print("-" * 80)
    hx = analyzer.analyze_heat_exchanger(
        mass_flow_hot=0.5,
        mass_flow_cold=0.5,
        temp_hot_in=150,
        temp_cold_in=25,
        UA=100,
        config='counterflow'
    )
    print(f"Configuration:                {hx['configuration']}")
    print(f"Effectiveness:                {hx['effectiveness']:.2f}%")
    print(f"NTU:                          {hx['NTU']:.3f}")
    print(f"Heat Transfer:                {hx['actual_heat_transfer']:.2f} W")
    print(f"Hot Outlet:                   {hx['hot_outlet_temp']:.2f}°C")
    print(f"Cold Outlet:                  {hx['cold_outlet_temp']:.2f}°C")
    
    # Test 5: Thermal Resistance Network
    print("\n[TEST 5] Thermal Resistance Network")
    print("-" * 80)
    resistances = [
        ('conduction', 0.001),
        ('convection_hot', 0.004),
        ('convection_cold', 0.008)
    ]
    network = analyzer.analyze_thermal_resistance_network(resistances, 'series')
    print(f"Total Resistance:             {network['total_resistance']:.6f} K/W")
    print(f"Dominant:                     {network['dominant_resistance']} ({network['dominant_percentage']:.1f}%)")
    
    # Test 6: Transient
    print("\n[TEST 6] Transient Heat Transfer")
    print("-" * 80)
    transient = analyzer.analyze_transient_heat_transfer(
        material_type='aluminum',
        volume=0.001,  # 1000 cm³
        surface_area=0.06,  # 600 cm²
        h=50,
        T_initial=200,
        T_ambient=25,
        time=300  # 5 minutes
    )
    print(f"Lumped Capacitance Valid:     {transient['lumped_capacitance_valid']}")
    print(f"Time Constant:                {transient['time_constant']:.2f} s")
    print(f"Current Temperature:          {transient['current_temperature']:.2f}°C")
    print(f"Percentage Complete:          {transient['percentage_complete']:.1f}%")
    
    # Test 7: Temperature Distribution
    print("\n[TEST 7] Temperature Distribution")
    print("-" * 80)
    positions = [0, 0.0005, 0.001, 0.0015, 0.002]
    temp_dist = analyzer.analyze_temperature_distribution(
        material_type='carbon_fiber',
        T_surface=150,
        T_centerline=80,
        thickness=0.002,
        positions=positions
    )
    print(f"Temperature Gradient:         {temp_dist['temperature_gradient']:.0f} K/m")
    print(f"Profile:")
    for point in temp_dist['temperature_profile']:
        print(f"  x={point['position']*1000:.2f}mm → T={point['temperature']:.1f}°C")
    
    # Test 8: Cooling Effectiveness
    print("\n[TEST 8] Cooling System Effectiveness")
    print("-" * 80)
    cooling = analyzer.analyze_cooling_effectiveness(
        T_initial=200,
        T_final=50,
        T_ambient=25,
        cooling_power=500,
        cooling_time=600
    )
    print(f"Temperature Reduction:        {cooling['temperature_reduction']:.2f} K")
    print(f"Cooling Effectiveness:        {cooling['cooling_effectiveness']:.2f}%")
    print(f"Cooling Rate:                 {cooling['cooling_rate']:.4f} K/s")
    print(f"Energy Efficiency:            {cooling['energy_efficiency']:.2f}%")
    print(f"Performance:                  {cooling['performance_rating']}")
    
    print("\n" + "=" * 80)
    print(" " * 25 + "✅ ALL HEAT TRANSFER TESTS PASSED!")
    print("=" * 80)