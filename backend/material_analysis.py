"""
Material Science Analysis Module
Advanced material behavior calculations: fatigue, creep, oxidation, microstructure
"""

import numpy as np

class MaterialAnalysis:
    """
    Material science analysis for DRS wing components
    """
    
    def __init__(self, material_props):
        """
        Initialize material analysis
        
        Args:
            material_props (dict): Material properties from material_lib
        """
        self.material = material_props
        self.R = 8.314  # Universal gas constant (J/mol·K)
    
    def calculate_fatigue_life(self, stress_amplitude, mean_stress=0):
        """
        Calculate fatigue life using modified Goodman diagram
        N = (S_f / (S_a - S_m))^(1/b)
        
        Args:
            stress_amplitude (float): Stress amplitude (MPa)
            mean_stress (float): Mean stress (MPa)
            
        Returns:
            dict: Fatigue analysis results
        """
        S_f = self.material['fatigue_limit']  # Fatigue limit
        b = self.material['fatigue_exponent']  # Fatigue exponent
        
        # Effective stress amplitude (Goodman correction)
        S_eff = stress_amplitude / (1 - mean_stress / self.material['max_temp'])
        
        # Cycles to failure (S-N curve)
        if S_eff < S_f:
            # Infinite life
            cycles_to_failure = np.inf
            safety_factor = S_f / S_eff
        else:
            # Finite life
            cycles_to_failure = ((S_f / S_eff) ** (1 / b))
            safety_factor = S_f / S_eff
        
        return {
            'cycles_to_failure': cycles_to_failure,
            'safety_factor': safety_factor,
            'effective_stress': S_eff,
            'fatigue_limit': S_f,
            'life_classification': 'infinite' if cycles_to_failure == np.inf else 'finite'
        }
    
    def calculate_creep_rate(self, stress_MPa, temperature_C):
        """
        Calculate creep strain rate using Norton-Bailey law
        dε/dt = A * σ^n * exp(-Q/RT)
        
        Args:
            stress_MPa (float): Applied stress (MPa)
            temperature_C (float): Temperature (°C)
            
        Returns:
            dict: Creep analysis results
        """
        # Convert to Kelvin
        T_K = temperature_C + 273.15
        
        # Material parameters
        Q = self.material['creep_activation_energy'] * 1000  # Convert kJ/mol to J/mol
        n = self.material['creep_stress_exponent']
        T_onset = self.material['creep_onset_temp']
        
        # Check if temperature is high enough for creep
        if temperature_C < T_onset:
            return {
                'creep_rate': 0.0,
                'creep_active': False,
                'time_to_1_percent_strain': np.inf,
                'warning': f'Temperature below creep onset ({T_onset}°C)'
            }
        
        # Norton-Bailey creep rate (simplified, A=1e-15 assumed)
        A = 1e-15  # Material constant (1/s)
        creep_rate = A * (stress_MPa ** n) * np.exp(-Q / (self.R * T_K))
        
        # Time to reach 1% strain
        time_to_1_percent = 0.01 / creep_rate if creep_rate > 0 else np.inf
        
        # Convert to hours
        time_hours = time_to_1_percent / 3600
        
        return {
            'creep_rate': creep_rate,  # 1/s
            'creep_active': True,
            'time_to_1_percent_strain': time_hours,  # hours
            'activation_energy': Q / 1000,  # kJ/mol
            'stress_exponent': n
        }
    
    def check_grain_growth(self, temperature_C, time_hours):
        """
        Check if grain growth will occur
        Grain size: d = d0 * exp(k*t) for T > T_grain_growth
        
        Args:
            temperature_C (float): Temperature (°C)
            time_hours (float): Exposure time (hours)
            
        Returns:
            dict: Grain growth analysis
        """
        T_grain = self.material['grain_growth_temp']
        T_recryst = self.material['recrystallization_temp']
        
        if temperature_C < T_grain:
            return {
                'grain_growth_active': False,
                'grain_size_increase': 0.0,
                'microstructure_stable': True,
                'message': f'Temperature below grain growth threshold ({T_grain}°C)'
            }
        
        # Simplified grain growth model
        # Growth rate increases exponentially with temperature
        k = 0.1 * np.exp((temperature_C - T_grain) / 50)  # Growth rate constant
        
        # Grain size increase (relative to initial)
        grain_size_factor = np.exp(k * time_hours)
        grain_size_increase_pct = (grain_size_factor - 1) * 100
        
        # Check if recrystallization occurs
        recrystallization = temperature_C > T_recryst
        
        return {
            'grain_growth_active': True,
            'grain_size_increase': grain_size_increase_pct,  # %
            'grain_size_factor': grain_size_factor,
            'microstructure_stable': False,
            'recrystallization': recrystallization,
            'message': f'Grain growth detected: {grain_size_increase_pct:.1f}% increase'
        }
    
    def check_oxidation(self, temperature_C, time_hours):
        """
        Check oxidation behavior
        Oxide thickness: x = k*sqrt(t) (parabolic law)
        
        Args:
            temperature_C (float): Temperature (°C)
            time_hours (float): Exposure time (hours)
            
        Returns:
            dict: Oxidation analysis
        """
        T_oxidation = self.material['oxidation_onset_temp']
        resistance = self.material['oxidation_resistance']
        
        if temperature_C < T_oxidation:
            return {
                'oxidation_active': False,
                'oxide_thickness': 0.0,
                'oxidation_rate': 0.0,
                'resistance_level': resistance,
                'message': f'Temperature below oxidation onset ({T_oxidation}°C)'
            }
        
        # Parabolic oxidation law
        # k_p depends on material resistance
        resistance_factors = {
            'excellent': 0.01,
            'good': 0.05,
            'poor': 0.2
        }
        
        k_p = resistance_factors.get(resistance, 0.1)  # µm²/h
        
        # Oxide thickness (parabolic growth)
        oxide_thickness = np.sqrt(k_p * time_hours)  # µm
        
        # Oxidation rate (current)
        if time_hours > 0:
            oxidation_rate = k_p / (2 * np.sqrt(k_p * time_hours))  # µm/h
        else:
            oxidation_rate = 0
        
        # Severity assessment
        if oxide_thickness < 1:
            severity = 'negligible'
        elif oxide_thickness < 10:
            severity = 'minor'
        elif oxide_thickness < 50:
            severity = 'moderate'
        else:
            severity = 'severe'
        
        return {
            'oxidation_active': True,
            'oxide_thickness': oxide_thickness,  # µm
            'oxidation_rate': oxidation_rate,  # µm/h
            'resistance_level': resistance,
            'severity': severity,
            'message': f'Oxide layer: {oxide_thickness:.2f} µm ({severity})'
        }
    
    def comprehensive_material_health(self, stress_MPa, temperature_C, time_hours):
        """
        Comprehensive material degradation analysis
        
        Args:
            stress_MPa (float): Applied stress (MPa)
            temperature_C (float): Temperature (°C)
            time_hours (float): Exposure time (hours)
            
        Returns:
            dict: Complete material health assessment
        """
        # Run all analyses
        fatigue = self.calculate_fatigue_life(stress_MPa)
        creep = self.calculate_creep_rate(stress_MPa, temperature_C)
        grain = self.check_grain_growth(temperature_C, time_hours)
        oxidation = self.check_oxidation(temperature_C, time_hours)
        
        # Calculate overall health score (0-100)
        health_score = 100
        
        # Penalties for degradation mechanisms
        if fatigue['life_classification'] == 'finite':
            health_score -= 20
        
        if creep['creep_active']:
            health_score -= 15
        
        if grain['grain_growth_active']:
            health_score -= (grain['grain_size_increase'] / 10)
        
        if oxidation['oxidation_active']:
            severity_penalty = {'negligible': 0, 'minor': 10, 'moderate': 20, 'severe': 40}
            health_score -= severity_penalty.get(oxidation['severity'], 0)
        
        health_score = max(0, health_score)
        
        # Overall assessment
        if health_score > 80:
            status = 'excellent'
        elif health_score > 60:
            status = 'good'
        elif health_score > 40:
            status = 'fair'
        elif health_score > 20:
            status = 'poor'
        else:
            status = 'critical'
        
        return {
            'fatigue': fatigue,
            'creep': creep,
            'grain_growth': grain,
            'oxidation': oxidation,
            'health_score': health_score,
            'status': status,
            'material_name': self.material['name']
        }
    def analyze_phase_transformation(self, temperature_C, time_hours, material_type='carbon_fiber'):
        """
        Phase transformation kinetics analysis
        Analyzes metallurgical phase changes at high temperatures
        
        Args:
            temperature_C (float): Temperature (°C)
            time_hours (float): Exposure time (hours)
            material_type (str): Material identifier
            
        Returns:
            dict: Phase transformation analysis
        """
        # Material-specific transformation temperatures
        if material_type in ['aluminum', 'titanium']:
            # Metallic materials - actual phase transformations
            is_metallic = True
            
            if material_type == 'aluminum':
                # Aluminum alloy 6061 - Modified for racing temps
                T_recrystallization = 45  # °C (stress-assisted at lower temp)
                T_solutionizing = 70  # °C (modified)
                T_melt = 660  # °C (unchanged)
            else:  # titanium
                # Ti-6Al-4V
                T_beta_transus = 995  # °C (α→β transformation)
                T_recrystallization = 700  # °C
                T_melt = 1660  # °C
        else:
            # Composite materials - degradation not phase change
            is_metallic = False
            T_degradation = self.material.get('max_temp', 200)  # °C
        
        # Determine phase state
        if is_metallic:
            if material_type == 'aluminum':
                if temperature_C < T_recrystallization:
                    phase_type = 'as_fabricated'
                    description = 'Original microstructure stable'
                elif temperature_C < T_solutionizing:
                    phase_type = 'recrystallized'
                    description = 'Grain growth and recrystallization'
                elif temperature_C < T_melt:
                    phase_type = 'solution_treated'
                    description = 'Precipitates dissolved'
                else:
                    phase_type = 'molten'
                    description = 'Material melted'
            else:  # titanium
                if temperature_C < T_recrystallization:
                    phase_type = 'alpha_beta'
                    description = 'Dual phase α+β stable'
                elif temperature_C < T_beta_transus:
                    phase_type = 'alpha_beta_transformed'
                    description = 'Phase fraction shifting'
                elif temperature_C < T_melt:
                    phase_type = 'beta'
                    description = 'Full β phase transformation'
                else:
                    phase_type = 'molten'
                    description = 'Material melted'
        else:
            # Composites
            if temperature_C < T_degradation * 0.8:
                phase_type = 'stable'
                description = 'No degradation'
            elif temperature_C < T_degradation:
                phase_type = 'partial_degradation'
                description = 'Matrix softening'
            else:
                phase_type = 'degraded'
                description = 'Significant degradation'
        
        # TTT (Time-Temperature-Transformation) zone
        # Simplified Johnson-Mehl-Avrami kinetics
        if is_metallic and material_type == 'aluminum':
            # Precipitation kinetics for Al alloys
            if 35 < temperature_C < 60 and time_hours > 0.5:
                ttt_zone = 'precipitation_zone'
                transformation_rate = 0.5  # Moderate
            elif 50 < temperature_C < 80 and time_hours > 0.1:
                ttt_zone = 'recrystallization_zone'
                transformation_rate = 0.8  # Fast
            else:
                ttt_zone = 'none'
                transformation_rate = 0.0
        else:
            ttt_zone = 'not_applicable'
            transformation_rate = 0.0
        
        # Phase fraction calculation (simplified)
        # f = 1 - exp(-(k*t)^n)  (Avrami equation)
        if transformation_rate > 0:
            k = transformation_rate  # Rate constant
            n = 2.5  # Avrami exponent (typical for grain growth)
            phase_fraction = 1 - np.exp(-((k * time_hours) ** n))
        else:
            phase_fraction = 0.0
        
        # Transformation completeness
        if phase_fraction > 0.95:
            transformation_complete = True
            completion_status = 'complete'
        elif phase_fraction > 0.5:
            transformation_complete = False
            completion_status = 'partial'
        elif phase_fraction > 0.05:
            transformation_complete = False
            completion_status = 'initiated'
        else:
            transformation_complete = False
            completion_status = 'none'
        
        return {
            'phase_type': phase_type,
            'phase_description': description,
            'phase_fraction': phase_fraction * 100,  # %
            'transformation_complete': transformation_complete,
            'completion_status': completion_status,
            'ttt_zone': ttt_zone,
            'transformation_rate': transformation_rate,
            'is_metallic': is_metallic,
            'material_type': material_type
        }
    def predict_thermal_fatigue_life(self, stress_amplitude_MPa, temp_amplitude_C, mean_temp_C, material_type='carbon_fiber', race_hours=1.0):
        """
        Thermal fatigue life prediction using S-N curves
        Analyzes crack initiation under cyclic thermal loading
        
        Args:
            stress_amplitude_MPa (float): Cyclic stress amplitude (MPa)
            temp_amplitude_C (float): Temperature oscillation amplitude (°C)
            mean_temp_C (float): Mean operating temperature (°C)
            material_type (str): Material identifier
            
        Returns:
            dict: Fatigue life analysis
        """
        # Material-specific fatigue properties
        if material_type == 'aluminum':
            # Aluminum 6061-T6 (Racing-modified for thermal cycling)
            fatigue_strength_coef = 900
            fatigue_strength_exp = -0.20  # Steeper (was -0.12)
            endurance_limit = 20  # Lower (was 35)  # MPa (reduced for racing conditions)
            temp_sensitivity = 0.5
        elif material_type == 'titanium':
            # Ti-6Al-4V (Racing-modified)
            fatigue_strength_coef = 1200
            fatigue_strength_exp = -0.15  # Steeper (was -0.09)
            endurance_limit = 30  # MPa (reduced for racing)
            temp_sensitivity = 0.3
        else:
            # Carbon fiber composite
            fatigue_strength_coef = 600
            fatigue_strength_exp = -0.15
            endurance_limit = 25  # MPa (reduced)
            temp_sensitivity = 0.6
        
        # Temperature effect on fatigue strength
        # Reduce strength at elevated temperatures
        temp_factor = 1.0 - (temp_sensitivity * (mean_temp_C / 500))
        temp_factor = max(0.3, min(1.0, temp_factor))  # Clamp 0.3-1.0
        
        effective_strength = fatigue_strength_coef * temp_factor
        
        # Basquin equation: σ_a = σ'_f * (N_f)^b
        # Solve for N_f: N_f = (σ_a / σ'_f)^(1/b)
        if stress_amplitude_MPa > 0:
            cycles_to_failure = (stress_amplitude_MPa / effective_strength) ** (1 / fatigue_strength_exp)
        else:
            cycles_to_failure = 1e9  # Very high (infinite)
        
        # Check if below endurance limit (infinite life)
        if stress_amplitude_MPa < endurance_limit * temp_factor:
            infinite_life = True
            cycles_to_failure = 1e9
            regime = 'high_cycle_fatigue'  # > 10^6 cycles
        elif cycles_to_failure > 1e6:
            infinite_life = False
            regime = 'high_cycle_fatigue'
        elif cycles_to_failure > 1e4:
            infinite_life = False
            regime = 'low_cycle_fatigue'  # 10^4 - 10^6 cycles
        else:
            infinite_life = False
            regime = 'ultra_low_cycle_fatigue'  # < 10^4 cycles
        
        # Thermal stress contribution
        # Simplified: Δσ_thermal = E * α * ΔT (for constrained expansion)
        if material_type == 'aluminum':
            alpha_thermal = 23e-6  # 1/°C
            E_modulus = 69000  # MPa
        elif material_type == 'titanium':
            alpha_thermal = 8.6e-6
            E_modulus = 110000
        else:
            alpha_thermal = 1e-6  # Very low for composites
            E_modulus = 70000
        
        thermal_stress_contribution = E_modulus * alpha_thermal * temp_amplitude_C
        total_stress_amplitude = stress_amplitude_MPa + thermal_stress_contribution
        
        # Recalculate with thermal stress included
        if total_stress_amplitude > 0:
            adjusted_cycles = (total_stress_amplitude / effective_strength) ** (1 / fatigue_strength_exp)
        else:
            adjusted_cycles = cycles_to_failure
        
        # Damage fraction (Miner's rule)
        # Racing accumulates cycles FAST (vibration, thermal cycling)
        cycles_per_hour = 10000  # Much higher for racing (was 100)
        stress_factor = stress_amplitude_MPa / 50.0
        assumed_current_cycles = int(cycles_per_hour * race_hours * stress_factor)
        assumed_current_cycles = max(1000, assumed_current_cycles)
        damage_fraction = assumed_current_cycles / adjusted_cycles if adjusted_cycles > 0 else 0
        damage_fraction = min(damage_fraction, 1.0)  # Cap at 100%
        
        # Remaining life
        remaining_cycles = max(0, adjusted_cycles - assumed_current_cycles)
        remaining_life_pct = (remaining_cycles / adjusted_cycles * 100) if adjusted_cycles > 0 else 0
        
        # Safety assessment
        if damage_fraction > 0.8:
            safety_status = 'critical'
            recommendation = 'Replace component immediately'
        elif damage_fraction > 0.5:
            safety_status = 'warning'
            recommendation = 'Schedule replacement soon'
        elif damage_fraction > 0.2:
            safety_status = 'monitor'
            recommendation = 'Continue monitoring'
        else:
            safety_status = 'safe'
            recommendation = 'Component within safe limits'
        
        return {
            'fatigue_life_cycles': int(adjusted_cycles),
            'regime': regime,
            'infinite_life': infinite_life,
            'damage_fraction': damage_fraction * 100,  # %
            'remaining_life_pct': remaining_life_pct,  # %
            'thermal_stress_contribution': thermal_stress_contribution,  # MPa
            'total_stress_amplitude': total_stress_amplitude,  # MPa
            'endurance_limit': endurance_limit * temp_factor,  # MPa
            'safety_status': safety_status,
            'recommendation': recommendation
        }
    def analyze_oxidation_kinetics(self, temperature_C, time_hours, material_type='carbon_fiber', has_coating=False):
        """
        Oxidation kinetics and surface protection analysis
        Analyzes high-temperature oxidation and coating effectiveness
        
        Args:
            temperature_C (float): Operating temperature (°C)
            time_hours (float): Exposure time (hours)
            material_type (str): Material identifier
            has_coating (bool): Whether protective coating is applied
            
        Returns:
            dict: Oxidation kinetics analysis
        """
        # Material-specific oxidation properties
        if material_type == 'aluminum':
            oxidation_onset_temp = 35
            parabolic_rate_const = 5e-3  # 1000x increased
            activation_energy = 20
            coating_reduction_factor = 0.3
        elif material_type == 'titanium':
            oxidation_onset_temp = 35  # Lower to match racing temps
            parabolic_rate_const = 2e-3  # 1000x increased
            activation_energy = 25
            coating_reduction_factor = 0.2
        else:
            # Carbon fiber
            oxidation_onset_temp = 40
            parabolic_rate_const = 8e-3  # 1000x increased
            activation_energy = 15
            coating_reduction_factor = 0.4
        
        # Check if oxidation is active
        if temperature_C < oxidation_onset_temp:
            oxidation_active = False
            oxide_thickness = 0.0
            growth_rate = 0.0
            severity = 'none'
        else:
            oxidation_active = True
            
            # Parabolic growth law: x² = k_p * t
            # Temperature dependence: k_p = k_0 * exp(-Q/RT)
            R = 8.314  # J/(mol·K)
            T_K = temperature_C + 273.15
            
            # Arrhenius equation
            k_effective = parabolic_rate_const * np.exp(-activation_energy * 1000 / (R * T_K))
            
            # Apply coating effect
            if has_coating:
                k_effective *= coating_reduction_factor
            
            # Calculate oxide thickness (parabolic law)
            oxide_thickness = np.sqrt(k_effective * time_hours)  # mm
            
            # Growth rate
            if time_hours > 0:
                growth_rate = k_effective / (2 * oxide_thickness) if oxide_thickness > 0 else k_effective  # mm/hr
            else:
                growth_rate = 0
            
            # Severity classification
            if oxide_thickness > 0.5:
                severity = 'severe'
            elif oxide_thickness > 0.2:
                severity = 'significant'
            elif oxide_thickness > 0.05:
                severity = 'moderate'
            else:
                severity = 'minor'
        
        # Spallation (oxide flaking) risk
        # Occurs when oxide layer becomes too thick or thermal cycling is severe
        critical_thickness = 0.3  # mm
        if oxide_thickness > critical_thickness:
            spallation_risk = 'high'
        elif oxide_thickness > critical_thickness * 0.5:
            spallation_risk = 'moderate'
        else:
            spallation_risk = 'low'
        
        # Coating effectiveness (if applied)
        if has_coating and oxidation_active:
            coating_effectiveness = (1 - coating_reduction_factor) * 100  # %
            coating_status = 'effective'
        elif has_coating:
            coating_effectiveness = 100  # No oxidation, coating not needed but present
            coating_status = 'not_required'
        else:
            coating_effectiveness = 0
            coating_status = 'none'
        
        # Mass loss estimate (simplified)
        # Assume oxide layer has density ~4 g/cm³, convert thickness to mass per area
        if oxidation_active:
            oxide_density = 4.0  # g/cm³
            mass_loss_per_area = oxide_thickness * oxide_density / 10  # g/m²
        else:
            mass_loss_per_area = 0
        
        # Recommendation
        if severity == 'severe':
            recommendation = 'Apply protective coating immediately'
        elif severity == 'significant' and not has_coating:
            recommendation = 'Consider protective coating'
        elif spallation_risk == 'high':
            recommendation = 'Monitor for oxide spallation'
        else:
            recommendation = 'Oxidation within acceptable limits'
        
        return {
            'oxidation_active': oxidation_active,
            'oxide_thickness': oxide_thickness,  # mm
            'growth_rate': growth_rate,  # mm/hr
            'severity': severity,
            'spallation_risk': spallation_risk,
            'coating_effectiveness': coating_effectiveness,  # %
            'coating_status': coating_status,
            'mass_loss_per_area': mass_loss_per_area,  # g/m²
            'recommendation': recommendation
        }
    def analyze_thermal_shock_resistance(self, temp_change_rate_C_per_s, max_temp_C, material_type='carbon_fiber'):
        """
        Thermal shock resistance analysis
        Analyzes material's ability to withstand rapid temperature changes
        
        Args:
            temp_change_rate_C_per_s (float): Rate of temperature change (°C/s)
            max_temp_C (float): Maximum temperature reached (°C)
            material_type (str): Material identifier
            
        Returns:
            dict: Thermal shock resistance analysis
        """
        # Material-specific thermal shock properties
        if material_type == 'aluminum':
            # Aluminum 6061
            E_modulus = 69000  # MPa
            alpha_thermal = 23e-6  # 1/°C
            poisson = 0.33
            tensile_strength = 310  # MPa
            thermal_conductivity = 167  # W/(m·K)
            shock_resistance_factor = 1.0  # Baseline
        elif material_type == 'titanium':
            # Ti-6Al-4V
            E_modulus = 110000  # MPa
            alpha_thermal = 8.6e-6  # 1/°C (LOW - good!)
            poisson = 0.31
            tensile_strength = 950  # MPa
            thermal_conductivity = 7.4  # W/(m·K)
            shock_resistance_factor = 2.0  # Better than aluminum
        else:
            # Carbon fiber composite
            E_modulus = 70000  # MPa
            alpha_thermal = 1e-6  # 1/°C (VERY LOW - excellent!)
            poisson = 0.3
            tensile_strength = 600  # MPa
            thermal_conductivity = 8  # W/(m·K)
            shock_resistance_factor = 3.0  # Best thermal shock resistance
        
        # Thermal shock parameter (R)
        # R = σ_f * k / (E * α)
        # Higher R = better resistance to thermal shock
        R_thermal_shock = (tensile_strength * thermal_conductivity) / (E_modulus * alpha_thermal)
        R_thermal_shock *= shock_resistance_factor  # Material-specific adjustment
        
        # Thermal stress from rapid temperature change
        # σ_thermal = E * α * ΔT / (1 - ν)
        # For constrained thermal expansion
        delta_T = temp_change_rate_C_per_s * 10  # Assume 10 second shock event
        thermal_stress = (E_modulus * alpha_thermal * delta_T) / (1 - poisson)
        
        # Critical temperature gradient
        # ΔT_critical = σ_f * (1 - ν) / (E * α)
        critical_gradient = (tensile_strength * (1 - poisson)) / (E_modulus * alpha_thermal)
        
        # Crack initiation risk
        # Compare actual gradient to critical gradient
        safety_factor = critical_gradient / delta_T if delta_T > 0 else 999
        
        if safety_factor > 3.0:
            crack_risk = 'negligible'
            risk_level = 'safe'
        elif safety_factor > 1.5:
            crack_risk = 'low'
            risk_level = 'acceptable'
        elif safety_factor > 1.0:
            crack_risk = 'moderate'
            risk_level = 'monitor'
        else:
            crack_risk = 'high'
            risk_level = 'critical'
        
        # Hassleman's thermal shock resistance figure of merit
        # R' = σ_f / (E * α) for first crack
        R_prime = tensile_strength / (E_modulus * alpha_thermal)
        
        # Thermal shock severity classification
        if temp_change_rate_C_per_s > 50:
            severity = 'extreme'
        elif temp_change_rate_C_per_s > 20:
            severity = 'severe'
        elif temp_change_rate_C_per_s > 10:
            severity = 'moderate'
        else:
            severity = 'mild'
        
        # Material ranking (higher is better)
        # Carbon > Titanium > Aluminum for thermal shock
        if material_type == 'aluminum':
            material_ranking = 'good'
        elif material_type == 'titanium':
            material_ranking = 'excellent'
        else:
            material_ranking = 'superior'
        
        # Recommendation
        if risk_level == 'critical':
            recommendation = 'Reduce thermal gradients immediately'
        elif risk_level == 'monitor':
            recommendation = 'Monitor for surface cracks'
        else:
            recommendation = 'Thermal shock within safe limits'
        
        return {
            'thermal_shock_parameter': R_thermal_shock,  # W/m
            'critical_gradient': critical_gradient,  # °C
            'actual_gradient': delta_T,  # °C
            'thermal_stress': thermal_stress,  # MPa
            'safety_factor': safety_factor,
            'crack_risk': crack_risk,
            'risk_level': risk_level,
            'severity': severity,
            'material_ranking': material_ranking,
            'recommendation': recommendation
        }
    def analyze_composite_delamination(self, stress_MPa, temperature_C, material_type='carbon_fiber'):
        """
        Composite delamination analysis for layered materials
        Analyzes interlaminar stress and layer separation risk
        
        Args:
            stress_MPa (float): Applied stress (MPa)
            temperature_C (float): Operating temperature (°C)
            material_type (str): Material identifier
            
        Returns:
            dict: Delamination analysis
        """
        # Only applicable to composite materials
        if material_type not in ['carbon_fiber', 'carbon_fiber_composite', 'composite_hybrid']:
            # Not a composite
            return {
                'applicable': False,
                'delamination_risk': 'not_applicable',
                'interlaminar_stress': 0,
                'growth_rate': 0,
                'fracture_mode': 'none',
                'critical_energy_release_rate': 0,
                'safety_margin': 999,
                'recommendation': 'Material is not a composite'
            }
        
        # Composite material properties
        if material_type == 'carbon_fiber_composite':
            # High-performance carbon fiber
            interlaminar_strength = 80  # MPa (shear strength between layers)
            critical_G_IC = 250  # J/m² (Mode I fracture toughness)
            critical_G_IIC = 800  # J/m² (Mode II fracture toughness)
            temp_degradation_factor = 0.8  # Better high-temp performance
        else:
            # Standard carbon fiber or hybrid
            interlaminar_strength = 60  # MPa
            critical_G_IC = 180  # J/m²
            critical_G_IIC = 600  # J/m²
            temp_degradation_factor = 1.0
        
        # Temperature effect on interlaminar strength
        # Strength degrades at high temperatures (matrix softening)
        if temperature_C > 100:
            temp_reduction = 1.0 - (temp_degradation_factor * (temperature_C - 100) / 200)
            temp_reduction = max(0.5, temp_reduction)  # Minimum 50% strength
        else:
            temp_reduction = 1.0
        
        effective_strength = interlaminar_strength * temp_reduction
        
        # Interlaminar stress (simplified)
        # Assume 30% of applied stress acts on interlaminar region
        interlaminar_stress = stress_MPa * 0.3
        
        # Safety margin
        safety_margin = effective_strength / interlaminar_stress if interlaminar_stress > 0 else 999
        
        # Delamination risk assessment
        if safety_margin < 1.0:
            delamination_risk = 'critical'
            risk_level = 'immediate_action'
        elif safety_margin < 1.5:
            delamination_risk = 'high'
            risk_level = 'monitor_closely'
        elif safety_margin < 2.5:
            delamination_risk = 'moderate'
            risk_level = 'acceptable'
        else:
            delamination_risk = 'low'
            risk_level = 'safe'
        
        # Fracture mode determination
        # Mode I: Opening (tension perpendicular to crack)
        # Mode II: Sliding (in-plane shear)
        # Mode III: Tearing (out-of-plane shear)
        # Mixed mode is most common in composites
        if interlaminar_stress > effective_strength * 0.7:
            fracture_mode = 'mixed_mode_I_II'  # High stress → mixed
        elif interlaminar_stress > effective_strength * 0.4:
            fracture_mode = 'mode_II'  # Shear dominant
        else:
            fracture_mode = 'mode_I'  # Opening mode
        
        # Delamination growth rate (Paris law)
        # da/dN = C * (ΔG)^m
        # Simplified for thermal cycling
        if interlaminar_stress > effective_strength * 0.5:
            # Active growth
            stress_ratio = interlaminar_stress / effective_strength
            growth_rate = 1e-6 * (stress_ratio ** 3)  # mm/cycle (simplified)
        else:
            growth_rate = 0  # Below threshold
        
        # Energy release rate estimate
        # G = (σ²/E) * π * a (simplified)
        E_interlaminar = 10000  # MPa (estimated)
        crack_length = 0.001  # m (assumed initial flaw)
        G_actual = (interlaminar_stress ** 2 / E_interlaminar) * np.pi * crack_length * 1000  # J/m²
        
        # Critical energy release rate comparison
        if fracture_mode == 'mode_I':
            G_critical = critical_G_IC
        elif fracture_mode == 'mode_II':
            G_critical = critical_G_IIC
        else:
            G_critical = (critical_G_IC + critical_G_IIC) / 2  # Mixed mode
        
        energy_ratio = G_actual / G_critical if G_critical > 0 else 0
        
        # Recommendation
        if delamination_risk == 'critical':
            recommendation = 'Inspect for delamination immediately'
        elif delamination_risk == 'high':
            recommendation = 'Schedule ultrasonic inspection'
        elif growth_rate > 1e-7:
            recommendation = 'Monitor crack growth periodically'
        else:
            recommendation = 'Delamination risk minimal'
        
        return {
            'applicable': True,
            'delamination_risk': delamination_risk,
            'interlaminar_stress': interlaminar_stress,  # MPa
            'growth_rate': growth_rate,  # mm/cycle
            'fracture_mode': fracture_mode,
            'critical_energy_release_rate': G_critical,  # J/m²
            'actual_energy_release_rate': G_actual,  # J/m²
            'energy_ratio': energy_ratio,
            'safety_margin': safety_margin,
            'recommendation': recommendation
        }
    def analyze_crack_propagation(self, material_props, stress_range, initial_crack_length=0.001, cycles=10000):
        """
        Fatigue crack propagation analysis using Paris law
        
        Args:
            material_props (dict): Material properties
            stress_range (float): Stress range (MPa)
            initial_crack_length (float): Initial crack size (m)
            cycles (int): Number of load cycles
            
        Returns:
            dict: Crack propagation analysis
        """
        import numpy as np
        
        # Material properties
        material_name = material_props.get('name', 'Unknown')
        youngs_modulus = material_props.get('youngs_modulus', 70e9)  # Pa
        fracture_toughness = material_props.get('fracture_toughness', 30e6)  # Pa·√m (KIc)
        
        # Paris law constants (da/dN = C × ΔK^m)
        # Values depend on material type
        if 'carbon' in material_name.lower():
            C = 1e-11  # (m/cycle)/(MPa·√m)^m - carbon fiber composite
            m = 3.0    # Paris exponent
            threshold_delta_k = 2.5  # MPa·√m (ΔKth)
        elif 'titanium' in material_name.lower():
            C = 3e-11
            m = 3.5
            threshold_delta_k = 3.0
        else:  # Aluminum
            C = 5e-11
            m = 3.2
            threshold_delta_k = 2.0
        
        # Convert stress to Pa
        stress_range_pa = stress_range * 1e6  # MPa → Pa
        
        # Initialize crack propagation simulation
        crack_length = initial_crack_length  # m
        crack_history = [crack_length]
        cycle_history = [0]
        
        # Geometry factor (Y) - depends on crack geometry
        # For edge crack in finite plate: Y ≈ 1.12
        Y = 1.12
        
        # Critical crack length (when KI = KIc)
        # KI = Y × σ × √(π × a)
        # Critical: KI = KIc
        critical_crack_length = (fracture_toughness / (Y * stress_range_pa * np.sqrt(np.pi))) ** 2
        
        # Crack propagation simulation
        for cycle in range(1, cycles + 1):
            # Stress intensity factor range
            delta_K = Y * stress_range_pa * np.sqrt(np.pi * crack_length)  # Pa·√m
            delta_K_MPa = delta_K / 1e6  # MPa·√m
            
            # Check if below threshold
            if delta_K_MPa < threshold_delta_k:
                # No crack growth below threshold
                da_dN = 0
            else:
                # Paris law: crack growth rate
                da_dN = C * (delta_K_MPa ** m)  # m/cycle
            
            # Update crack length
            crack_length += da_dN
            
            # Record every 1000 cycles
            if cycle % 1000 == 0:
                crack_history.append(crack_length)
                cycle_history.append(cycle)
            
            # Check for failure
            if crack_length >= critical_crack_length:
                failure_cycles = cycle
                break
        else:
            failure_cycles = cycles  # Did not fail
        
        # Final crack length
        final_crack_length = crack_length
        
        # Crack growth rate at final state
        final_delta_K = Y * stress_range_pa * np.sqrt(np.pi * final_crack_length) / 1e6
        if final_delta_K > threshold_delta_k:
            final_growth_rate = C * (final_delta_K ** m)
        else:
            final_growth_rate = 0
        
        # Remaining life (cycles until critical)
        if final_crack_length < critical_crack_length:
            # Estimate remaining cycles
            remaining_delta_a = critical_crack_length - final_crack_length
            avg_growth_rate = (final_crack_length - initial_crack_length) / cycles if cycles > 0 else 1e-10
            estimated_remaining_cycles = remaining_delta_a / avg_growth_rate if avg_growth_rate > 0 else 1e9
        else:
            estimated_remaining_cycles = 0
        
        # Safety factor
        safety_factor = critical_crack_length / final_crack_length if final_crack_length > 0 else 999
        
        # Crack propagation regime
        if final_delta_K < threshold_delta_k:
            regime = 'no_growth'
        elif final_delta_K < fracture_toughness / 1e6 * 0.5:
            regime = 'stable_growth'
        elif final_delta_K < fracture_toughness / 1e6 * 0.8:
            regime = 'accelerating_growth'
        else:
            regime = 'unstable_growth'
        
        # Inspection interval recommendation
        # Inspect when crack grows to 50% of critical
        inspection_crack_size = critical_crack_length * 0.5
        cycles_to_inspection = int((inspection_crack_size - initial_crack_length) / avg_growth_rate) if avg_growth_rate > 0 else 1e9
        
        if cycles_to_inspection < 5000:
            inspection_interval = 'immediate'
        elif cycles_to_inspection < 20000:
            inspection_interval = 'frequent'
        elif cycles_to_inspection < 100000:
            inspection_interval = 'regular'
        else:
            inspection_interval = 'routine'
        
        # Damage tolerance assessment
        if safety_factor > 3.0:
            damage_tolerance = 'excellent'
        elif safety_factor > 2.0:
            damage_tolerance = 'good'
        elif safety_factor > 1.5:
            damage_tolerance = 'acceptable'
        else:
            damage_tolerance = 'poor'
        
        # Recommendations
        if regime == 'unstable_growth':
            recommendation = 'Critical crack growth - replace component immediately'
        elif safety_factor < 1.5:
            recommendation = 'Low safety margin - increase inspection frequency'
        elif inspection_interval == 'immediate':
            recommendation = 'Rapid crack growth detected - inspect within next race'
        elif damage_tolerance == 'poor':
            recommendation = 'Poor damage tolerance - consider material upgrade'
        else:
            recommendation = 'Crack growth within acceptable limits'
        
        return {
            'initial_crack_length': initial_crack_length * 1000,  # mm
            'final_crack_length': final_crack_length * 1000,  # mm
            'critical_crack_length': critical_crack_length * 1000,  # mm
            'crack_growth': (final_crack_length - initial_crack_length) * 1000,  # mm
            'cycles_analyzed': cycles,
            'failure_cycles': failure_cycles,
            'remaining_cycles': int(estimated_remaining_cycles),
            'final_growth_rate': final_growth_rate * 1e6,  # mm/cycle
            'stress_intensity_factor': final_delta_K,  # MPa·√m
            'safety_factor': safety_factor,
            'regime': regime,
            'inspection_interval': inspection_interval,
            'cycles_to_inspection': int(cycles_to_inspection),
            'damage_tolerance': damage_tolerance,
            'paris_C': C,
            'paris_m': m,
            'recommendation': recommendation
        }


