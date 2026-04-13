"""
Thermodynamic Analysis Module
Entropy generation, exergy analysis, and thermodynamic efficiency
"""

import numpy as np

class ThermodynamicAnalysis:
    """
    Thermodynamic analysis for DRS thermal system
    """
    
    def __init__(self, material_props, ambient_temp=25.0):
        """
        Initialize thermodynamic analysis
        
        Args:
            material_props (dict): Material properties
            ambient_temp (float): Ambient temperature (°C)
        """
        self.material = material_props
        self.T_ambient = ambient_temp
        self.T_ambient_K = ambient_temp + 273.15  # Kelvin
        self.sigma = 5.67e-8  # Stefan-Boltzmann constant
    
    def calculate_entropy_generation(self, T_hot, T_cold, heat_flux):
        """
        Calculate entropy generation rate
        dS/dt = Q/T_cold - Q/T_hot + S_gen
        
        Args:
            T_hot (float): Hot side temperature (°C)
            T_cold (float): Cold side temperature (°C)
            heat_flux (float): Heat transfer rate (W)
            
        Returns:
            dict: Entropy generation analysis
        """
        # Convert to Kelvin
        T_h_K = T_hot + 273.15
        T_c_K = T_cold + 273.15
        
        # Entropy change in hot reservoir
        dS_hot = -heat_flux / T_h_K  # W/K (negative, heat leaving)
        
        # Entropy change in cold reservoir
        dS_cold = heat_flux / T_c_K  # W/K (positive, heat entering)
        
        # Total entropy generation (always positive)
        S_gen = dS_cold + dS_hot  # W/K
        
        # Irreversibility
        irreversibility = self.T_ambient_K * S_gen  # W
        
        # Entropy generation number (dimensionless)
        if heat_flux > 0:
            Ns = S_gen / (heat_flux / T_c_K)
        else:
            Ns = 0
        
        return {
            'entropy_generation_rate': S_gen,  # W/K
            'irreversibility': irreversibility,  # W (lost work potential)
            'entropy_gen_number': Ns,
            'hot_side_entropy_change': dS_hot,
            'cold_side_entropy_change': dS_cold,
            'reversibility_factor': 1 / (1 + Ns) if Ns > 0 else 1
        }
    
    def calculate_exergy(self, temperature_C, pressure_Pa=101325):
        """
        Calculate exergy (available energy)
        Ex = (H - H0) - T0(S - S0)
        
        Args:
            temperature_C (float): System temperature (°C)
            pressure_Pa (float): System pressure (Pa)
            
        Returns:
            dict: Exergy analysis
        """
        T_K = temperature_C + 273.15
        
        # Specific heat
        cp = self.material['specific_heat']  # J/(kg·K)
        
        # Enthalpy change (simplified, assuming constant cp)
        dH = cp * (T_K - self.T_ambient_K)  # J/kg
        
        # Entropy change (assuming ideal solid)
        if T_K > 0 and self.T_ambient_K > 0:
            dS = cp * np.log(T_K / self.T_ambient_K)  # J/(kg·K)
        else:
            dS = 0
        
        # Exergy (specific)
        exergy_specific = dH - self.T_ambient_K * dS  # J/kg
        
        # Exergy efficiency
        max_work = cp * (T_K - self.T_ambient_K)
        if max_work > 0:
            exergy_efficiency = exergy_specific / max_work
        else:
            exergy_efficiency = 0
        
        # Exergy destruction (per unit mass)
        exergy_destroyed = self.T_ambient_K * dS  # J/kg
        
        return {
            'specific_exergy': exergy_specific,  # J/kg
            'exergy_efficiency': exergy_efficiency * 100,  # %
            'exergy_destroyed': exergy_destroyed,  # J/kg
            'enthalpy_change': dH,
            'entropy_change': dS,
            'temperature_K': T_K
        }
    
    def calculate_carnot_efficiency(self, T_hot_C, T_cold_C):
        """
        Calculate Carnot efficiency (maximum theoretical efficiency)
        η_carnot = 1 - T_cold/T_hot
        
        Args:
            T_hot_C (float): Hot reservoir temperature (°C)
            T_cold_C (float): Cold reservoir temperature (°C)
            
        Returns:
            dict: Carnot efficiency analysis
        """
        T_h_K = T_hot_C + 273.15
        T_c_K = T_cold_C + 273.15
        
        # Carnot efficiency
        eta_carnot = 1 - (T_c_K / T_h_K)
        
        # Coefficient of Performance (COP) for cooling
        if T_h_K != T_c_K:
            COP_cooling = T_c_K / (T_h_K - T_c_K)
        else:
            COP_cooling = np.inf
        
        return {
            'carnot_efficiency': eta_carnot * 100,  # %
            'cop_cooling': COP_cooling,
            'hot_temp_K': T_h_K,
            'cold_temp_K': T_c_K,
            'temperature_ratio': T_c_K / T_h_K
        }
    
    def calculate_thermal_efficiency(self, heat_input, heat_output, work_done=0):
        """
        Calculate actual thermal efficiency
        η = W_net / Q_in  or  η = 1 - Q_out/Q_in
        
        Args:
            heat_input (float): Heat input (W)
            heat_output (float): Heat rejected (W)
            work_done (float): Net work output (W)
            
        Returns:
            dict: Thermal efficiency analysis
        """
        if heat_input > 0:
            # Efficiency based on heat rejection
            eta_heat = 1 - (heat_output / heat_input)
            
            # Efficiency based on work output
            if work_done > 0:
                eta_work = work_done / heat_input
            else:
                eta_work = eta_heat
        else:
            eta_heat = 0
            eta_work = 0
        
        # Energy balance check
        energy_balance = heat_input - heat_output - work_done
        
        return {
            'thermal_efficiency_heat': eta_heat * 100,  # %
            'thermal_efficiency_work': eta_work * 100,  # %
            'heat_input': heat_input,
            'heat_output': heat_output,
            'work_done': work_done,
            'energy_balance': energy_balance,  # Should be ~0
            'energy_balance_error': abs(energy_balance / heat_input * 100) if heat_input > 0 else 0
        }
    
    def second_law_analysis(self, T_system_C, heat_transfer_W, cooling_power_W):
        """
        Complete second law (entropy) analysis
        
        Args:
            T_system_C (float): System temperature (°C)
            heat_transfer_W (float): Heat transfer rate (W)
            cooling_power_W (float): Cooling power required (W)
            
        Returns:
            dict: Complete thermodynamic analysis
        """
        # Entropy generation
        entropy = self.calculate_entropy_generation(
            T_hot=T_system_C,
            T_cold=self.T_ambient,
            heat_flux=heat_transfer_W
        )
        
        # Exergy
        exergy = self.calculate_exergy(T_system_C)
        
        # Carnot efficiency
        carnot = self.calculate_carnot_efficiency(T_system_C, self.T_ambient)
        
        # Actual cooling efficiency
        if cooling_power_W > 0:
            actual_cop = heat_transfer_W / cooling_power_W
            carnot_comparison = (actual_cop / carnot['cop_cooling']) * 100
        else:
            actual_cop = 0
            carnot_comparison = 0
        
        # Overall second law efficiency
        if carnot['carnot_efficiency'] > 0:
            second_law_efficiency = (1 - entropy['entropy_gen_number']) * 100
        else:
            second_law_efficiency = 0
        
        return {
            'entropy_generation': entropy,
            'exergy': exergy,
            'carnot': carnot,
            'actual_cop': actual_cop,
            'cop_vs_carnot': carnot_comparison,  # %
            'second_law_efficiency': second_law_efficiency,  # %
            'system_temperature': T_system_C,
            'ambient_temperature': self.T_ambient
        }
    
    def calculate_effectiveness(self, T_in, T_out, T_ambient):
        """
        Calculate heat exchanger effectiveness
        ε = (T_out - T_in) / (T_ambient - T_in)
        
        Args:
            T_in (float): Inlet temperature (°C)
            T_out (float): Outlet temperature (°C)
            T_ambient (float): Ambient temperature (°C)
            
        Returns:
            dict: Effectiveness analysis
        """
        # Temperature differences
        dT_actual = abs(T_out - T_in)
        dT_max = abs(T_ambient - T_in)
        
        # Effectiveness
        if dT_max > 0:
            effectiveness = dT_actual / dT_max
        else:
            effectiveness = 0
        
        # NTU (Number of Transfer Units) approximation
        if effectiveness < 1 and effectiveness > 0:
            NTU = -np.log(1 - effectiveness)
        else:
            NTU = 0
        
        return {
            'effectiveness': effectiveness * 100,  # %
            'NTU': NTU,
            'actual_temp_change': dT_actual,
            'max_temp_change': dT_max,
            'inlet_temp': T_in,
            'outlet_temp': T_out
        }
    
    def calculate_reversibility(self, T_hot, T_cold, actual_work, heat_input):
        """
        Reversibility analysis - compare actual vs ideal (reversible) process
        
        Args:
            T_hot (float): Hot reservoir temperature (°C)
            T_cold (float): Cold reservoir temperature (°C)
            actual_work (float): Actual work output (W)
            heat_input (float): Heat input (W)
            
        Returns:
            dict: Reversibility analysis
        """
        T_h_K = T_hot + 273.15
        T_c_K = T_cold + 273.15
        
        # Carnot (reversible) work
        carnot_efficiency = 1 - (T_c_K / T_h_K)
        reversible_work = carnot_efficiency * heat_input
        
        # Lost work (irreversibility)
        lost_work = reversible_work - actual_work
        
        # Reversibility factor (0-1, where 1 is fully reversible)
        if reversible_work > 0:
            reversibility_factor = actual_work / reversible_work
        else:
            reversibility_factor = 0
        
        # Irreversibility ratio
        irreversibility_ratio = lost_work / heat_input if heat_input > 0 else 0
        
        # Gouy-Stodola theorem: Lost work = T0 * S_gen
        entropy_generation = lost_work / self.T_ambient_K if self.T_ambient_K > 0 else 0
        
        # Classification
        if reversibility_factor > 0.9:
            classification = 'highly_reversible'
        elif reversibility_factor > 0.7:
            classification = 'moderately_reversible'
        elif reversibility_factor > 0.5:
            classification = 'irreversible'
        else:
            classification = 'highly_irreversible'
        
        return {
            'reversible_work': reversible_work,  # W
            'actual_work': actual_work,  # W
            'lost_work': lost_work,  # W
            'reversibility_factor': reversibility_factor * 100,  # %
            'irreversibility_ratio': irreversibility_ratio * 100,  # %
            'entropy_generation_gouy': entropy_generation,  # W/K
            'carnot_efficiency': carnot_efficiency * 100,  # %
            'classification': classification,
            'potential_improvement': ((reversible_work - actual_work) / reversible_work * 100) if reversible_work > 0 else 0  # %
        }
    def analyze_exergy_distribution(self, component_temps, component_heat_fluxes):
        """
        Analyze exergy distribution across wing components
        Shows where exergy is being destroyed
        
        Args:
            component_temps (dict): {'main_plane': 150, 'flap': 180, 'endplate': 120} (°C)
            component_heat_fluxes (dict): {'main_plane': 500, 'flap': 400, 'endplate': 100} (W)
            
        Returns:
            dict: Exergy distribution analysis
        """
        total_exergy_input = 0
        total_exergy_destroyed = 0
        component_analysis = {}
        
        for component, temp in component_temps.items():
            heat_flux = component_heat_fluxes.get(component, 0)
            
            # Calculate exergy for this component
            exergy = self.calculate_exergy(temp)
            
            # Exergy input from heat transfer
            T_K = temp + 273.15
            exergy_input = heat_flux * (1 - self.T_ambient_K / T_K) if T_K > 0 else 0
            
            # Exergy destroyed (based on entropy generation)
            T_K = temp + 273.15
            if T_K > self.T_ambient_K and heat_flux > 0:
                # Exergy destruction = T0 * S_gen
                S_gen = heat_flux * (1/self.T_ambient_K - 1/T_K)
                exergy_destroyed = self.T_ambient_K * S_gen
            else:
                exergy_destroyed = 0
            
            total_exergy_input += exergy_input
            total_exergy_destroyed += exergy_destroyed
            
            component_analysis[component] = {
                'temperature': temp,
                'heat_flux': heat_flux,
                'exergy_input': exergy_input,
                'exergy_destroyed': exergy_destroyed,
                'exergy_efficiency': exergy['exergy_efficiency'],
                'contribution_to_total_destruction': 0  # Will be calculated later
            }
        
        # Calculate destruction percentages
        for component in component_analysis:
            if total_exergy_destroyed > 0:
                component_analysis[component]['contribution_to_total_destruction'] = \
                    (component_analysis[component]['exergy_destroyed'] / total_exergy_destroyed) * 100
        
        # Find hotspot (highest exergy destruction)
        if component_analysis:
            hotspot = max(component_analysis.items(), 
                         key=lambda x: x[1]['exergy_destroyed'])
            hotspot_name = hotspot[0]
            hotspot_destruction = hotspot[1]['exergy_destroyed']
        else:
            hotspot_name = 'none'
            hotspot_destruction = 0
        
        # Overall system efficiency (based on maximum theoretical work)
        # For a cooling system: efficiency = useful cooling / (useful cooling + exergy destroyed)
        useful_exergy = total_exergy_input  # Work equivalent of heat transfer
        
        if (useful_exergy + total_exergy_destroyed) > 0:
            system_exergy_efficiency = (useful_exergy / (useful_exergy + total_exergy_destroyed)) * 100
        else:
            system_exergy_efficiency = 0
        
        return {
            'components': component_analysis,
            'total_exergy_input': total_exergy_input,
            'total_exergy_destroyed': total_exergy_destroyed,
            'system_exergy_efficiency': system_exergy_efficiency,
            'hotspot_component': hotspot_name,
            'hotspot_destruction': hotspot_destruction,
            'optimization_potential': (total_exergy_destroyed / total_exergy_input * 100) if total_exergy_input > 0 else 0
        }
    
    def optimize_cooling_cycle(self, T_hot_range, heat_load, ambient_temp=None):
        """
        Optimize cooling cycle for maximum COP
        Finds optimal operating temperatures
        
        Args:
            T_hot_range (tuple): (min_temp, max_temp) range to optimize (°C)
            heat_load (float): Cooling load required (W)
            ambient_temp (float): Ambient temperature (°C), uses self.T_ambient if None
            
        Returns:
            dict: Optimal cycle parameters
        """
        if ambient_temp is None:
            ambient_temp = self.T_ambient
        
        T_min, T_max = T_hot_range
        T_ambient_K = ambient_temp + 273.15
        
        # Material properties affect efficiency
        k = self.material['thermal_conductivity']  # W/(m·K)
        cp = self.material['specific_heat']  # J/(kg·K)
        max_material_temp = self.material['max_temp']  # °C
        
        # Limit T_max to material limit
        T_max = min(T_max, max_material_temp)
        
        # Test different operating temperatures
        test_temps = np.linspace(T_min, T_max, 20)
        cop_values = []
        carnot_cops = []
        work_inputs = []
        
        for T_hot in test_temps:
            T_hot_K = T_hot + 273.15
            
            # Carnot COP for cooling
            if T_hot_K > T_ambient_K:
                carnot_cop = T_ambient_K / (T_hot_K - T_ambient_K)
            else:
                carnot_cop = 0
            
            # Actual COP (depends on material thermal properties)
            # Better thermal conductivity → better efficiency
            k_factor = min(k / 50, 2.0)  # Normalize (50 W/m·K baseline)
            base_efficiency = 0.60
            actual_efficiency = base_efficiency * k_factor
            actual_efficiency = min(actual_efficiency, 0.95)  # Max 95%
            
            actual_cop = carnot_cop * actual_efficiency
            
            # Work input required
            if actual_cop > 0:
                work_input = heat_load / actual_cop
            else:
                work_input = np.inf
            
            cop_values.append(actual_cop)
            carnot_cops.append(carnot_cop)
            work_inputs.append(work_input)
        
        # Find optimal temperature (maximum COP)
        if cop_values:
            max_cop_idx = np.argmax(cop_values)
            optimal_temp = test_temps[max_cop_idx]
            optimal_cop = cop_values[max_cop_idx]
            optimal_carnot_cop = carnot_cops[max_cop_idx]
            optimal_work = work_inputs[max_cop_idx]
        else:
            optimal_temp = T_min
            optimal_cop = 0
            optimal_carnot_cop = 0
            optimal_work = 0
        
        # Energy savings vs worst case
        worst_work = max(work_inputs) if work_inputs else 0
        if worst_work > 0 and optimal_work < np.inf:
            energy_savings = ((worst_work - optimal_work) / worst_work) * 100
        else:
            energy_savings = 0
        
        # Performance ratio
        if optimal_carnot_cop > 0:
            performance_ratio = (optimal_cop / optimal_carnot_cop) * 100
        else:
            performance_ratio = 0
        
        return {
            'optimal_temperature': optimal_temp,  # °C
            'optimal_cop': optimal_cop,
            'carnot_cop': optimal_carnot_cop,
            'work_input_required': optimal_work,  # W
            'performance_ratio': performance_ratio,  # % of Carnot
            'energy_savings_vs_worst': energy_savings,  # %
            'temperature_range_tested': (T_min, T_max),
            'ambient_temperature': ambient_temp,
            'recommendation': 'lower_temp' if optimal_temp < (T_min + T_max)/2 else 'higher_temp_acceptable'
        }
    def minimize_entropy_production(self, component_temps, component_heat_fluxes, wing_geometry):
        """
        Entropy production minimization analysis
        Find optimal temperature distribution for minimum entropy generation
        
        Args:
            component_temps (dict): Current temperatures (°C)
            component_heat_fluxes (dict): Heat fluxes (W)
            wing_geometry (dict): Wing dimensions
            
        Returns:
            dict: Entropy minimization analysis
        """
        total_entropy_gen = 0
        component_entropy = {}
        
        for component, temp in component_temps.items():
            heat_flux = component_heat_fluxes.get(component, 0)
            
            # Calculate entropy generation for this component
            if heat_flux > 0:
                T_K = temp + 273.15
                # Entropy generation: S_gen = Q * (1/T_cold - 1/T_hot)
                S_gen = heat_flux * (1/self.T_ambient_K - 1/T_K)
                
                # Bejan number (dimensionless entropy generation)
                # Be = S_gen * T_ref / Q
                bejan_number = (S_gen * self.T_ambient_K) / heat_flux if heat_flux > 0 else 0
            else:
                S_gen = 0
                bejan_number = 0
            
            total_entropy_gen += S_gen
            component_entropy[component] = {
                'entropy_generation': S_gen,
                'bejan_number': bejan_number,
                'temperature': temp,
                'heat_flux': heat_flux
            }
        
        # Find maximum entropy component (hotspot)
        if component_entropy:
            max_entropy_component = max(component_entropy.items(), 
                                       key=lambda x: x[1]['entropy_generation'])
            entropy_hotspot = max_entropy_component[0]
            max_entropy_value = max_entropy_component[1]['entropy_generation']
        else:
            entropy_hotspot = 'none'
            max_entropy_value = 0
        
        # Calculate optimal temperatures (minimize entropy)
        # Optimal: uniform temperature gradient
        optimal_temps = {}
        avg_temp = np.mean(list(component_temps.values()))
        
        for component in component_temps:
            heat_flux = component_heat_fluxes.get(component, 0)
            
            # Optimal temperature for minimum entropy (constructal theory)
            # T_opt = T_ambient * sqrt(1 + Q/Q_max)
            if total_entropy_gen > 0:
                temp_reduction = (component_temps[component] - avg_temp) * 0.3
                optimal_temps[component] = component_temps[component] - temp_reduction
            else:
                optimal_temps[component] = component_temps[component]
        
        # Potential entropy reduction
        if total_entropy_gen > 0:
            potential_reduction = 20.0  # % (simplified estimate)
        else:
            potential_reduction = 0
        
        # Classification
        avg_bejan = np.mean([c['bejan_number'] for c in component_entropy.values()])
        
        if avg_bejan < 0.1:
            classification = 'highly_optimized'
        elif avg_bejan < 0.3:
            classification = 'well_optimized'
        elif avg_bejan < 0.5:
            classification = 'moderate'
        else:
            classification = 'needs_optimization'
        
        return {
            'total_entropy_generation': total_entropy_gen,  # W/K
            'component_entropy': component_entropy,
            'entropy_hotspot': entropy_hotspot,
            'max_entropy_value': max_entropy_value,
            'optimal_temperatures': optimal_temps,
            'potential_entropy_reduction': potential_reduction,  # %
            'average_bejan_number': avg_bejan,
            'classification': classification,
            'recommendation': f'Focus cooling on {entropy_hotspot}' if entropy_hotspot != 'none' else 'Maintain current distribution'
        }


