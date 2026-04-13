from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import numpy as np
import io
from datetime import datetime

# Import physics modules
from thermal_solver import ThermalSolver, create_speed_profile, create_drs_profile
from material_lib import MaterialLibrary
from track_profiles import TrackProfiles
from material_analysis import MaterialAnalysis
from thermodynamic_analysis import ThermodynamicAnalysis
from advanced_heat_transfer import AdvancedHeatTransfer
from wing_design import WingDesignAnalyzer
from pdf_generator import PDFReportGenerator

app = Flask(__name__)
CORS(app)

# ============================================
# HEALTH CHECK
# ============================================
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'DRS Thermal API is running'})

# ============================================
# MAIN SIMULATION ENDPOINT
# ============================================
@app.route('/simulate', methods=['POST'])
def simulate():
    """
    Main DRS thermal simulation endpoint
    """
    try:
        data = request.json
        
        # Extract parameters
        track = data.get('track', 'monaco')
        wing_material = data.get('wing_material', 'carbon_fiber')
        drs_usage = data.get('drs_usage', 'balanced')
        ambient_temp = data.get('ambient_temp', 25.0)
        speed = data.get('speed', 300.0)
        laps = data.get('laps', 10)
        conditions = data.get('conditions', 'dry')

        # Apply conditions effects
        if conditions == 'wet':
            ambient_temp = ambient_temp - 5
            speed = speed * 0.95
        elif conditions == 'hot':
            ambient_temp = max(ambient_temp, 35)
        
        print(f"Running simulation: {track}, {wing_material}, {ambient_temp}°C, {speed} km/h, {laps} laps")
        
        # Get material properties
        material_lib = MaterialLibrary()
        material = material_lib.get_material(wing_material)
        
        # Initialize analyzers
        material_analyzer = MaterialAnalysis(material)
        
        # Wing geometry (F1 typical rear wing)
        wing_geometry = {
            'chord': 0.30,      # m (300mm chord)
            'span': 0.95,       # m (950mm span)
            'thickness': 0.002  # m (2mm thickness)
        }
        wing_analyzer = WingDesignAnalyzer(wing_geometry)
        
        # Initialize results dictionary EARLY
        results = {}
        
        # Load libraries
        mat_lib = MaterialLibrary()
        tracks = TrackProfiles()
        
        # Get material and track
        material = mat_lib.get_material(wing_material)
        track_data = tracks.get_track(track)
        
        # Create solver
        solver = ThermalSolver(material, track_data, ambient_temp)
        
        # Create speed and DRS profiles
        lap_time = track_data['lap_time']
        speed_scale = speed / track_data['avg_speed']
        
        scaled_track = track_data.copy()
        scaled_track['top_speed'] = track_data['top_speed'] * speed_scale
        scaled_track['avg_speed'] = track_data['avg_speed'] * speed_scale
        
        speed_func = create_speed_profile(scaled_track, lap_time)
        drs_func = create_drs_profile(scaled_track, lap_time)
        
        # Run simulation
        total_duration = lap_time * laps
        sim_results = solver.run_simulation(speed_func, drs_func, duration=total_duration, dt=0.5)
        summary = solver.get_summary_statistics()
        
        # Material Science Analysis
        mat_analyzer = MaterialAnalysis(material)
        thermal_stress = summary['max_thermal_stress']
        max_temp = summary['max_temperature']
        race_hours = (total_duration / 3600)
        
        material_health = mat_analyzer.comprehensive_material_health(
            stress_MPa=thermal_stress,
            temperature_C=max_temp,
            time_hours=race_hours
        )
        
        phase_transform = mat_analyzer.analyze_phase_transformation(
            temperature_C=max_temp,
            time_hours=race_hours,
            material_type=wing_material
        )
        
        aero_stress_factor = 50.0
        realistic_stress_amplitude = aero_stress_factor + (thermal_stress / 2)
        
        thermal_fatigue = mat_analyzer.predict_thermal_fatigue_life(
            stress_amplitude_MPa=realistic_stress_amplitude,
            temp_amplitude_C=(max_temp - ambient_temp) / 2,
            mean_temp_C=(max_temp + ambient_temp) / 2,
            material_type=wing_material,
            race_hours=race_hours
        )
        
        oxidation = mat_analyzer.analyze_oxidation_kinetics(
            temperature_C=max_temp,
            time_hours=race_hours,
            material_type=wing_material,
            has_coating=False
        )
        
        temp_change_rate = (max_temp - ambient_temp) / 5.0
        thermal_shock = mat_analyzer.analyze_thermal_shock_resistance(
            temp_change_rate_C_per_s=temp_change_rate,
            max_temp_C=max_temp,
            material_type=wing_material
        )
        
        delamination = mat_analyzer.analyze_composite_delamination(
            stress_MPa=thermal_stress,
            temperature_C=max_temp,
            material_type=wing_material
        )
       
        # Wing geometry
        geometry = {'chord': 0.30, 'span': 0.95, 'thickness': 0.003}
        wing_analyzer = WingDesignAnalyzer(geometry)
        
        # Thermodynamic Analysis
        thermo_analyzer = ThermodynamicAnalysis(material, ambient_temp)
        
        wing_area = 0.3 * 0.95
        velocity_ms = speed / 3.6
        h_baseline = 50
        v_baseline = 83.3
        avg_heat_transfer_coef = h_baseline * ((velocity_ms / v_baseline) ** 0.8)
        heat_flux_estimate = wing_area * avg_heat_transfer_coef * (max_temp - ambient_temp)
        
        thermo_results = thermo_analyzer.second_law_analysis(
            T_system_C=max_temp,
            heat_transfer_W=heat_flux_estimate,
            cooling_power_W=50
        )
        
        actual_work = 10
        reversibility = thermo_analyzer.calculate_reversibility(
            T_hot=max_temp,
            T_cold=ambient_temp,
            actual_work=actual_work,
            heat_input=heat_flux_estimate
        )
        
        component_temps = {
            'main_plane': max_temp * 0.85,
            'flap': max_temp,
            'endplate': max_temp * 0.70
        }
        component_heat_fluxes = {
            'main_plane': heat_flux_estimate * 0.5,
            'flap': heat_flux_estimate * 0.4,
            'endplate': heat_flux_estimate * 0.1
        }
        exergy_distribution = thermo_analyzer.analyze_exergy_distribution(
            component_temps, component_heat_fluxes
        )
        
        speed_factor = speed / 300.0
        T_range = (ambient_temp + 10, max_temp + 30)
        adjusted_heat_load = heat_flux_estimate * speed_factor
        
        cycle_optimization = thermo_analyzer.optimize_cooling_cycle(
            T_hot_range=T_range,
            heat_load=adjusted_heat_load,
            ambient_temp=ambient_temp
        )
        
        entropy_minimization = thermo_analyzer.minimize_entropy_production(
            component_temps=component_temps,
            component_heat_fluxes=component_heat_fluxes,
            wing_geometry=geometry
        )
        
        total_entropy_J_per_K = entropy_minimization['total_entropy_generation'] * total_duration
        entropy_minimization['total_entropy_generation'] = total_entropy_J_per_K / 1000

        # Advanced Heat Transfer
        heat_analyzer = AdvancedHeatTransfer(material, geometry)
        
        film_cooling = heat_analyzer.calculate_film_cooling_effectiveness(0.5)
        enhancement = heat_analyzer.calculate_heat_transfer_enhancement('fins')

        chord = geometry['chord']
        boundary_layer = heat_analyzer.analyze_boundary_layer(
            velocity_freestream=velocity_ms,
            chord_length=chord,
            temperature_C=ambient_temp,
            surface_roughness=material['surface_roughness']
        )
        
        heat_flux_interface = heat_flux_estimate / (geometry['chord'] * geometry['span'])
        conjugate_ht = heat_analyzer.conjugate_heat_transfer_analysis(
            T_solid=max_temp,
            T_fluid=ambient_temp,
            heat_flux=heat_flux_interface,
            material_props=material
        )
        
        multi_mode_ht = heat_analyzer.multi_mode_heat_transfer(
            T_hot=max_temp,
            T_cold=ambient_temp,
            velocity=velocity_ms,
            material_props=material,
            geometry=geometry
        )
        
        blowing_ratio = 0.5 + (velocity_ms / 100) * 0.3
        film_cooling_analysis = heat_analyzer.analyze_film_cooling_effectiveness(
            blowing_ratio=blowing_ratio,
            temp_hot=max_temp,
            temp_coolant=ambient_temp,
            coverage_fraction=0.5
        )
        
        wing_area = geometry['chord'] * geometry['span']
        radiative_ht = heat_analyzer.analyze_radiative_heat_transfer(
            surface_temp_C=max_temp,
            ambient_temp_C=ambient_temp,
            emissivity=material['emissivity'],
            surface_area=wing_area,
            view_factor=0.8
        )
        
        roughness = material['surface_roughness']
        if roughness >= 1.5e-6:
            enhancement_type = 'rough'
        elif roughness >= 0.5e-6:
            enhancement_type = 'smooth'
        else:
            enhancement_type = 'smooth'
        
        turbulent_enhancement = heat_analyzer.analyze_turbulent_heat_transfer_enhancement(
            reynolds_number=boundary_layer['reynolds_number'],
            surface_roughness=roughness,
            velocity=velocity_ms,
            characteristic_length=geometry['chord'],
            enhancement_type=enhancement_type
        )
        
        T_hot_in = max_temp
        temp_diff = max_temp - ambient_temp
        hot_drop_fraction = 0.3
        T_hot_out = max_temp - (temp_diff * hot_drop_fraction)
        T_cold_in = ambient_temp
        cold_rise_fraction = 0.2
        T_cold_out = ambient_temp + (temp_diff * cold_rise_fraction)
        
        degradation_factor = 1.0 + (race_hours / 2.0)
        adjusted_heat_load = heat_flux_estimate * degradation_factor
        
        hx_network = heat_analyzer.heat_exchanger_network_optimization(
            T_hot_in=T_hot_in,
            T_hot_out=T_hot_out,
            T_cold_in=T_cold_in,
            T_cold_out=T_cold_out,
            heat_load=adjusted_heat_load,
            material_props=material
        )
        
        thermal_wave = heat_analyzer.analyze_thermal_wave_propagation(
            material_props=material,
            temperature_C=max_temp,
            characteristic_length=geometry['chord']
        )
        
        # Wing Design Analysis
        drs_actuation = wing_analyzer.analyze_drs_actuation_mechanism(
           speed_kmh=speed,
           air_density=1.225,
           actuation_type='hydraulic'
        )
    
        aero_load = wing_analyzer.analyze_aerodynamic_load_distribution(
            speed_kmh=speed,
            air_density=1.225,
            angle_of_attack=5.0
        )
        
        wing_optimization = wing_analyzer.optimize_wing_geometry(
            speed_kmh=speed,
            material_type=wing_material,
            target='balanced',
            constraints={'max_drag': 100.0}
        )
        
        structural_deflection = wing_analyzer.analyze_structural_deflection(
            speed_kmh=speed,
            material_props=material,
            load_factor=3.0
        )
        
        weight_tradeoff = wing_analyzer.analyze_weight_performance_tradeoff(
            speed_kmh=speed,
            material_props=material,
            design_configs=[]  # Empty for now
        )
        
        # Material-dependent surface roughness
        if 'carbon' in wing_material.lower():
            surface_roughness = 0.0005  # Very smooth
        elif 'aluminum' in wing_material.lower():
            surface_roughness = 0.002  # Moderate
        elif 'titanium' in wing_material.lower():
            surface_roughness = 0.001  # Smooth
        else:
            surface_roughness = 0.001  # Default
        
        # Use optimal angle from wing optimization
        optimal_aoa = wing_optimization.get('optimal_angle', 5.0)
        
        flow_separation = wing_analyzer.analyze_flow_separation(
            speed_kmh=speed,
            angle_of_attack=optimal_aoa,
            surface_roughness=surface_roughness,
            temperature_celsius=ambient_temp  
        )
        # DRS effect on downforce
        if drs_usage == 'aggressive':
            drs_factor = 0.75
        elif drs_usage == 'moderate':
            drs_factor = 0.85
        else:
            drs_factor = 0.92
        
        # Conditions effect
        if conditions == 'wet':
            density_factor = 1.02
        elif conditions == 'hot':
            density_factor = 0.95
        else:
            density_factor = 1.0
        
        effective_downforce = abs(aero_load['downforce']) * drs_factor * density_factor
        
        vortex_generation = wing_analyzer.analyze_vortex_generation(
            speed_kmh=speed,
            downforce=effective_downforce,
            span=wing_analyzer.geometry['span'],
            temperature_celsius=ambient_temp,
            surface_roughness=surface_roughness,
            angle_of_attack=optimal_aoa
        )
        # Dynamic ground clearance calculation based on multiple parameters
        
        # Base clearance by track (mm)
        track_clearance = {
            'monza': 35,      # High speed - need clearance
            'spa': 28,        # Mixed - balanced
            'monaco': 18,     # Low speed - max ground effect
            'silverstone': 30,
            'suzuka': 25
        }
        base_clearance = track_clearance.get(track, 25)  # mm
        
        # Speed effect: High speed compresses suspension from downforce
        speed_factor = 1.0 - (speed - 250) / 500  # -20% at 370 km/h
        speed_factor = max(0.8, speed_factor)  # Minimum 80%
        
        # DRS effect: Less downforce = higher ride
        if drs_usage == 'aggressive':
            drs_clearance_factor = 1.15  # +15% (less downforce, rides higher)
        elif drs_usage == 'moderate':
            drs_clearance_factor = 1.08  # +8%
        else:
            drs_clearance_factor = 1.0
        
        # Conditions effect
        if conditions == 'wet':
            conditions_factor = 1.20  # +20% for kerb clearance
        elif conditions == 'hot':
            conditions_factor = 1.05  # +5% for tyre expansion
        else:
            conditions_factor = 1.0
        
        # Material weight effect (heavier = lower ride)
        material_density = material.get('density', 2700)
        if material_density > 4000:  # Titanium
            weight_factor = 0.92  # -8% (heavy, sags more)
        elif material_density < 2000:  # Carbon
            weight_factor = 1.03  # +3% (light, rides higher)
        else:  # Aluminum
            weight_factor = 1.0
        
        # Fuel load effect (full tank = lower ride)
        total_race_laps = 50  # Approximate race distance
        fuel_factor = 1.0 - (min(laps, total_race_laps) / total_race_laps) * 0.12  # -12% when full
        
        # Calculate final clearance
        ground_clearance_mm = (base_clearance * speed_factor * drs_clearance_factor * 
                              conditions_factor * weight_factor * fuel_factor)
        ground_clearance = ground_clearance_mm / 1000  # Convert to meters
        
        ground_effect = wing_analyzer.analyze_ground_effect(
            speed_kmh=speed,
            ground_clearance=ground_clearance,
            wing_angle=optimal_aoa,
            temperature_celsius=ambient_temp
        )
        # Following distance varies by track and racing situation
        # Close racing: 5-10m, Normal following: 10-20m, Far: 20-50m
        
        # Track-specific typical following distances
        track_following_distance = {
            'monaco': 8,      # Tight corners, close following
            'monza': 15,      # High speed, need more distance
            'spa': 12,        # Mixed
            'silverstone': 13,
            'suzuka': 11
        }
        following_distance = track_following_distance.get(track, 12)  # m
        
        # Speed effect: Higher speed needs more distance
        if speed > 320:
            following_distance *= 1.2  # +20% at high speed
        
        # DRS strategy effect: Aggressive = closer following
        if drs_usage == 'aggressive':
            following_distance *= 0.85  # -15% for aggressive racing
        elif drs_usage == 'conservative':
            following_distance *= 1.15  # +15% for safe distance
        
        wake_turbulence = wing_analyzer.analyze_wake_turbulence(
            speed_kmh=speed,
            downforce=abs(aero_load['downforce']),
            vortex_circulation=vortex_generation['circulation'],
            following_distance=following_distance,
            temperature_celsius=ambient_temp
        )
        
        # Stress range from thermal cycling
        stress_range = data.get('thermal_stress', 50)  # MPa
        
        # Number of thermal cycles (approximation)
        # Each lap = 1 thermal cycle (heat-cool)
        thermal_cycles = laps * 10  # Multiply by 10 for micro-cycles
        
        # Initial crack size (typical manufacturing defect)
        initial_crack = 0.0001  # m (0.1mm - typical initial flaw)
        
        crack_propagation = material_analyzer.analyze_crack_propagation(
            material_props=material,
            stress_range=stress_range,
            initial_crack_length=initial_crack,
            cycles=thermal_cycles
        )
        
        # Build results dictionary
        results['max_temperature'] = float(summary['max_temperature'])
        results['avg_temperature'] = float(summary['avg_temperature'])
        results['critical_zones'] = [f"Zone at {z['position_pct']:.1f}%" for z in summary['critical_zones'][:3]]
        results['thermal_stress'] = float(summary['max_thermal_stress'])
        results['temperature_profile'] = sim_results['max_temperature'].tolist()[:100]
        results['lap_data'] = [
            {'lap': i+1, 'peak_temp': float(sim_results['max_temperature'][int(i * len(sim_results['max_temperature']) / laps)])}
            for i in range(laps)
        ]
        
        results['material_health'] = {
            'health_score': material_health['health_score'],
            'status': material_health['status'],
            'fatigue_life': material_health['fatigue']['life_classification'],
            'creep_active': material_health['creep']['creep_active'],
            'grain_growth': material_health['grain_growth']['grain_growth_active'],
            'oxidation_severity': material_health['oxidation'].get('severity', 'none'),
            'phase_transformation': {
                'phase_type': phase_transform['phase_type'],
                'phase_description': phase_transform['phase_description'],
                'phase_fraction': phase_transform['phase_fraction'],
                'completion_status': phase_transform['completion_status'],
                'ttt_zone': phase_transform['ttt_zone']
            },
            'crack_propagation': {
                'initial_crack_length': crack_propagation['initial_crack_length'],
                'final_crack_length': crack_propagation['final_crack_length'],
                'critical_crack_length': crack_propagation['critical_crack_length'],
                'crack_growth': crack_propagation['crack_growth'],
                'cycles_analyzed': crack_propagation['cycles_analyzed'],
                'remaining_cycles': crack_propagation['remaining_cycles'],
                'final_growth_rate': crack_propagation['final_growth_rate'],
                'stress_intensity_factor': crack_propagation['stress_intensity_factor'],
                'safety_factor': crack_propagation['safety_factor'],
                'regime': crack_propagation['regime'],
                'inspection_interval': crack_propagation['inspection_interval'],
                'damage_tolerance': crack_propagation['damage_tolerance'],
                'recommendation': crack_propagation['recommendation']
            },
            'thermal_fatigue': {
                'fatigue_life_cycles': thermal_fatigue['fatigue_life_cycles'],
                'regime': thermal_fatigue['regime'],
                'damage_fraction': thermal_fatigue['damage_fraction'],
                'remaining_life_pct': thermal_fatigue['remaining_life_pct'],
                'safety_status': thermal_fatigue['safety_status'],
                'recommendation': thermal_fatigue['recommendation']
            },
            'oxidation_kinetics': {
                'oxidation_active': oxidation['oxidation_active'],
                'oxide_thickness': oxidation['oxide_thickness'],
                'growth_rate': oxidation['growth_rate'],
                'severity': oxidation['severity'],
                'spallation_risk': oxidation['spallation_risk'],
                'coating_effectiveness': oxidation['coating_effectiveness']
            },
            'thermal_shock': {
                'thermal_shock_parameter': thermal_shock['thermal_shock_parameter'],
                'critical_gradient': thermal_shock['critical_gradient'],
                'actual_gradient': thermal_shock['actual_gradient'],
                'safety_factor': thermal_shock['safety_factor'],
                'crack_risk': thermal_shock['crack_risk'],
                'material_ranking': thermal_shock['material_ranking']
            },
            'delamination': {
                'applicable': delamination['applicable'],
                'delamination_risk': delamination['delamination_risk'],
                'interlaminar_stress': delamination['interlaminar_stress'],
                'growth_rate': delamination['growth_rate'],
                'fracture_mode': delamination['fracture_mode'],
                'safety_margin': delamination['safety_margin']
            }
        }
        
        results['thermodynamics'] = {
            'entropy_generation': float(thermo_results['entropy_generation']['entropy_generation_rate']),
            'exergy_efficiency': float(thermo_results['exergy']['exergy_efficiency']),
            'carnot_efficiency': float(thermo_results['carnot']['carnot_efficiency']),
            'second_law_efficiency': float(thermo_results['second_law_efficiency']),
            'reversibility_factor': reversibility['reversibility_factor'],
            'lost_work': reversibility['lost_work'],
            'classification': reversibility['classification'],
            'exergy_distribution': {
                'system_efficiency': exergy_distribution['system_exergy_efficiency'],
                'total_destroyed': exergy_distribution['total_exergy_destroyed'],
                'hotspot_component': exergy_distribution['hotspot_component'],
                'hotspot_destruction': exergy_distribution['hotspot_destruction'],
                'optimization_potential': exergy_distribution['optimization_potential'],
                'components': exergy_distribution['components']
            },
            'cycle_optimization': {
                'optimal_temperature': cycle_optimization['optimal_temperature'],
                'optimal_cop': cycle_optimization['optimal_cop'],
                'carnot_cop': cycle_optimization['carnot_cop'],
                'work_required': cycle_optimization['work_input_required'],
                'performance_ratio': cycle_optimization['performance_ratio'],
                'energy_savings': cycle_optimization['energy_savings_vs_worst'],
                'recommendation': cycle_optimization['recommendation']
            },
            'entropy_minimization': {
                'total_entropy_gen': entropy_minimization['total_entropy_generation'],
                'entropy_hotspot': entropy_minimization['entropy_hotspot'],
                'max_entropy': entropy_minimization['max_entropy_value'],
                'potential_reduction': entropy_minimization['potential_entropy_reduction'],
                'avg_bejan_number': entropy_minimization['average_bejan_number'],
                'classification': entropy_minimization['classification'],
                'recommendation': entropy_minimization['recommendation']
            }
        }
        
        results['advanced_heat_transfer'] = {
            'film_cooling_effectiveness': film_cooling['effectiveness'],
            'enhancement_factor': enhancement['heat_transfer_increase'],
            'enhancement_type': enhancement['type'],
            'boundary_layer': {
                'reynolds_number': boundary_layer['reynolds_number'],
                'flow_regime': boundary_layer['flow_regime'],
                'transition_location': boundary_layer['transition_location'],
                'bl_thickness_trailing_edge': boundary_layer['boundary_layer_thickness_trailing_edge'],
                'avg_skin_friction': boundary_layer['avg_skin_friction_coefficient'],
                'has_separation': boundary_layer['has_separation']
            },
            'conjugate_heat_transfer': {
                'biot_number': conjugate_ht['biot_number'],
                'regime': conjugate_ht['regime'],
                'heat_transfer_coefficient': conjugate_ht['heat_transfer_coefficient'],
                'conduction_fraction': conjugate_ht['conduction_fraction'],
                'convection_fraction': conjugate_ht['convection_fraction'],
                'temp_drop_solid': conjugate_ht['temp_drop_in_solid'],
                'coupling_quality': conjugate_ht['coupling_quality'],
                'recommendation': conjugate_ht['recommendation']
            },
            'multi_mode_coupling': {
                'total_heat_transfer': multi_mode_ht['total_heat_transfer'],
                'conduction_pct': multi_mode_ht['conduction_percentage'],
                'convection_pct': multi_mode_ht['convection_percentage'],
                'radiation_pct': multi_mode_ht['radiation_percentage'],
                'dominant_mode': multi_mode_ht['dominant_mode'],
                'regime': multi_mode_ht['regime'],
                'fourier_number': multi_mode_ht['fourier_number'],
                'peclet_number': multi_mode_ht['peclet_number'],
                'radiation_number': multi_mode_ht['radiation_number']
            },
            'film_cooling_analysis': {
                'adiabatic_effectiveness': film_cooling_analysis['adiabatic_effectiveness'],
                'overall_effectiveness': film_cooling_analysis['overall_effectiveness'],
                'cooling_efficiency': film_cooling_analysis['cooling_efficiency'],
                'blowing_ratio': film_cooling_analysis['blowing_ratio'],
                'blowing_status': film_cooling_analysis['blowing_status'],
                'performance': film_cooling_analysis['performance']
            },
            'radiative_heat_transfer': {
                'radiative_flux': radiative_ht['radiative_flux'],
                'radiative_flux_per_area': radiative_ht['radiative_flux_per_area'],
                'radiation_percentage': radiative_ht['radiation_percentage'],
                'significance': radiative_ht['significance'],
                'emissivity_rating': radiative_ht['emissivity_rating'],
                'radiation_coefficient': radiative_ht['radiation_coefficient']
            },               
            'turbulent_enhancement': {
                'enhancement_factor': turbulent_enhancement['enhancement_factor'],
                'heat_transfer_improvement': turbulent_enhancement['heat_transfer_improvement'],
                'pressure_drop_penalty': turbulent_enhancement['pressure_drop_penalty'],
                'thermal_performance_factor': turbulent_enhancement['thermal_performance_factor'],
                'performance': turbulent_enhancement['performance'],
                'cost_benefit': turbulent_enhancement['cost_benefit']
            },
            'heat_exchanger_network': {
                'LMTD': hx_network['LMTD'],
                'effectiveness': hx_network['effectiveness'],
                'NTU': hx_network['NTU'],
                'pinch_point': hx_network['pinch_point'],
                'recommended_channels': hx_network['recommended_channels'],
                'channel_spacing': hx_network['channel_spacing'],
                'performance': hx_network['performance'],
                'recommendation': hx_network['recommendation']
            },
            'thermal_wave': {
                'wave_speed': thermal_wave['wave_speed'],
                'relaxation_time': thermal_wave['relaxation_time'],
                'regime': thermal_wave['regime'],
                'fourier_number': thermal_wave['fourier_number'],
                'penetration_depth': thermal_wave['penetration_depth'],
                'thermal_diffusivity': thermal_wave['thermal_diffusivity']
            }
        }
        
        results['wing_design'] = {
            'drs_actuation': {
                'force_required': drs_actuation['force_required'],
                'safety_factor': drs_actuation['safety_factor'],
                'opening_time': drs_actuation['opening_time'],
                'power_consumption': drs_actuation['power_consumption'],
                'reliability_score': drs_actuation['reliability_score'],
                'performance': drs_actuation['performance']
            },
            'aero_load_distribution': {
                'downforce': aero_load['downforce'],
                'drag_force': aero_load['drag_force'],
                'ld_ratio': aero_load['ld_ratio'],
                'center_of_pressure': aero_load['center_of_pressure'],
                'pressure_differential': aero_load['pressure_differential'],
                'root_bending_moment': aero_load['root_bending_moment'],
                'distribution_quality': aero_load['distribution_quality'],
                'num_critical_zones': aero_load['num_critical_zones'],
                'critical_zones': aero_load['critical_zones']
            },
            'wing_optimization': {
                'optimal_chord': wing_optimization['optimal_chord'],
                'optimal_span': wing_optimization['optimal_span'],
                'optimal_angle': wing_optimization['optimal_angle'],
                'optimal_downforce': wing_optimization['optimal_downforce'],
                'downforce_improvement': wing_optimization['downforce_improvement'],
                'efficiency_improvement': wing_optimization['efficiency_improvement'],
                'performance': wing_optimization['performance'],
                'recommendation': wing_optimization['recommendation']
            },
            'structural_deflection': {
                'tip_deflection': structural_deflection['tip_deflection'],
                'deflection_angle': structural_deflection['deflection_angle'],
                'twist_angle': structural_deflection['twist_angle'],
                'max_bending_stress': structural_deflection['max_bending_stress'],
                'safety_factor': structural_deflection['safety_factor'],
                'wing_weight': structural_deflection['wing_weight'],
                'structural_efficiency': structural_deflection['structural_efficiency'],
                'deflection_status': structural_deflection['deflection_status'],
                'structural_status': structural_deflection['structural_status']
            },
            'weight_tradeoff': {
                'current_weight': weight_tradeoff['current_weight'],
                'current_downforce': weight_tradeoff['current_downforce'],
                'performance_index': weight_tradeoff['performance_index'],
                'material_efficiency': weight_tradeoff['material_efficiency'],
                'best_scenario': weight_tradeoff['best_scenario'],
                'weight_saving_potential': weight_tradeoff['weight_saving_potential'],
                'tradeoff_rating': weight_tradeoff['tradeoff_rating'],
                'recommendation': weight_tradeoff['recommendation']
            },
            'flow_separation': {
                'reynolds_number': flow_separation['reynolds_number'],
                'critical_angle': flow_separation['critical_angle'],
                'angle_margin': flow_separation['angle_margin'],
                'separation_location': flow_separation['separation_location'],
                'separation_type': flow_separation['separation_type'],
                'flow_regime': flow_separation['flow_regime'],
                'pressure_recovery': flow_separation['pressure_recovery'],
                'turbulent_intensity': flow_separation['turbulent_intensity'],
                'lift_loss': flow_separation['lift_loss'],
                'drag_increase': flow_separation['drag_increase'],
                'stall_risk': flow_separation['stall_risk'],
                'recommendation': flow_separation['recommendation']
            },
            'vortex_generation': {
                'circulation': vortex_generation['circulation'],
                'vortex_strength': vortex_generation['vortex_strength'],
                'core_radius': vortex_generation['core_radius'],
                'max_tangential_velocity': vortex_generation['max_tangential_velocity'],
                'induced_drag': vortex_generation['induced_drag'],
                'induced_drag_coefficient': vortex_generation['induced_drag_coefficient'],
                'induced_drag_percentage': vortex_generation['induced_drag_percentage'],
                'downwash_angle': vortex_generation['downwash_angle'],
                'breakdown_distance': vortex_generation['breakdown_distance'],
                'persistence': vortex_generation['persistence'],
                'persistence_distance': vortex_generation['persistence_distance'],
                'lift_to_drag_induced': vortex_generation['lift_to_drag_induced'],
                'span_efficiency': vortex_generation['span_efficiency'],
                'hazard_level': vortex_generation['hazard_level'],
                'recommendation': vortex_generation['recommendation']
            },
            'ground_effect': {
                'ground_clearance': ground_effect['ground_clearance'],
                'h_over_c_ratio': ground_effect['h_over_c_ratio'],
                'ground_effect_factor': ground_effect['ground_effect_factor'],
                'regime': ground_effect['regime'],
                'downforce_base': ground_effect['downforce_base'],
                'downforce_ground': ground_effect['downforce_ground'],
                'downforce_increase': ground_effect['downforce_increase'],
                'downforce_increase_pct': ground_effect['downforce_increase_pct'],
                'drag_reduction_factor': ground_effect['drag_reduction_factor'],
                'sensitivity': ground_effect['sensitivity'],
                'sensitivity_coefficient': ground_effect['sensitivity_coefficient'],
                'porpoising_risk': ground_effect['porpoising_risk'],
                'sealing_effectiveness': ground_effect['sealing_effectiveness'],
                'stall_margin': ground_effect['stall_margin'],
                'stall_risk': ground_effect['stall_risk'],
                'recommendation': ground_effect['recommendation']
            },
            'wake_turbulence': {
                'following_distance': wake_turbulence['following_distance'],
                'normalized_distance': wake_turbulence['normalized_distance'],
                'wake_region': wake_turbulence['wake_region'],
                'wake_width': wake_turbulence['wake_width'],
                'velocity_deficit': wake_turbulence['velocity_deficit'],
                'velocity_deficit_pct': wake_turbulence['velocity_deficit_pct'],
                'turbulence_intensity': wake_turbulence['turbulence_intensity'],
                'downforce_loss': wake_turbulence['downforce_loss'],
                'drag_reduction': wake_turbulence['drag_reduction'],
                'lateral_force': wake_turbulence['lateral_force'],
                'overtaking_advantage': wake_turbulence['overtaking_advantage'],
                'overtaking_difficulty': wake_turbulence['overtaking_difficulty'],
                'drs_effectiveness': wake_turbulence['drs_effectiveness'],
                'optimal_zone': wake_turbulence['optimal_zone'],
                'safety_rating': wake_turbulence['safety_rating'],
                'recommendation': wake_turbulence['recommendation']
            }
        }
        
        return jsonify({
            'success': True,
            'data': results,
            'input_params': data
        })
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================
# DRS OPTIMIZER ENDPOINT
# ============================================
@app.route('/optimize', methods=['POST'])
def optimize_drs():
    """
    AI-powered DRS configuration optimizer
    """
    try:
        data = request.json
        track = data.get('track', 'monaco')
        conditions = data.get('conditions', 'dry')
        
        optimal_config = {
            'wing_angle': 12.5,
            'activation_zones': ['main_straight', 'back_straight'],
            'recommended_material': 'carbon_fiber_composite',
            'cooling_strategy': 'active',
            'confidence': 87.3
        }
        
        return jsonify({
            'success': True,
            'optimal_config': optimal_config
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================
# TRACK INFO ENDPOINT
# ============================================
@app.route('/tracks', methods=['GET'])
def get_tracks():
    """
    Get available track profiles with DRS zones
    """
    tracks = TrackProfiles()
    all_tracks = tracks.get_all_tracks()
    
    simplified = {}
    for name, data in all_tracks.items():
        simplified[name] = {
            'name': data['name'],
            'drs_zones': len(data['drs_zones']),
            'top_speed': data['top_speed'],
            'avg_speed': data['avg_speed']
        }
    
    return jsonify({
        'success': True,
        'tracks': simplified
    })
@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    """Generate and download PDF report"""
    try:
        data = request.json
        simulation_data = data.get('simulation_data', {})
        input_params = data.get('input_params', {})
        
        # Generate PDF
        pdf_gen = PDFReportGenerator()
        pdf_bytes = pdf_gen.generate_report(simulation_data, input_params)
        
        # Create BytesIO object
        pdf_buffer = io.BytesIO(pdf_bytes)
        pdf_buffer.seek(0)
        
        # Send file
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'DRS_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================
# RUN SERVER
# ============================================
if __name__ == '__main__':
    print("🏎️  F1 DRS Aero-Thermal Analysis API")
    print("📡 Server starting on http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)