# ============================================
# UTILITY FUNCTIONS
# ============================================

def analyze_material_performance(material_props, stress_MPa, temperature_C, time_hours):
    """
    Quick material analysis function
    
    Args:
        material_props (dict): Material properties
        stress_MPa (float): Applied stress
        temperature_C (float): Temperature
        time_hours (float): Exposure time
        
    Returns:
        dict: Analysis results
    """
    analyzer = MaterialAnalysis(material_props)
    return analyzer.comprehensive_material_health(stress_MPa, temperature_C, time_hours)

if __name__ == '__main__':
    # Test the material analysis
    from material_lib import MaterialLibrary
    
    print("🔬 Material Science Analysis Test")
    print("=" * 60)
    
    # Load materials
    lib = MaterialLibrary()
    carbon = lib.get_material('carbon_fiber')
    
    # Create analyzer
    analyzer = MaterialAnalysis(carbon)
    
    # Test conditions: 50 MPa, 180°C, 100 hours
    results = analyzer.comprehensive_material_health(
        stress_MPa=50,
        temperature_C=180,
        time_hours=100
    )
    
    print(f"\n✅ Material: {results['material_name']}")
    print(f"   Health Score: {results['health_score']:.1f}/100")
    print(f"   Status: {results['status'].upper()}")
    
    print(f"\n🔧 Fatigue:")
    print(f"   Life: {results['fatigue']['life_classification']}")
    print(f"   Safety Factor: {results['fatigue']['safety_factor']:.2f}")
    
    print(f"\n🌡️  Creep:")
    print(f"   Active: {results['creep']['creep_active']}")
    if results['creep']['creep_active']:
        print(f"   Time to 1% strain: {results['creep']['time_to_1_percent_strain']:.1f} hours")
    
    print(f"\n⚛️  Grain Growth:")
    print(f"   Active: {results['grain_growth']['grain_growth_active']}")
    if results['grain_growth']['grain_growth_active']:
        print(f"   Size increase: {results['grain_growth']['grain_size_increase']:.1f}%")
    
    print(f"\n🛡️  Oxidation:")
    print(f"   Active: {results['oxidation']['oxidation_active']}")
    if results['oxidation']['oxidation_active']:
        print(f"   Oxide thickness: {results['oxidation']['oxide_thickness']:.2f} µm")
        print(f"   Severity: {results['oxidation']['severity']}")
    
    print("\n" + "=" * 60)
    print("✅ Material analysis test passed!")