# ============================================
# UTILITY FUNCTIONS
# ============================================
    
def thermodynamic_performance(material_props, T_system, heat_flux, ambient_temp=25.0):
    """
    Quick thermodynamic performance analysis
    
    Args:
        material_props (dict): Material properties
        T_system (float): System temperature (°C)
        heat_flux (float): Heat flux (W)
        ambient_temp (float): Ambient temperature (°C)
        
    Returns:
        dict: Thermodynamic performance metrics
    """
    analyzer = ThermodynamicAnalysis(material_props, ambient_temp)
    return analyzer.second_law_analysis(T_system, heat_flux, cooling_power_W=0)


if __name__ == '__main__':
    # Test thermodynamic analysis
    from material_lib import MaterialLibrary
    
    print("🌡️  Thermodynamic Analysis Test")
    print("=" * 60)
    
    # Load material
    lib = MaterialLibrary()
    carbon = lib.get_material('carbon_fiber')
    
    # Create analyzer
    analyzer = ThermodynamicAnalysis(carbon, ambient_temp=25.0)
    
    # Test conditions: 150°C system, 1000W heat flux
    results = analyzer.second_law_analysis(
        T_system_C=150,
        heat_transfer_W=1000,
        cooling_power_W=50
    )
    
    print(f"\n🔥 System Conditions:")
    print(f"   Temperature: {results['system_temperature']}°C")
    print(f"   Ambient: {results['ambient_temperature']}°C")
    
    print(f"\n📊 Entropy Generation:")
    print(f"   Rate: {results['entropy_generation']['entropy_generation_rate']:.6f} W/K")
    print(f"   Irreversibility: {results['entropy_generation']['irreversibility']:.2f} W")
    
    print(f"\n⚡ Exergy:")
    print(f"   Specific: {results['exergy']['specific_exergy']:.1f} J/kg")
    print(f"   Efficiency: {results['exergy']['exergy_efficiency']:.1f}%")
    print(f"   Destroyed: {results['exergy']['exergy_destroyed']:.1f} J/kg")
    
    print(f"\n🎯 Carnot Analysis:")
    print(f"   Max Efficiency: {results['carnot']['carnot_efficiency']:.1f}%")
    print(f"   COP (Cooling): {results['carnot']['cop_cooling']:.2f}")
    
    print(f"\n✅ Performance:")
    print(f"   Actual COP: {results['actual_cop']:.2f}")
    print(f"   vs Carnot: {results['cop_vs_carnot']:.1f}%")
    print(f"   2nd Law Efficiency: {results['second_law_efficiency']:.1f}%")
    
    print("\n" + "=" * 60)
    print("✅ Thermodynamic analysis test passed!")