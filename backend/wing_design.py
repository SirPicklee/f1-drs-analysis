"""
Wing Design Analysis Module
Analyzes DRS actuation, aerodynamic loads, structural deflection, and optimization
"""

import numpy as np


class WingDesignAnalyzer:
    """Analyzer for F1 wing design characteristics"""
    
    def __init__(self, wing_geometry):
        """
        Initialize wing design analyzer
        
        Args:
            wing_geometry (dict): Wing geometry parameters (chord, span, thickness)
        """
        self.geometry = wing_geometry
        
    def analyze_drs_actuation_mechanism(self, speed_kmh, air_density=1.225, actuation_type='hydraulic'):
        """
        DRS actuation mechanism analysis
        Analyzes opening/closing dynamics, forces, and power requirements
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            air_density (float): Air density (kg/m³)
            actuation_type (str): Type of actuator (hydraulic, electric, pneumatic)
            
        Returns:
            dict: DRS actuation analysis
        """
        # Convert speed to m/s
        velocity = speed_kmh / 3.6
        
        # Wing geometry
        chord = self.geometry['chord']  # m
        span = self.geometry['span']  # m
        wing_area = chord * span  # m²
        
        # DRS flap parameters
        flap_chord_fraction = 0.15  # Flap is 15% of chord
        flap_chord = chord * flap_chord_fraction
        flap_area = flap_chord * span
        
        # Opening angle (typical DRS opening)
        opening_angle = 50  # degrees
        opening_angle_rad = np.radians(opening_angle)
        
        # Dynamic pressure
        q_dynamic = 0.5 * air_density * (velocity ** 2)  # Pa
        
        # Aerodynamic force on flap during opening
        # F = q * A * C_D (drag coefficient ~1.2 for opening flap)
        C_D_flap = 1.2
        aero_force = q_dynamic * flap_area * C_D_flap  # N
        
        # Hinge moment coefficient (typical for trailing edge flap)
        C_hm = -0.15  # Negative means nose-down moment
        hinge_moment = C_hm * q_dynamic * flap_area * flap_chord  # N·m
        
        # Actuation force required (at hinge line)
        # Assume actuator arm = 50% of flap chord
        actuator_arm = flap_chord * 0.5
        force_required = abs(hinge_moment) / actuator_arm if actuator_arm > 0 else 0  # N
        
        # Actuation system properties
        if actuation_type == 'hydraulic':
            max_force = 5000  # N
            actuation_speed = 0.3  # seconds for full opening
            power_consumption = 500  # W (peak)
            reliability_score = 95  # %
        elif actuation_type == 'electric':
            max_force = 3000  # N
            actuation_speed = 0.5  # seconds
            power_consumption = 300  # W
            reliability_score = 92  # %
        else:  # pneumatic
            max_force = 4000  # N
            actuation_speed = 0.2  # seconds
            power_consumption = 400  # W
            reliability_score = 88  # %
        
        # Safety factor
        safety_factor = max_force / force_required if force_required > 0 else 999
        
        # Opening time (kinematic)
        opening_time = actuation_speed
        
        # Closing time (faster due to aerodynamic assist)
        closing_time = opening_time * 0.7  # 30% faster
        
        # Cycle time (open + close)
        cycle_time = opening_time + closing_time
        
        # Mechanical stress on actuator
        actuator_area = 0.001  # m²
        mechanical_stress = force_required / actuator_area  # Pa → MPa
        mechanical_stress_MPa = mechanical_stress / 1e6
        
        # Fatigue life estimate (simplified)
        sigma_ultimate = 500  # MPa (actuator material strength)
        if mechanical_stress_MPa > 0:
            fatigue_cycles = (sigma_ultimate / mechanical_stress_MPa) ** 10
        else:
            fatigue_cycles = 1e9
        
        # Limit to reasonable range
        fatigue_cycles = min(fatigue_cycles, 1e9)
        
        # Performance classification
        if safety_factor > 3.0:
            performance = 'excellent'
        elif safety_factor > 2.0:
            performance = 'good'
        elif safety_factor > 1.2:
            performance = 'acceptable'
        else:
            performance = 'marginal'
        
        # Recommendation
        if safety_factor < 1.5:
            recommendation = 'Increase actuator force capacity'
        elif opening_time > 0.4:
            recommendation = 'Consider faster actuation system'
        else:
            recommendation = 'DRS system within specifications'
        
        return {
            'actuation_type': actuation_type,
            'force_required': force_required,  # N
            'max_force_available': max_force,  # N
            'safety_factor': safety_factor,
            'opening_time': opening_time,  # s
            'closing_time': closing_time,  # s
            'cycle_time': cycle_time,  # s
            'power_consumption': power_consumption,  # W
            'mechanical_stress': mechanical_stress_MPa,  # MPa
            'fatigue_life_cycles': int(fatigue_cycles),
            'reliability_score': reliability_score,  # %
            'performance': performance,
            'recommendation': recommendation,
            'aero_force': aero_force,  # N
            'hinge_moment': abs(hinge_moment)  # N·m
        }
    def analyze_aerodynamic_load_distribution(self, speed_kmh, air_density=1.225, angle_of_attack=5.0):
        """
        Aerodynamic load distribution analysis
        Analyzes pressure distribution, lift/drag forces, spanwise loading
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            air_density (float): Air density (kg/m³)
            angle_of_attack (float): Wing angle of attack (degrees)
            
        Returns:
            dict: Aerodynamic load analysis
        """
        # Convert speed to m/s
        velocity = speed_kmh / 3.6
        
        # Wing geometry
        chord = self.geometry['chord']  # m
        span = self.geometry['span']  # m
        wing_area = chord * span  # m²
        
        # Dynamic pressure
        q_dynamic = 0.5 * air_density * (velocity ** 2)  # Pa
        
        # Aerodynamic coefficients (simplified)
        # C_L = C_L0 + C_L_alpha * alpha
        C_L0 = 0.5  # Base lift coefficient
        C_L_alpha = 0.1  # Lift curve slope (per degree)
        alpha_rad = np.radians(angle_of_attack)
        
        C_L = C_L0 + C_L_alpha * angle_of_attack
        C_D = 0.05 + 0.02 * (angle_of_attack / 10) ** 2  # Drag coefficient
        
        # Total forces
        lift_force = q_dynamic * wing_area * C_L  # N
        drag_force = q_dynamic * wing_area * C_D  # N
        
        # L/D ratio
        ld_ratio = lift_force / drag_force if drag_force > 0 else 999
        
        # Spanwise load distribution (simplified elliptical)
        # Maximum load at center, zero at tips
        num_stations = 10
        y_stations = np.linspace(-span/2, span/2, num_stations)
        
        # Elliptical distribution
        spanwise_loads = []
        for y in y_stations:
            # Elliptical formula: L(y) = L_max * sqrt(1 - (2y/b)^2)
            local_factor = np.sqrt(1 - (2 * y / span) ** 2) if abs(y) < span/2 else 0
            local_load = lift_force * local_factor / (span / num_stations)  # N/m
            spanwise_loads.append({
                'position': y,
                'load_per_meter': local_load
            })
        
        # Center of pressure (xCP/c) - fraction of chord from leading edge
        # For symmetric airfoil at low alpha: ~0.25
        # Moves with angle of attack
        xcp_c = 0.25 - 0.01 * angle_of_attack  # Simplified
        center_of_pressure = xcp_c * chord  # m from leading edge
        
        # Pressure distribution (simplified)
        # Upper surface: suction (negative pressure)
        # Lower surface: positive pressure
        c_p_upper_max = -1.5 * C_L  # Peak suction coefficient
        c_p_lower_max = 0.8 * C_L   # Peak pressure coefficient
        
        pressure_upper = c_p_upper_max * q_dynamic  # Pa
        pressure_lower = c_p_lower_max * q_dynamic  # Pa
        pressure_diff = pressure_lower - pressure_upper  # Pa
        
        # Critical loading zones
        critical_zones = []
        
        # Root bending moment (max stress location)
        root_bending_moment = lift_force * (span / 4)  # N·m (simplified)
        if root_bending_moment > 500:
            critical_zones.append('wing_root')
        
        # Leading edge (stagnation point)
        if pressure_lower > 5000:  # Pa
            critical_zones.append('leading_edge')
        
        # Trailing edge (flow separation risk)
        if angle_of_attack > 12:
            critical_zones.append('trailing_edge')
        
        # DRS hinge line
        hinge_load = lift_force * 0.15  # 15% of chord for DRS flap
        if hinge_load > 300:
            critical_zones.append('drs_hinge')
        
        # Load distribution quality
        # Check if spanwise distribution is efficient
        max_local_load = max([s['load_per_meter'] for s in spanwise_loads])
        avg_local_load = sum([s['load_per_meter'] for s in spanwise_loads]) / len(spanwise_loads)
        distribution_efficiency = (avg_local_load / max_local_load) if max_local_load > 0 else 0
        
        # Distribution quality classification
        if distribution_efficiency > 0.7:
            distribution_quality = 'excellent'
        elif distribution_efficiency > 0.55:
            distribution_quality = 'good'
        elif distribution_efficiency > 0.4:
            distribution_quality = 'acceptable'
        else:
            distribution_quality = 'poor'
        
        # Structural efficiency
        structural_efficiency = ld_ratio / 20  # Normalize to ~1.0 for good designs
        structural_efficiency = min(structural_efficiency, 1.0)
        
        # Recommendations
        if ld_ratio < 10:
            recommendation = 'Reduce drag - optimize wing profile'
        elif angle_of_attack > 15:
            recommendation = 'Reduce angle of attack - stall risk'
        elif len(critical_zones) > 2:
            recommendation = 'Reinforce critical zones'
        else:
            recommendation = 'Load distribution optimal'
        
        return {
            'lift_force': lift_force,  # N
            'drag_force': drag_force,  # N
            'downforce': -lift_force,  # N (negative lift for downforce)
            'ld_ratio': ld_ratio,
            'center_of_pressure': center_of_pressure,  # m from leading edge
            'xcp_chord_fraction': xcp_c,  # fraction of chord
            'pressure_upper_surface': pressure_upper,  # Pa
            'pressure_lower_surface': pressure_lower,  # Pa
            'pressure_differential': pressure_diff,  # Pa
            'root_bending_moment': root_bending_moment,  # N·m
            'spanwise_distribution': spanwise_loads,
            'distribution_quality': distribution_quality,
            'distribution_efficiency': distribution_efficiency,
            'structural_efficiency': structural_efficiency,
            'critical_zones': critical_zones,
            'num_critical_zones': len(critical_zones),
            'recommendation': recommendation,
            'angle_of_attack': angle_of_attack  # degrees
        }
    def optimize_wing_geometry(self, speed_kmh, material_type='carbon_fiber', target='max_downforce', constraints=None):
        """
        Wing geometry optimization
        Finds optimal wing parameters for given objectives
        
        Args:
            speed_kmh (float): Design speed (km/h)
            target (str): Optimization target ('max_downforce', 'max_efficiency', 'balanced')
            constraints (dict): Optional constraints (max_drag, min_downforce, etc.)
            
        Returns:
            dict: Optimal geometry and performance
        """
        if constraints is None:
            constraints = {}
        
        # Current geometry
        current_chord = self.geometry['chord']
        current_span = self.geometry['span']
        
        # Define search space (±30% from baseline)
        chord_range = (current_chord * 0.7, current_chord * 1.3)
        span_range = (current_span * 0.7, current_span * 1.3)
        
        # Material-dependent angle range
        if 'carbon' in material_type.lower():
            angle_range = (2, 20)  # Aggressive - lightweight allows high angles
        elif 'aluminum' in material_type.lower():
            angle_range = (2, 12)  # Conservative - heavier, lower angles
        elif 'titanium' in material_type.lower():
            angle_range = (2, 16)  # Moderate
        else:
            angle_range = (2, 15)  # Default
        
        # Parametric sweep (simplified optimization)
        best_score = -999999
        best_config = None
        
        # Test different configurations
        chord_steps = np.linspace(chord_range[0], chord_range[1], 5)
        span_steps = np.linspace(span_range[0], span_range[1], 5)
        angle_steps = np.linspace(angle_range[0], angle_range[1], 8)
        
        configurations = []
        
        for chord in chord_steps:
            for span in span_steps:
                for angle in angle_steps:
                    # Create temp geometry
                    temp_geom = {'chord': chord, 'span': span, 'thickness': self.geometry['thickness']}
                    temp_analyzer = WingDesignAnalyzer(temp_geom)
                    
                    # Analyze this configuration
                    aero = temp_analyzer.analyze_aerodynamic_load_distribution(
                        speed_kmh=speed_kmh,
                        air_density=1.225,
                        angle_of_attack=angle
                    )
                    
                    # Calculate objective score based on target
                    
                    # Material structural efficiency factor
                    if 'carbon' in material_type.lower():
                        structural_factor = 1.2
                    elif 'aluminum' in material_type.lower():
                        structural_factor = 0.9
                    elif 'titanium' in material_type.lower():
                        structural_factor = 1.1
                    else:
                        structural_factor = 1.0
                    
                    if target == 'max_downforce':
                        # Maximize downforce, penalize excessive drag
                        score = (abs(aero['downforce']) - (aero['drag_force'] * 0.2)) * structural_factor
                    elif target == 'max_efficiency':
                        # Maximize L/D ratio
                        score = aero['ld_ratio'] * structural_factor
                    else:  # balanced
                        # Balance downforce and efficiency
                        score = (abs(aero['downforce']) * 0.6 + aero['ld_ratio'] * 10) * structural_factor
                    
                    # Apply constraints
                    valid = True
                    if 'max_drag' in constraints and aero['drag_force'] > constraints['max_drag']:
                        valid = False
                    if 'min_downforce' in constraints and abs(aero['downforce']) < constraints['min_downforce']:
                        valid = False
                    
                    if valid and score > best_score:
                        best_score = score
                        best_config = {
                            'chord': chord,
                            'span': span,
                            'angle_of_attack': angle,
                            'downforce': abs(aero['downforce']),
                            'drag': aero['drag_force'],
                            'ld_ratio': aero['ld_ratio'],
                            'score': score
                        }
                    
                    configurations.append({
                        'chord': chord,
                        'span': span,
                        'angle': angle,
                        'downforce': abs(aero['downforce']),
                        'drag': aero['drag_force'],
                        'ld_ratio': aero['ld_ratio'],
                        'score': score if valid else -999999
                    })
        
        # Calculate improvements vs baseline
        baseline_area = current_chord * current_span
        optimal_area = best_config['chord'] * best_config['span']
        
        # Baseline performance (5 degree angle)
        baseline_aero = self.analyze_aerodynamic_load_distribution(
            speed_kmh=speed_kmh,
            air_density=1.225,
            angle_of_attack=5.0
        )
        
        downforce_improvement = ((best_config['downforce'] - abs(baseline_aero['downforce'])) / 
                                 abs(baseline_aero['downforce'])) * 100
        
        efficiency_improvement = ((best_config['ld_ratio'] - baseline_aero['ld_ratio']) / 
                                  baseline_aero['ld_ratio']) * 100
        
        # Performance classification
        if downforce_improvement > 20:
            performance = 'excellent'
        elif downforce_improvement > 10:
            performance = 'good'
        elif downforce_improvement > 0:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        # Recommendation
        if best_config['angle_of_attack'] > 15:
            recommendation = 'High angle - risk of stall, consider active control'
        elif best_config['ld_ratio'] < 8:
            recommendation = 'Low efficiency - optimize wing profile'
        elif optimal_area > baseline_area * 1.2:
            recommendation = 'Large wing - check regulation compliance'
        else:
            recommendation = 'Configuration within optimal range'
        
        return {
            'optimal_chord': best_config['chord'],  # m
            'optimal_span': best_config['span'],  # m
            'optimal_angle': best_config['angle_of_attack'],  # degrees
            'optimal_downforce': best_config['downforce'],  # N
            'optimal_drag': best_config['drag'],  # N
            'optimal_ld_ratio': best_config['ld_ratio'],
            'baseline_chord': current_chord,  # m
            'baseline_span': current_span,  # m
            'baseline_downforce': abs(baseline_aero['downforce']),  # N
            'downforce_improvement': downforce_improvement,  # %
            'efficiency_improvement': efficiency_improvement,  # %
            'area_change': ((optimal_area - baseline_area) / baseline_area) * 100,  # %
            'optimization_target': target,
            'performance': performance,
            'recommendation': recommendation,
            'configurations_tested': len(configurations)
        }
    def analyze_structural_deflection(self, speed_kmh, material_props, load_factor=3.0):
        """
        Structural deflection analysis under aerodynamic load
        Analyzes wing bending, twist, and structural integrity
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            material_props (dict): Material properties (Young's modulus, density, etc.)
            load_factor (float): G-force multiplier (1.0 = 1G, 3.0 = 3G cornering)
            
        Returns:
            dict: Deflection analysis
        """
        # Wing geometry
        chord = self.geometry['chord']  # m
        span = self.geometry['span']  # m
        thickness = self.geometry['thickness']  # m
        
        # Get aerodynamic load
        aero = self.analyze_aerodynamic_load_distribution(
            speed_kmh=speed_kmh,
            air_density=1.225,
            angle_of_attack=5.0
        )
        
        # Total load with G-force multiplication
        total_downforce = abs(aero['downforce']) * load_factor  # N
        
        # Material properties
        E = material_props.get('youngs_modulus', 70e9)  # Pa (default: Aluminum)
        density = material_props.get('density', 2700)  # kg/m³
        
        # Second moment of area (I) - simplified rectangular cross-section
        # For a wing: b = span, h = thickness
        I = (span * (thickness ** 3)) / 12  # m⁴
        
        # Maximum bending moment at root (cantilever beam)
        # M = (w * L²) / 2, where w = load per unit length, L = span/2
        load_per_length = total_downforce / span  # N/m
        cantilever_length = span / 2  # Half-span from centerline
        M_max = (load_per_length * (cantilever_length ** 2)) / 2  # N·m
        
        # Maximum bending stress (σ = M*c/I)
        c = thickness / 2  # Distance from neutral axis to outer fiber
        sigma_max = (M_max * c) / I if I > 0 else 0  # Pa → MPa
        sigma_max_MPa = sigma_max / 1e6
        
        # Tip deflection (δ = (w * L⁴) / (8 * E * I))
        # For distributed load on cantilever
        delta_tip = (load_per_length * (cantilever_length ** 4)) / (8 * E * I) if I > 0 else 0  # m
        delta_tip_mm = delta_tip * 1000  # Convert to mm
        
        # Deflection angle at tip (radians)
        deflection_angle_rad = (load_per_length * (cantilever_length ** 3)) / (6 * E * I) if I > 0 else 0
        deflection_angle_deg = np.degrees(deflection_angle_rad)
        
        # Twist angle (simplified torsional analysis)
        # Torsion from drag acting at aerodynamic center
        drag_moment_arm = chord * 0.25  # Quarter-chord
        torque = aero['drag_force'] * drag_moment_arm * load_factor  # N·m
        
        # Polar moment of inertia (simplified for thin-walled section)
        J = (span * (thickness ** 3)) / 3  # m⁴ (simplified)
        G = E / (2 * (1 + 0.3))  # Shear modulus (assuming ν=0.3)
        
        twist_angle_rad = (torque * cantilever_length) / (G * J) if J > 0 else 0
        twist_angle_deg = np.degrees(twist_angle_rad)
        
        # Wing weight
        volume = chord * span * thickness  # m³
        weight = volume * density  # kg
        
        # Structural efficiency (load carried per kg)
        structural_efficiency = total_downforce / weight if weight > 0 else 0  # N/kg
        
        # Safety checks
        material_yield_strength = material_props.get('yield_strength', 280e6)  # Pa (default: Al 7075)
        yield_strength_MPa = material_yield_strength / 1e6
        
        safety_factor = yield_strength_MPa / sigma_max_MPa if sigma_max_MPa > 0 else 999
        
        # Deflection limit (typical F1: <5mm tip deflection)
        deflection_limit_mm = 5.0
        deflection_compliance = (delta_tip_mm / deflection_limit_mm) * 100 if deflection_limit_mm > 0 else 0
        
        # Classification
        if safety_factor < 1.5:
            structural_status = 'critical'
        elif safety_factor < 2.5:
            structural_status = 'marginal'
        elif safety_factor < 4.0:
            structural_status = 'acceptable'
        else:
            structural_status = 'excellent'
        
        if delta_tip_mm > deflection_limit_mm:
            deflection_status = 'excessive'
        elif delta_tip_mm > deflection_limit_mm * 0.8:
            deflection_status = 'high'
        elif delta_tip_mm > deflection_limit_mm * 0.5:
            deflection_status = 'moderate'
        else:
            deflection_status = 'low'
        
        # Recommendations
        if safety_factor < 2.0:
            recommendation = 'Increase thickness or use stronger material'
        elif delta_tip_mm > deflection_limit_mm:
            recommendation = 'Reduce span or increase stiffness'
        elif twist_angle_deg > 2.0:
            recommendation = 'Add torsional stiffeners'
        else:
            recommendation = 'Structure within design limits'
        
        return {
            'tip_deflection': delta_tip_mm,  # mm
            'deflection_angle': deflection_angle_deg,  # degrees
            'twist_angle': twist_angle_deg,  # degrees
            'max_bending_stress': sigma_max_MPa,  # MPa
            'safety_factor': safety_factor,
            'wing_weight': weight,  # kg
            'structural_efficiency': structural_efficiency,  # N/kg
            'deflection_compliance': deflection_compliance,  # % of limit
            'deflection_status': deflection_status,
            'structural_status': structural_status,
            'load_factor': load_factor,
            'total_load': total_downforce,  # N
            'recommendation': recommendation
        }
    def analyze_weight_performance_tradeoff(self, speed_kmh, material_props, design_configs):
        """
        Weight vs Performance trade-off analysis
        Compares different design configurations for optimal balance
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            material_props (dict): Material properties
            design_configs (list): List of design configurations to compare
            
        Returns:
            dict: Trade-off analysis
        """
        # Analyze current configuration
        current_aero = self.analyze_aerodynamic_load_distribution(
            speed_kmh=speed_kmh,
            air_density=1.225,
            angle_of_attack=5.0
        )
        
        current_deflection = self.analyze_structural_deflection(
            speed_kmh=speed_kmh,
            material_props=material_props,
            load_factor=3.0
        )
        
        current_weight = current_deflection['wing_weight']
        current_downforce = abs(current_aero['downforce'])
        
        # Define weight scenarios
        scenarios = []
        
        # Scenario 1: Ultra-light (70% baseline thickness)
        ultra_light_thickness = self.geometry['thickness'] * 0.7
        ultra_light_weight = current_weight * 0.7
        ultra_light_downforce = current_downforce * 0.95  # Slightly reduced stiffness
        ultra_light_safety = current_deflection['safety_factor'] * 0.6
        
        scenarios.append({
            'name': 'Ultra-Light',
            'weight': ultra_light_weight,
            'downforce': ultra_light_downforce,
            'safety_factor': ultra_light_safety,
            'power_to_weight': ultra_light_downforce / ultra_light_weight,
            'weight_saving': ((current_weight - ultra_light_weight) / current_weight) * 100
        })
        
        # Scenario 2: Baseline (current)
        scenarios.append({
            'name': 'Baseline',
            'weight': current_weight,
            'downforce': current_downforce,
            'safety_factor': current_deflection['safety_factor'],
            'power_to_weight': current_downforce / current_weight,
            'weight_saving': 0.0
        })
        
        # Scenario 3: Reinforced (130% baseline thickness)
        reinforced_thickness = self.geometry['thickness'] * 1.3
        reinforced_weight = current_weight * 1.3
        reinforced_downforce = current_downforce * 1.02  # Slightly improved stiffness
        reinforced_safety = current_deflection['safety_factor'] * 1.8
        
        scenarios.append({
            'name': 'Reinforced',
            'weight': reinforced_weight,
            'downforce': reinforced_downforce,
            'safety_factor': reinforced_safety,
            'power_to_weight': reinforced_downforce / reinforced_weight,
            'weight_saving': ((current_weight - reinforced_weight) / current_weight) * 100
        })
        
        # Find optimal based on power-to-weight ratio
        best_scenario = max(scenarios, key=lambda x: x['power_to_weight'])
        
        # Material comparison factor
        density = material_props.get('density', 2700)
        
        if density < 2000:  # Carbon fiber range
            material_efficiency = 'excellent'
            material_rating = 5
        elif density < 3000:  # Aluminum range
            material_efficiency = 'good'
            material_rating = 3
        elif density < 5000:  # Titanium range
            material_efficiency = 'moderate'
            material_rating = 4
        else:
            material_efficiency = 'poor'
            material_rating = 2
        
        # Performance index (downforce per kg)
        performance_index = current_downforce / current_weight
        
        # Weight penalty (aerodynamic drag from structural mass)
        # Heavier wings need stronger mounts → parasitic drag
        weight_penalty_N = current_weight * 0.5  # ~0.5N drag per kg
        net_performance = current_downforce - weight_penalty_N
        
        # Optimization recommendation
        if best_scenario['name'] == 'Ultra-Light' and best_scenario['safety_factor'] > 2.0:
            recommendation = 'Reduce weight - safety margin allows lightweighting'
        elif best_scenario['name'] == 'Reinforced':
            recommendation = 'Reinforce structure - safety factor too low'
        elif performance_index < 1000:
            recommendation = 'Improve material efficiency - low downforce/weight ratio'
        else:
            recommendation = 'Current design well-balanced'
        
        # Trade-off classification
        if performance_index > 1500:
            tradeoff_rating = 'optimal'
        elif performance_index > 1200:
            tradeoff_rating = 'good'
        elif performance_index > 900:
            tradeoff_rating = 'acceptable'
        else:
            tradeoff_rating = 'poor'
        
        return {
            'current_weight': current_weight,  # kg
            'current_downforce': current_downforce,  # N
            'performance_index': performance_index,  # N/kg
            'weight_penalty': weight_penalty_N,  # N
            'net_performance': net_performance,  # N
            'material_efficiency': material_efficiency,
            'material_rating': material_rating,
            'best_scenario': best_scenario['name'],
            'best_scenario_weight': best_scenario['weight'],
            'best_scenario_downforce': best_scenario['downforce'],
            'best_scenario_power_to_weight': best_scenario['power_to_weight'],
            'weight_saving_potential': abs(best_scenario['weight_saving']),  # %
            'tradeoff_rating': tradeoff_rating,
            'recommendation': recommendation,
            'scenarios': scenarios
        }
    def analyze_flow_separation(self, speed_kmh, angle_of_attack, surface_roughness=0.001, temperature_celsius=25.0):
        """
        Flow separation analysis - identifies separation points and stall risk
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            angle_of_attack (float): Wing angle of attack (degrees)
            surface_roughness (float): Surface roughness (mm)
            temperature_celsius (float): Air temperature (°C)
            
        Returns:
            dict: Flow separation analysis
        """
        import numpy as np
        
        # Convert speed to m/s
        speed_ms = speed_kmh / 3.6
        
        # Reynolds number - temperature dependent
        chord = self.geometry['chord']  # m
        
        # Convert temperature to Kelvin
        temp_kelvin = temperature_celsius + 273.15
        
        # Kinematic viscosity - Sutherland's formula
        T_ref = 288.15  # K (15°C reference)
        nu_ref = 1.46e-5  # m²/s at reference
        S = 110.4  # Sutherland's constant
        
        kinematic_viscosity = nu_ref * ((temp_kelvin / T_ref) ** 1.5) * ((T_ref + S) / (temp_kelvin + S))
        
        # Air density (temperature dependent)
        # ρ = P / (R × T), assuming sea level pressure
        P = 101325  # Pa (sea level)
        R_specific = 287.05  # J/(kg·K) for air
        air_density = P / (R_specific * temp_kelvin)
        
        Re = (speed_ms * chord) / kinematic_viscosity
        
        # Critical angle for separation (depends on Re and surface)
        # Smooth surface: ~15°, Rough surface: ~12°
        roughness_factor = 1.0 - (surface_roughness / 0.01)  # 0-1 scale
        critical_angle_base = 15.0  # degrees
        critical_angle = critical_angle_base * roughness_factor
        
        # Angle margin to stall
        angle_margin = critical_angle - angle_of_attack
        
        # Separation location (% chord from leading edge)
        # Low AoA: separation near trailing edge (~90%)
        # High AoA: separation moves forward
        if angle_of_attack < 5:
            separation_location = 0.95  # 95% chord
        elif angle_of_attack < 10:
            separation_location = 0.85 - (angle_of_attack - 5) * 0.05
        elif angle_of_attack < critical_angle:
            separation_location = 0.60 - (angle_of_attack - 10) * 0.08
        else:
            separation_location = 0.30  # Fully separated
        
        # Pressure recovery factor (how well flow reattaches)
        if separation_location > 0.85:
            pressure_recovery = 0.95  # Good recovery
        elif separation_location > 0.60:
            pressure_recovery = 0.75 - (0.85 - separation_location) * 0.5
        else:
            pressure_recovery = 0.30  # Poor recovery
        
        # Turbulent intensity (% of freestream velocity)
        turbulent_intensity = 0.5 + (angle_of_attack / critical_angle) * 5.0  # 0.5-5.5%
        
        # Separation type
        if separation_location > 0.90:
            separation_type = 'trailing_edge_separation'
            flow_regime = 'attached'
        elif separation_location > 0.70:
            separation_type = 'partial_separation'
            flow_regime = 'transitional'
        elif separation_location > 0.40:
            separation_type = 'leading_edge_separation'
            flow_regime = 'separated'
        else:
            separation_type = 'full_stall'
            flow_regime = 'stalled'
        
        # Lift loss due to separation
        ideal_cl = 0.1 * angle_of_attack  # Linear theory
        actual_cl = ideal_cl * pressure_recovery
        lift_loss_pct = ((ideal_cl - actual_cl) / ideal_cl) * 100 if ideal_cl > 0 else 0
        
        # Drag increase due to separation
        profile_drag_base = 0.008  # Clean wing
        separation_drag = 0.02 * (1.0 - pressure_recovery)
        total_drag_coeff = profile_drag_base + separation_drag
        drag_increase_pct = (separation_drag / profile_drag_base) * 100
        
        # Stall risk classification
        if angle_margin > 5.0:
            stall_risk = 'low'
        elif angle_margin > 2.0:
            stall_risk = 'moderate'
        elif angle_margin > 0:
            stall_risk = 'high'
        else:
            stall_risk = 'critical'
        
        # Recommendations
        if stall_risk == 'critical':
            recommendation = 'Reduce angle of attack immediately - stall imminent'
        elif stall_risk == 'high':
            recommendation = 'Reduce angle or add vortex generators'
        elif separation_location < 0.70:
            recommendation = 'Flow partially separated - consider boundary layer control'
        elif turbulent_intensity > 3.0:
            recommendation = 'High turbulence - smooth surface or reduce AoA'
        else:
            recommendation = 'Flow well-attached, optimal configuration'
        
        return {
            'reynolds_number': Re,
            'critical_angle': critical_angle,  # degrees
            'angle_margin': angle_margin,  # degrees to stall
            'separation_location': separation_location,  # fraction of chord
            'separation_type': separation_type,
            'flow_regime': flow_regime,
            'pressure_recovery': pressure_recovery,  # 0-1
            'turbulent_intensity': turbulent_intensity,  # %
            'lift_loss': lift_loss_pct,  # %
            'drag_increase': drag_increase_pct,  # %
            'stall_risk': stall_risk,
            'recommendation': recommendation
        }
    def analyze_vortex_generation(self, speed_kmh, downforce, span, temperature_celsius=25.0, surface_roughness=0.001, angle_of_attack=5.0):
        """
        Vortex generation analysis - wingtip vortices and induced drag
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            downforce (float): Total downforce (N)
            span (float): Wing span (m)
            temperature_celsius (float): Air temperature (°C)
            surface_roughness (float): Surface roughness (mm)
            angle_of_attack (float): Wing angle of attack (degrees)
            
        Returns:
            dict: Vortex generation analysis
        """
        import numpy as np
        
        # Convert speed to m/s
        speed_ms = speed_kmh / 3.6
        
        # Air properties (temperature dependent)
        temp_kelvin = temperature_celsius + 273.15
        P = 101325  # Pa
        R_specific = 287.05  # J/(kg·K)
        air_density = P / (R_specific * temp_kelvin)
        
        # Lift coefficient from downforce
        S = self.geometry['chord'] * span  # Wing area
        dynamic_pressure = 0.5 * air_density * (speed_ms ** 2)
        CL = abs(downforce) / (dynamic_pressure * S) if dynamic_pressure > 0 else 0
        
        # Aspect ratio
        aspect_ratio = (span ** 2) / S
        
        # Induced drag coefficient (Prandtl lifting line theory)
        e = 0.85  # Oswald efficiency factor (typical for F1 wings)
        CDi = (CL ** 2) / (np.pi * aspect_ratio * e)
        
        # Induced drag force
        induced_drag = CDi * dynamic_pressure * S  # N
        
        # Vortex circulation (Gamma)
        # From Kutta-Joukowski: L = ρ × V × Γ × span
        circulation = abs(downforce) / (air_density * speed_ms * span) if (air_density * speed_ms * span) > 0 else 0  # m²/s
        
        # Vortex core radius (empirical)
        # Typically 3-5% of span
        base_core_radius = 0.04 * span  # m
        
        # Surface roughness effect - rough surfaces create larger cores
        roughness_factor = 1.0 + (surface_roughness / 0.002)  # 0.002mm reference
        
        # Angle of attack effect - higher AoA creates tighter cores
        aoa_factor = 1.0 - (angle_of_attack / 20.0) * 0.2  # 20% reduction at 20° AoA
        
        core_radius = base_core_radius * roughness_factor * aoa_factor  # m
        
        # Maximum tangential velocity in vortex core
        if core_radius > 0:
            v_theta_max = circulation / (2 * np.pi * core_radius)  # m/s
        else:
            v_theta_max = 0
        
        # Vortex strength classification (AoA dependent)
        # Higher AoA creates stronger vortices
        aoa_multiplier = 1.0 + (angle_of_attack / 15.0)  # +67% at 15° AoA
        effective_circulation = circulation * aoa_multiplier
        
        if effective_circulation > 12.0:
            vortex_strength = 'very_strong'
        elif effective_circulation > 6.0:
            vortex_strength = 'strong'
        elif effective_circulation > 3.0:
            vortex_strength = 'moderate'
        else:
            vortex_strength = 'weak'
        
        # Downwash angle at quarter-span
        # w = (Γ) / (4πb) × (geometric factor)
        downwash_angle = np.degrees(circulation / (2 * np.pi * speed_ms * span)) if speed_ms > 0 else 0  # degrees
        
        # Vortex breakdown distance (where vortex becomes unstable)
        # Empirical: breakdown occurs at x/b ≈ 10-15 for strong vortices
        swirl_number = v_theta_max / speed_ms if speed_ms > 0 else 0
        if swirl_number > 0.6:
            breakdown_distance = 8 * span  # Early breakdown
        elif swirl_number > 0.4:
            breakdown_distance = 12 * span
        else:
            breakdown_distance = 18 * span  # Stable vortex
        
        # Trailing vortex persistence (how long vortex remains)
        # High-downforce wings create persistent vortices
        reynolds_vortex = (v_theta_max * core_radius) / (1.5e-5)  # Vortex Re
        
        if reynolds_vortex > 1e5:
            persistence = 'very_high'
            persistence_distance = breakdown_distance * 1.5
        elif reynolds_vortex > 5e4:
            persistence = 'high'
            persistence_distance = breakdown_distance * 1.2
        elif reynolds_vortex > 1e4:
            persistence = 'moderate'
            persistence_distance = breakdown_distance
        else:
            persistence = 'low'
            persistence_distance = breakdown_distance * 0.7
        
        # Induced drag percentage of total drag
        profile_drag_coeff = 0.015  # Typical F1 wing
        total_drag_coeff = profile_drag_coeff + CDi
        induced_drag_percentage = (CDi / total_drag_coeff) * 100
        
        # Efficiency metrics
        lift_to_drag_induced = CL / CDi if CDi > 0 else 999
        span_efficiency = e * 100  # As percentage
        
        # Vortex hazard assessment (for following cars)
        if vortex_strength == 'very_strong' and persistence == 'very_high':
            hazard_level = 'severe'
        elif vortex_strength in ['very_strong', 'strong'] and persistence in ['very_high', 'high']:
            hazard_level = 'high'
        elif vortex_strength == 'moderate':
            hazard_level = 'moderate'
        else:
            hazard_level = 'low'
        
        # Recommendations
        if induced_drag_percentage > 60:
            recommendation = 'Induced drag dominant - increase aspect ratio or add winglets'
        elif vortex_strength == 'very_strong' and hazard_level == 'severe':
            recommendation = 'Very strong vortices - consider vortex control devices'
        elif span_efficiency < 80:
            recommendation = 'Low span efficiency - optimize wing geometry'
        else:
            recommendation = 'Vortex characteristics within acceptable range'
        
        return {
            'circulation': circulation,  # m²/s
            'vortex_strength': vortex_strength,
            'core_radius': core_radius * 1000,  # mm
            'max_tangential_velocity': v_theta_max,  # m/s
            'induced_drag': induced_drag,  # N
            'induced_drag_coefficient': CDi,
            'induced_drag_percentage': induced_drag_percentage,  # %
            'downwash_angle': downwash_angle,  # degrees
            'breakdown_distance': breakdown_distance,  # m
            'persistence': persistence,
            'persistence_distance': persistence_distance,  # m
            'lift_to_drag_induced': lift_to_drag_induced,
            'span_efficiency': span_efficiency,  # %
            'hazard_level': hazard_level,
            'recommendation': recommendation
        }
    def analyze_ground_effect(self, speed_kmh, ground_clearance, wing_angle, temperature_celsius=25.0):
        """
        Ground effect analysis - downforce amplification near ground
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            ground_clearance (float): Distance from wing to ground (m)
            wing_angle (float): Wing angle of attack (degrees)
            temperature_celsius (float): Air temperature (°C)
            
        Returns:
            dict: Ground effect analysis
        """
        import numpy as np
        
        # Convert speed to m/s
        speed_ms = speed_kmh / 3.6
        
        # Air properties
        temp_kelvin = temperature_celsius + 273.15
        P = 101325  # Pa
        R_specific = 287.05  # J/(kg·K)
        air_density = P / (R_specific * temp_kelvin)
        
        # Wing geometry
        chord = self.geometry['chord']  # m
        span = self.geometry['span']  # m
        S = chord * span  # Wing area
        
        # Dimensionless ground clearance (h/c ratio)
        # h/c < 0.5 → Strong ground effect
        # h/c > 1.5 → Negligible ground effect
        h_over_c = ground_clearance / chord
        
        # Ground effect amplification factor
        # Based on potential flow theory + empirical corrections
        if h_over_c < 0.1:
            # Very close to ground - extreme amplification
            ground_effect_factor = 2.5 + (0.1 - h_over_c) * 15.0
        elif h_over_c < 0.5:
            # Strong ground effect zone
            ground_effect_factor = 1.5 + (0.5 - h_over_c) * 2.5
        elif h_over_c < 1.0:
            # Moderate ground effect
            ground_effect_factor = 1.0 + (1.0 - h_over_c) * 1.0
        else:
            # Weak/no ground effect
            ground_effect_factor = 1.0 + np.exp(-(h_over_c - 1.0))
        
        # Base lift coefficient (without ground effect)
        CL_base = 0.1 * wing_angle  # Simplified
        
        # Ground effect enhanced lift coefficient
        CL_ground = CL_base * ground_effect_factor
        
        # Dynamic pressure
        q = 0.5 * air_density * (speed_ms ** 2)
        
        # Downforce calculation
        downforce_base = CL_base * q * S
        downforce_ground = CL_ground * q * S
        downforce_increase = downforce_ground - downforce_base
        downforce_increase_pct = (downforce_increase / downforce_base) * 100 if downforce_base > 0 else 0
        
        # Induced drag reduction (benefit of ground effect)
        # Ground effect reduces induced drag by limiting vortex formation
        drag_reduction_factor = 1.0 - (ground_effect_factor - 1.0) * 0.3  # 30% max reduction
        
        # Ground effect regime classification
        if h_over_c < 0.2:
            regime = 'extreme_ground_effect'
        elif h_over_c < 0.5:
            regime = 'strong_ground_effect'
        elif h_over_c < 1.0:
            regime = 'moderate_ground_effect'
        elif h_over_c < 1.5:
            regime = 'weak_ground_effect'
        else:
            regime = 'free_stream'
        
        # Ride height sensitivity (∂CL/∂h)
        # How sensitive is downforce to ride height changes?
        if h_over_c < 0.3:
            sensitivity = 'very_high'  # Aggressive pitch → big downforce loss
            sensitivity_coefficient = -8.0  # ∂CL/∂h per chord length
        elif h_over_c < 0.6:
            sensitivity = 'high'
            sensitivity_coefficient = -3.5
        elif h_over_c < 1.0:
            sensitivity = 'moderate'
            sensitivity_coefficient = -1.2
        else:
            sensitivity = 'low'
            sensitivity_coefficient = -0.3
        
        # Porpoising risk (oscillation in ground effect)
        # Occurs when downforce stiffens suspension → lowers car → more downforce
        if h_over_c < 0.15 and ground_effect_factor > 2.0:
            porpoising_risk = 'critical'
        elif h_over_c < 0.25 and ground_effect_factor > 1.8:
            porpoising_risk = 'high'
        elif h_over_c < 0.4:
            porpoising_risk = 'moderate'
        else:
            porpoising_risk = 'low'
        
        # Floor sealing effectiveness
        # How well does wing seal air underneath?
        if h_over_c < 0.15:
            sealing_effectiveness = 0.95  # Excellent seal
        elif h_over_c < 0.4:
            sealing_effectiveness = 0.75 - (h_over_c - 0.15) * 0.6
        else:
            sealing_effectiveness = 0.50  # Poor seal
        
        # Stall risk in ground effect
        # Ground proximity can trigger stall at lower AoA
        critical_angle_ground = 15.0 - (ground_effect_factor - 1.0) * 5.0  # Reduced critical angle
        stall_margin_ground = critical_angle_ground - wing_angle
        
        if stall_margin_ground < 2.0:
            stall_risk = 'high'
        elif stall_margin_ground < 5.0:
            stall_risk = 'moderate'
        else:
            stall_risk = 'low'
        
        # Performance metrics
        efficiency_gain = downforce_increase_pct / (100 - drag_reduction_factor * 100) if drag_reduction_factor < 1.0 else 0
        
        # Recommendations
        if porpoising_risk == 'critical':
            recommendation = 'Critical porpoising risk - increase ride height immediately'
        elif h_over_c < 0.1:
            recommendation = 'Extremely low clearance - bottoming out risk, increase ride height'
        elif sensitivity == 'very_high':
            recommendation = 'Very sensitive to ride height - ensure stable suspension'
        elif regime == 'free_stream':
            recommendation = 'No ground effect benefit - lower ride height for more downforce'
        elif efficiency_gain > 1.5:
            recommendation = 'Optimal ground effect zone - maintain current setup'
        else:
            recommendation = 'Ground effect active, setup acceptable'
                    
        return {
            'ground_clearance': ground_clearance * 1000,
            'h_over_c_ratio': h_over_c,
            'ground_effect_factor': ground_effect_factor,
            'regime': regime,
            'downforce_base': abs(downforce_base),
            'downforce_ground': abs(downforce_ground),
            'downforce_increase': abs(downforce_increase),
            'downforce_increase_pct': downforce_increase_pct,
            'drag_reduction_factor': drag_reduction_factor,
            'sensitivity': sensitivity,
            'sensitivity_coefficient': sensitivity_coefficient,
            'porpoising_risk': porpoising_risk,
            'sealing_effectiveness': sealing_effectiveness * 100,
            'critical_angle_ground': critical_angle_ground,
            'stall_margin': stall_margin_ground,
            'stall_risk': stall_risk,
            'efficiency_gain': efficiency_gain,
            'recommendation': recommendation
        }
    def analyze_wake_turbulence(self, speed_kmh, downforce, vortex_circulation, following_distance=10.0, temperature_celsius=25.0):
        """
        Wake turbulence analysis - impact on following car
        
        Args:
            speed_kmh (float): Vehicle speed (km/h)
            downforce (float): Total downforce (N)
            vortex_circulation (float): Vortex circulation strength (m²/s)
            following_distance (float): Distance to following car (m)
            temperature_celsius (float): Air temperature (°C)
            
        Returns:
            dict: Wake turbulence analysis
        """
        import numpy as np
        
        # Convert speed to m/s
        speed_ms = speed_kmh / 3.6
        
        # Air properties
        temp_kelvin = temperature_celsius + 273.15
        P = 101325  # Pa
        R_specific = 287.05  # J/(kg·K)
        air_density = P / (R_specific * temp_kelvin)
        
        # Wing geometry
        span = self.geometry['span']  # m
        chord = self.geometry['chord']  # m
        
        # Wake width (expands behind wing)
        # Initial wake width ≈ span
        # Expansion rate ~ 0.1 radians (typical for turbulent wake)
        wake_expansion_angle = 0.1  # radians
        wake_width = span + 2 * following_distance * np.tan(wake_expansion_angle / 2)
        
        # Wake velocity deficit
        # Momentum theory: ΔV/V ≈ (Thrust) / (ρ × V² × A)
        # For wings: drag creates velocity deficit
        drag_force = downforce * 0.15  # Approximation: drag ≈ 15% of downforce
        wake_area = wake_width * span  # m²
        
        if speed_ms > 0 and wake_area > 0:
            velocity_deficit_ratio = drag_force / (air_density * (speed_ms ** 2) * wake_area)
            velocity_deficit = velocity_deficit_ratio * speed_ms  # m/s
        else:
            velocity_deficit_ratio = 0
            velocity_deficit = 0
        
        # Turbulence intensity in wake
        # Near wake (< 5 spans): very high turbulence
        # Far wake (> 20 spans): moderate turbulence
        normalized_distance = following_distance / span
        
        if normalized_distance < 2:
            turbulence_intensity = 15.0 + (2.0 - normalized_distance) * 10.0  # 15-25%
            wake_region = 'near_wake'
        elif normalized_distance < 10:
            turbulence_intensity = 8.0 + (10.0 - normalized_distance) * 0.875  # 8-15%
            wake_region = 'transition_wake'
        else:
            turbulence_intensity = 3.0 + 15.0 * np.exp(-normalized_distance / 10.0)  # 3-8%
            wake_region = 'far_wake'
        
        # Downforce loss for following car
        # Strong wake → less clean air → reduced downforce
        if normalized_distance < 1:
            downforce_loss_pct = 35.0 + (1.0 - normalized_distance) * 20.0  # 35-55%
        elif normalized_distance < 3:
            downforce_loss_pct = 20.0 + (3.0 - normalized_distance) * 7.5  # 20-35%
        elif normalized_distance < 10:
            downforce_loss_pct = 5.0 + (10.0 - normalized_distance) * 2.14  # 5-20%
        else:
            downforce_loss_pct = 2.0 + 10.0 * np.exp(-normalized_distance / 8.0)  # 2-5%
        
        # Drag reduction (slipstream benefit)
        # Close following → significant drag reduction
        if normalized_distance < 1.5:
            drag_reduction_pct = 25.0 + (1.5 - normalized_distance) * 10.0  # 25-35%
        elif normalized_distance < 5:
            drag_reduction_pct = 10.0 + (5.0 - normalized_distance) * 4.29  # 10-25%
        elif normalized_distance < 15:
            drag_reduction_pct = 3.0 + (15.0 - normalized_distance) * 0.7  # 3-10%
        else:
            drag_reduction_pct = 1.0 + 5.0 * np.exp(-normalized_distance / 10.0)  # 1-3%
        
        # Vortex interaction
        # Strong vortices create lateral forces on following car
        vortex_strength_category = 'weak'
        if vortex_circulation > 10.0:
            vortex_strength_category = 'very_strong'
            lateral_force_factor = 1.5
        elif vortex_circulation > 5.0:
            vortex_strength_category = 'strong'
            lateral_force_factor = 1.2
        elif vortex_circulation > 2.0:
            vortex_strength_category = 'moderate'
            lateral_force_factor = 1.0
        else:
            lateral_force_factor = 0.5
        
        # Lateral destabilization force (estimated)
        lateral_force = lateral_force_factor * 50.0 * np.exp(-normalized_distance / 5.0)  # N
        
        # Overtaking difficulty assessment
        # Balance: drag reduction (good) vs downforce loss (bad)
        overtaking_advantage = drag_reduction_pct - downforce_loss_pct
        
        if overtaking_advantage > 5:
            overtaking_difficulty = 'easy'
        elif overtaking_advantage > -5:
            overtaking_difficulty = 'moderate'
        elif overtaking_advantage > -15:
            overtaking_difficulty = 'difficult'
        else:
            overtaking_difficulty = 'very_difficult'
        
        # DRS effectiveness in wake
        # DRS more effective in clean air than in wake
        if turbulence_intensity > 15:
            drs_effectiveness = 0.65  # 65% of normal effectiveness
        elif turbulence_intensity > 10:
            drs_effectiveness = 0.78
        elif turbulence_intensity > 5:
            drs_effectiveness = 0.90
        else:
            drs_effectiveness = 0.98
        
        # Optimal following distance
        # Trade-off between slipstream and downforce loss
        if downforce_loss_pct < 15 and drag_reduction_pct > 15:
            optimal_zone = True
            optimal_distance_recommendation = 'Current distance optimal for overtaking'
        elif downforce_loss_pct > 30:
            optimal_zone = False
            optimal_distance_recommendation = 'Too close - increase distance to regain downforce'
        elif drag_reduction_pct < 10:
            optimal_zone = False
            optimal_distance_recommendation = 'Too far - close gap for slipstream benefit'
        else:
            optimal_zone = False
            optimal_distance_recommendation = 'Adjust distance for better balance'
        
        # Wake persistence (how long turbulence lasts)
        reynolds_wake = (speed_ms * span) / (1.5e-5)
        if reynolds_wake > 1e6:
            wake_persistence = 'very_long'
            persistence_time = 3.5  # seconds
        elif reynolds_wake > 5e5:
            wake_persistence = 'long'
            persistence_time = 2.5
        elif reynolds_wake > 1e5:
            wake_persistence = 'moderate'
            persistence_time = 1.5
        else:
            wake_persistence = 'short'
            persistence_time = 0.8
        
        # Safety classification
        if turbulence_intensity > 20 and lateral_force > 100:
            safety_rating = 'hazardous'
        elif turbulence_intensity > 15 and lateral_force > 75:
            safety_rating = 'high_risk'
        elif turbulence_intensity > 10:
            safety_rating = 'moderate_risk'
        else:
            safety_rating = 'safe'
        
        # Recommendations
        if safety_rating == 'hazardous':
            recommendation = 'Dangerous turbulence - increase following distance immediately'
        elif overtaking_difficulty == 'very_difficult' and not optimal_zone:
            recommendation = 'Poor overtaking position - adjust distance or wait for DRS zone'
        elif optimal_zone:
            recommendation = 'Optimal slipstream position - prepare for overtaking maneuver'
        elif downforce_loss_pct > 25:
            recommendation = 'Significant downforce loss - risk of understeer, back off slightly'
        else:
            recommendation = 'Acceptable following conditions'
        
        return {
            'following_distance': following_distance,  # m
            'normalized_distance': normalized_distance,  # spans
            'wake_region': wake_region,
            'wake_width': wake_width,  # m
            'velocity_deficit': velocity_deficit,  # m/s
            'velocity_deficit_pct': velocity_deficit_ratio * 100,  # %
            'turbulence_intensity': turbulence_intensity,  # %
            'downforce_loss': downforce_loss_pct,  # %
            'drag_reduction': drag_reduction_pct,  # %
            'lateral_force': lateral_force,  # N
            'overtaking_advantage': overtaking_advantage,  # %
            'overtaking_difficulty': overtaking_difficulty,
            'drs_effectiveness': drs_effectiveness * 100,  # %
            'optimal_zone': optimal_zone,
            'wake_persistence': wake_persistence,
            'persistence_time': persistence_time,  # seconds
            'safety_rating': safety_rating,
            'recommendation': recommendation,
            'optimal_distance_recommendation': optimal_distance_recommendation
        }
        
    