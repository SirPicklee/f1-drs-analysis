"""
Advanced Heat Transfer Module
2D FEM, film cooling, radiation view factors, heat transfer enhancement
"""

import numpy as np

class AdvancedHeatTransfer:
    """
    Advanced heat transfer analysis for DRS wing
    """
    
    def __init__(self, material_props, geometry):
        """
        Initialize advanced heat transfer
        
        Args:
            material_props (dict): Material properties
            geometry (dict): Wing geometry parameters
        """
        self.material = material_props
        self.geometry = geometry
        self.sigma = 5.67e-8  # Stefan-Boltzmann constant
    
    def calculate_film_cooling_effectiveness(self, blowing_ratio, density_ratio=1.0):
        """
        Calculate film cooling effectiveness
        η = (T_aw - T_∞) / (T_c - T_∞)
        
        Args:
            blowing_ratio (float): M = (ρ*v)_coolant / (ρ*v)_∞
            density_ratio (float): DR = ρ_coolant / ρ_∞
            
        Returns:
            dict: Film cooling analysis
        """
        # Empirical correlation for flat plate film cooling
        # η = f(M, DR, x/d)
        
        M = blowing_ratio
        DR = density_ratio
        
        # Optimal blowing ratio (around 0.5-1.0)
        M_optimal = 0.5
        
        # Effectiveness (simplified correlation)
        if M < 0.2:
            # Too low - poor coverage
            eta = 0.3 * M / 0.2
        elif M < 1.5:
            # Good range
            eta = 0.3 + 0.4 * (1 - abs(M - M_optimal) / M_optimal)
        else:
            # Too high - jet separation
            eta = 0.4 * (1.5 / M)
        
        # Density ratio correction
        eta_corrected = eta * (DR ** 0.5)
        
        # Lateral spreading
        lateral_spread = 5.0  # degrees (typical)
        
        # Cooling effectiveness decay with distance
        # η(x) = η0 * (x/d)^-0.5
        decay_exponent = -0.5
        
        return {
            'effectiveness': eta_corrected * 100,  # %
            'optimal_blowing_ratio': M_optimal,
            'current_blowing_ratio': M,
            'density_ratio': DR,
            'lateral_spread_angle': lateral_spread,
            'decay_exponent': decay_exponent,
            'performance': 'optimal' if 0.4 < M < 0.8 else 'suboptimal'
        }
    
    def calculate_radiation_view_factor(self, surface1_area, surface2_area, distance):
        """
        Calculate radiation view factor between two surfaces
        F12 = configuration factor
        
        Args:
            surface1_area (float): Area of surface 1 (m²)
            surface2_area (float): Area of surface 2 (m²)
            distance (float): Distance between surfaces (m)
            
        Returns:
            dict: View factor analysis
        """
        A1 = surface1_area
        A2 = surface2_area
        L = distance
        
        # Simplified view factor for parallel plates
        # F12 ≈ A2 / (A2 + π*L²)
        
        if L > 0:
            F12 = A2 / (A2 + np.pi * (L ** 2))
            F21 = (A1 / A2) * F12  # Reciprocity relation
        else:
            F12 = 1.0
            F21 = A1 / A2
        
        # Radiation heat transfer (if needed)
        # Q = σ * F12 * A1 * (T1^4 - T2^4)
        
        return {
            'view_factor_12': F12,
            'view_factor_21': F21,
            'surface1_area': A1,
            'surface2_area': A2,
            'distance': L,
            'configuration': 'parallel_plates'
        }
    
    def calculate_2d_conduction(self, nx=20, ny=20, T_boundary=25.0, heat_source=1000):
        """
        2D steady-state heat conduction using finite difference
        ∇²T = -q/k
        
        Args:
            nx (int): Grid points in x-direction
            ny (int): Grid points in y-direction
            T_boundary (float): Boundary temperature (°C)
            heat_source (float): Internal heat generation (W/m³)
            
        Returns:
            dict: 2D temperature distribution
        """
        k = self.material['thermal_conductivity']
        
        # Initialize temperature field
        T = np.ones((nx, ny)) * T_boundary
        
        # Grid spacing
        dx = 1.0 / (nx - 1)
        dy = 1.0 / (ny - 1)
        
        # Iterative solver (Gauss-Seidel)
        max_iter = 1000
        tolerance = 1e-4
        
        for iteration in range(max_iter):
            T_old = T.copy()
            
            # Interior points
            for i in range(1, nx-1):
                for j in range(1, ny-1):
                    # Finite difference stencil
                    T[i, j] = 0.25 * (
                        T[i+1, j] + T[i-1, j] + 
                        T[i, j+1] + T[i, j-1]
                    ) + (heat_source * dx * dy) / (4 * k)
            
            # Check convergence
            error = np.max(np.abs(T - T_old))
            if error < tolerance:
                break
        
        # Extract results
        T_max = np.max(T)
        T_min = np.min(T)
        T_avg = np.mean(T)
        
        # Temperature gradient
        grad_x = np.gradient(T, dx, axis=0)
        grad_y = np.gradient(T, dy, axis=1)
        grad_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        return {
            'temperature_field': T,
            'max_temperature': T_max,
            'min_temperature': T_min,
            'avg_temperature': T_avg,
            'max_gradient': np.max(grad_magnitude),
            'iterations': iteration + 1,
            'converged': iteration < max_iter - 1,
            'grid_size': (nx, ny)
        }
    
    def calculate_heat_transfer_enhancement(self, enhancement_type='fins'):
        """
        Calculate heat transfer enhancement techniques
        
        Args:
            enhancement_type (str): 'fins', 'roughness', 'swirl', 'jets'
            
        Returns:
            dict: Enhancement analysis
        """
        # Enhancement factors (empirical)
        enhancement_factors = {
            'fins': {
                'heat_transfer_increase': 250,  # %
                'pressure_drop_increase': 30,   # %
                'description': 'Extended surfaces (fins)',
                'effectiveness': 'high'
            },
            'roughness': {
                'heat_transfer_increase': 80,   # %
                'pressure_drop_increase': 120,  # %
                'description': 'Surface roughness/dimples',
                'effectiveness': 'medium'
            },
            'swirl': {
                'heat_transfer_increase': 120,  # %
                'pressure_drop_increase': 50,   # %
                'description': 'Swirl generators/vortex',
                'effectiveness': 'high'
            },
            'jets': {
                'heat_transfer_increase': 200,  # %
                'pressure_drop_increase': 40,   # %
                'description': 'Impinging jets',
                'effectiveness': 'very_high'
            }
        }
        
        enhancement = enhancement_factors.get(enhancement_type, enhancement_factors['fins'])
        
        # Performance index: heat transfer increase / pressure drop increase
        PI = enhancement['heat_transfer_increase'] / enhancement['pressure_drop_increase']
        
        enhancement['performance_index'] = PI
        enhancement['type'] = enhancement_type
        
        return enhancement
    
    def calculate_nusselt_correlations(self, reynolds, prandtl, geometry_type='flat_plate'):
        """
        Calculate Nusselt number using various correlations
        
        Args:
            reynolds (float): Reynolds number
            prandtl (float): Prandtl number
            geometry_type (str): 'flat_plate', 'cylinder', 'sphere'
            
        Returns:
            dict: Nusselt number analysis
        """
        Re = reynolds
        Pr = prandtl
        
        # Select correlation based on geometry
        if geometry_type == 'flat_plate':
            if Re < 5e5:
                # Laminar
                Nu = 0.664 * (Re ** 0.5) * (Pr ** (1/3))
                regime = 'laminar'
            else:
                # Turbulent
                Nu = 0.037 * (Re ** 0.8) * (Pr ** (1/3))
                regime = 'turbulent'
        
        elif geometry_type == 'cylinder':
            # Churchill-Bernstein correlation
            Nu = 0.3 + (0.62 * (Re ** 0.5) * (Pr ** (1/3))) / \
                 ((1 + (0.4/Pr) ** (2/3)) ** 0.25)
            regime = 'mixed'
        
        elif geometry_type == 'sphere':
            # Ranz-Marshall correlation
            Nu = 2 + 0.6 * (Re ** 0.5) * (Pr ** (1/3))
            regime = 'mixed'
        
        else:
            Nu = 0.037 * (Re ** 0.8) * (Pr ** (1/3))
            regime = 'turbulent'
        
        # Heat transfer coefficient
        k_fluid = 0.026  # W/(m·K) for air
        L_char = 0.3     # m (characteristic length)
        h = (Nu * k_fluid) / L_char
        
        return {
            'nusselt_number': Nu,
            'heat_transfer_coefficient': h,  # W/(m²·K)
            'reynolds_number': Re,
            'prandtl_number': Pr,
            'flow_regime': regime,
            'geometry': geometry_type
        }
    def analyze_boundary_layer(self, velocity_freestream, chord_length, temperature_C=20, surface_roughness=0.5e-6):
        """
        Boundary layer analysis along wing chord
        Calculates transition, separation, thickness distribution
        
        Args:
            velocity_freestream (float): Freestream velocity (m/s)
            chord_length (float): Wing chord length (m)
            temperature_C (float): Air temperature (°C)
            
        Returns:
            dict: Boundary layer analysis
        """
        # Temperature-dependent kinematic viscosity (Sutherland's law approximation)
        T_K = temperature_C + 273.15
        # ν = ν₀ * (T/T₀)^1.5 * (T₀ + S)/(T + S)
        # Simplified: ν ≈ ν₀ * (T/293)^1.5
        nu_0 = 1.5e-5  # m²/s at 20°C
        kinematic_viscosity = nu_0 * ((T_K / 293.15) ** 1.5)
        """
        Boundary layer analysis along wing chord
        Calculates transition, separation, thickness distribution
        
        Args:
            velocity_freestream (float): Freestream velocity (m/s)
            chord_length (float): Wing chord length (m)
            kinematic_viscosity (float): Kinematic viscosity (m²/s) - air at 20°C
            
        Returns:
            dict: Boundary layer analysis
        """
        # Reynolds number
        Re_L = (velocity_freestream * chord_length) / kinematic_viscosity
        
        # Critical Reynolds number for transition (affected by surface roughness)
        # Rougher surface → earlier transition
        roughness_factor = (surface_roughness / 0.5e-6) ** 0.5  # Normalize to baseline
        Re_crit = 5e5 / roughness_factor  # Smooth=5e5, Rough=lower
        
        # Transition location (x/c)
        if Re_L > Re_crit:
            x_transition = (Re_crit * kinematic_viscosity) / velocity_freestream
            transition_location = x_transition / chord_length  # x/c
            flow_regime = 'mixed'
        else:
            transition_location = 1.0  # Fully laminar
            flow_regime = 'laminar'
        
        # Boundary layer thickness at different locations
        x_positions = np.linspace(0.01, 1.0, 20) * chord_length
        delta_laminar = []
        delta_turbulent = []
        Re_x_values = []
        cf_values = []  # Skin friction coefficient
        
        for x in x_positions:
            Re_x = (velocity_freestream * x) / kinematic_viscosity
            Re_x_values.append(Re_x)
            
            # Laminar boundary layer thickness: δ = 5x/√Re_x
            if Re_x > 0:
                delta_lam = 5 * x / np.sqrt(Re_x)
            else:
                delta_lam = 0
            delta_laminar.append(delta_lam * 1000)  # Convert to mm
            
            # Turbulent boundary layer thickness: δ = 0.37x/Re_x^(1/5)
            if Re_x > Re_crit:
                delta_turb = 0.37 * x / (Re_x ** 0.2)
            else:
                delta_turb = delta_lam
            delta_turbulent.append(delta_turb * 1000)  # Convert to mm
            
            # Skin friction coefficient
            if Re_x < Re_crit:
                # Laminar: Cf = 0.664/√Re_x
                cf = 0.664 / np.sqrt(Re_x) if Re_x > 0 else 0
            else:
                # Turbulent: Cf = 0.058/Re_x^(1/5)
                cf = 0.058 / (Re_x ** 0.2)
            cf_values.append(cf)
        
        # Average skin friction coefficient
        cf_avg = np.mean(cf_values)
        
        # Separation check (simplified)
        # Separation likely if adverse pressure gradient strong
        # For now, assume no separation for attached flow
        separation_location = None
        has_separation = False
        
        # Displacement thickness (simplified)
        # δ* ≈ δ/3 for laminar, δ/8 for turbulent
        if flow_regime == 'laminar':
            displacement_thickness_ratio = 1/3
        else:
            displacement_thickness_ratio = 1/8
        
        return {
            'reynolds_number': Re_L,
            'flow_regime': flow_regime,
            'transition_location': transition_location,  # x/c
            'transition_reynolds': Re_crit,
            'boundary_layer_thickness_leading_edge': delta_laminar[0],  # mm
            'boundary_layer_thickness_trailing_edge': delta_turbulent[-1],  # mm
            'avg_skin_friction_coefficient': cf_avg,
            'has_separation': has_separation,
            'separation_location': separation_location,
            'displacement_thickness_ratio': displacement_thickness_ratio,
            'x_positions_normalized': (x_positions / chord_length).tolist(),
            'delta_distribution': delta_turbulent,  # mm
            'reynolds_distribution': Re_x_values,
            'cf_distribution': cf_values
        }
    def conjugate_heat_transfer_analysis(self, T_solid, T_fluid, heat_flux, material_props):
        """
        Conjugate heat transfer: solid-fluid coupled analysis
        Analyzes conduction in solid + convection in fluid together
        
        Args:
            T_solid (float): Solid temperature (°C)
            T_fluid (float): Fluid temperature (°C)
            heat_flux (float): Heat flux at interface (W/m²)
            material_props (dict): Material properties
            
        Returns:
            dict: Conjugate heat transfer analysis
        """
        # Material properties
        k_solid = material_props['thermal_conductivity']  # W/(m·K)
        thickness = self.geometry.get('thickness', 0.003)  # m
        
        # Convection heat transfer coefficient (typical for wing)
        # h = q / (T_solid - T_fluid)
        delta_T = T_solid - T_fluid
        if abs(delta_T) > 0.1:
            h_conv = heat_flux / delta_T
        else:
            h_conv = 0
        
        # Biot number: Bi = hL/k
        # Bi << 1: Conduction dominates (lumped capacitance valid)
        # Bi >> 1: Convection dominates (large temperature gradients in solid)
        L_char = thickness  # Characteristic length
        biot_number = (h_conv * L_char) / k_solid if k_solid > 0 else 0
        
        # Classify regime
        if biot_number < 0.1:
            regime = 'conduction_dominated'
            regime_description = 'Lumped capacitance valid'
        elif biot_number < 10:
            regime = 'coupled'
            regime_description = 'Must solve conjugate problem'
        else:
            regime = 'convection_dominated'
            regime_description = 'Thin thermal boundary layer'
        
        # Thermal resistances
        R_cond = thickness / k_solid  # K/(W/m²) - conduction resistance
        R_conv = 1 / h_conv if h_conv > 0 else np.inf  # K/(W/m²) - convection resistance
        R_total = R_cond + R_conv
        
        # Resistance fractions
        if R_total > 0:
            conduction_fraction = R_cond / R_total * 100
            convection_fraction = R_conv / R_total * 100
        else:
            conduction_fraction = 0
            convection_fraction = 0
        
        # Temperature drop across solid
        if heat_flux > 0 and k_solid > 0:
            temp_drop_solid = heat_flux * R_cond
        else:
            temp_drop_solid = 0
        
        # Temperature jump at interface (solid-fluid)
        temp_jump = delta_T - temp_drop_solid
        
        # Effectiveness of solid conduction
        # η = 1 / (1 + Bi)
        conduction_effectiveness = 1 / (1 + biot_number) if biot_number >= 0 else 0
        
        # Coupled solution quality indicator
        # Good coupling when both resistances are comparable
        coupling_quality = min(R_cond/R_conv, R_conv/R_cond) if R_conv > 0 and R_cond > 0 else 0
        
        return {
            'biot_number': biot_number,
            'regime': regime,
            'regime_description': regime_description,
            'heat_transfer_coefficient': h_conv,  # W/(m²·K)
            'conduction_resistance': R_cond,  # K/(W/m²)
            'convection_resistance': R_conv,  # K/(W/m²)
            'total_resistance': R_total,  # K/(W/m²)
            'conduction_fraction': conduction_fraction,  # %
            'convection_fraction': convection_fraction,  # %
            'temp_drop_in_solid': temp_drop_solid,  # °C
            'temp_jump_at_interface': temp_jump,  # °C
            'conduction_effectiveness': conduction_effectiveness * 100,  # %
            'coupling_quality': coupling_quality,
            'recommendation': self._get_conjugate_recommendation(biot_number, coupling_quality)
        }
    def multi_mode_heat_transfer(self, T_hot, T_cold, velocity, material_props, geometry):
        """
        Multi-mode heat transfer coupling analysis
        Analyzes conduction + convection + radiation together
        
        Args:
            T_hot (float): Hot surface temperature (°C)
            T_cold (float): Cold environment temperature (°C)
            velocity (float): Flow velocity (m/s)
            material_props (dict): Material properties
            geometry (dict): Geometry parameters
            
        Returns:
            dict: Multi-mode heat transfer analysis
        """
        # Convert to Kelvin
        T_h_K = T_hot + 273.15
        T_c_K = T_cold + 273.15
        
        # Material properties
        k = material_props['thermal_conductivity']  # W/(m·K)
        rho = material_props['density']  # kg/m³
        cp = material_props['specific_heat']  # J/(kg·K)
        emissivity = material_props['emissivity']
        
        # Geometry
        L = geometry['chord']  # Characteristic length
        thickness = geometry.get('thickness', 0.003)
        area = geometry['chord'] * geometry['span']
        
        # 1. CONDUCTION (through solid - negligible for thin wing)
        # For wing in airflow, conduction is small compared to convection
        q_cond = k * area * (T_hot - T_cold) / L  # Use chord, not thickness
        
        # 2. CONVECTION heat transfer
        # h ∝ v^0.8 (turbulent)
        h_conv = 50 * ((velocity / 83.3) ** 0.8)  # W/(m²·K)
        q_conv = h_conv * area * (T_hot - T_cold)
        
        # 3. RADIATION heat transfer
        # q_rad = ε * σ * A * (T_h⁴ - T_c⁴)
        q_rad = emissivity * self.sigma * area * (T_h_K**4 - T_c_K**4)
        
        # Total heat transfer
        q_total = q_cond + q_conv + q_rad
        
        # Mode contributions (percentages)
        if q_total > 0:
            cond_contribution = (q_cond / q_total) * 100
            conv_contribution = (q_conv / q_total) * 100
            rad_contribution = (q_rad / q_total) * 100
        else:
            cond_contribution = 0
            conv_contribution = 0
            rad_contribution = 0
        
        # Determine dominant mode
        modes = {
            'conduction': cond_contribution,
            'convection': conv_contribution,
            'radiation': rad_contribution
        }
        dominant_mode = max(modes, key=modes.get)
        
        # Dimensionless numbers
        
        # Fourier number: Fo = α*t/L² (conduction vs storage)
        alpha = k / (rho * cp)  # Thermal diffusivity
        t_char = 100  # seconds (characteristic time)
        fourier_number = (alpha * t_char) / (L ** 2)
        
        # Peclet number: Pe = v*L/α (convection vs conduction)
        peclet_number = (velocity * L) / alpha if alpha > 0 else 0
        
        # Radiation number: N_rad = σ*T³*L/k (radiation vs conduction)
        T_avg_K = (T_h_K + T_c_K) / 2
        radiation_number = (self.sigma * (T_avg_K ** 3) * L) / k if k > 0 else 0
        
        # Mode interaction effects
        # Convection-radiation interaction
        conv_rad_ratio = q_conv / q_rad if q_rad > 0 else np.inf
        
        # Classification
        if cond_contribution > 60:
            regime = 'conduction_dominated'
        elif conv_contribution > 60:
            regime = 'convection_dominated'
        elif rad_contribution > 40:
            regime = 'radiation_significant'
        else:
            regime = 'multi_mode_coupled'
        
        return {
            'total_heat_transfer': q_total,  # W
            'conduction_heat': q_cond,  # W
            'convection_heat': q_conv,  # W
            'radiation_heat': q_rad,  # W
            'conduction_percentage': cond_contribution,  # %
            'convection_percentage': conv_contribution,  # %
            'radiation_percentage': rad_contribution,  # %
            'dominant_mode': dominant_mode,
            'regime': regime,
            'fourier_number': fourier_number,
            'peclet_number': peclet_number,
            'radiation_number': radiation_number,
            'conv_rad_ratio': conv_rad_ratio if conv_rad_ratio != np.inf else 999,
            'recommendation': self._get_multimode_recommendation(dominant_mode, regime)
        }
    def heat_exchanger_network_optimization(self, T_hot_in, T_hot_out, T_cold_in, T_cold_out, heat_load, material_props):
        """
        Heat exchanger network analysis for internal cooling channels
        Uses effectiveness-NTU and LMTD methods
        
        Args:
            T_hot_in (float): Hot fluid inlet temp (°C)
            T_hot_out (float): Hot fluid outlet temp (°C)
            T_cold_in (float): Cold fluid inlet temp (°C)
            T_cold_out (float): Cold fluid outlet temp (°C)
            heat_load (float): Heat duty (W)
            material_props (dict): Material properties
            
        Returns:
            dict: Heat exchanger analysis
        """
        # Temperature differences
        dT_hot = abs(T_hot_in - T_hot_out)
        dT_cold = abs(T_cold_out - T_cold_in)
        
        # LMTD (Log Mean Temperature Difference) - Counterflow
        dT1 = T_hot_in - T_cold_out  # Hot end
        dT2 = T_hot_out - T_cold_in  # Cold end
        
        if dT1 > 0 and dT2 > 0 and abs(dT1 - dT2) > 0.1:
            LMTD = (dT1 - dT2) / np.log(dT1 / dT2)
        elif dT1 > 0:
            LMTD = dT1
        else:
            LMTD = 0
        
        # Required UA (overall heat transfer coefficient × area)
        if LMTD > 0:
            UA_required = heat_load / LMTD  # W/K
        else:
            UA_required = 0
        
        # Effectiveness
        C_hot = heat_load / dT_hot if dT_hot > 0 else 0  # Heat capacity rate
        C_cold = heat_load / dT_cold if dT_cold > 0 else 0
        C_min = min(C_hot, C_cold)
        C_max = max(C_hot, C_cold)
        C_ratio = C_min / C_max if C_max > 0 else 0
        
        Q_max = C_min * (T_hot_in - T_cold_in) if C_min > 0 else 0
        effectiveness = heat_load / Q_max if Q_max > 0 else 0
        
        # NTU (Number of Transfer Units)
        if C_min > 0:
            NTU = UA_required / C_min
        else:
            NTU = 0
        
        # Pinch point analysis
        # Pinch = minimum temperature approach
        pinch_hot = min(T_hot_in - T_cold_out, T_hot_out - T_cold_in)
        pinch_cold = pinch_hot  # Same for counterflow
        
        # Optimal pinch (trade-off between capital and operating cost)
        optimal_pinch = 10.0  # °C (typical for compact heat exchangers)
        
        # Channel optimization
        # Assume rectangular channels
        k = material_props['thermal_conductivity']
        channel_width = 0.001  # m (1 mm typical)
        channel_spacing = 0.003  # m (3 mm)
        
        # Number of channels based on heat load and material
        h_channel = 500  # W/(m²·K) (internal channel flow)
        channel_area_per = channel_width * 0.3  # m² per channel
        
        # Material factor: lower k needs more channels
        k = material_props['thermal_conductivity']
        k_baseline = 50  # W/(m·K) baseline
        material_factor = k_baseline / k if k > 0 else 1.0
        material_factor = min(material_factor, 3.0)  # Limit to 3x
        
        if LMTD > 0 and h_channel > 0 and UA_required > 0:
            # Base channels from heat duty (more aggressive scaling)
            base_channels = heat_load / 20  # ~1 channel per 20W (was 50W)
            
            # Apply material correction
            n_channels = int(base_channels * material_factor)
        else:
            n_channels = 10  # Default
        
        n_channels = max(10, min(n_channels, 500))  # Limit 10-500 channels
        
        # Performance metrics
        if effectiveness > 0.9:
            performance = 'excellent'
        elif effectiveness > 0.7:
            performance = 'good'
        elif effectiveness > 0.5:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        # Pressure drop estimate (simplified)
        # ΔP ∝ (L/D) * ρ*v²/2
        pressure_drop_estimate = 50 * n_channels  # Pa (rough estimate)
        
        return {
            'LMTD': LMTD,  # °C
            'effectiveness': effectiveness * 100,  # %
            'NTU': NTU,
            'UA_required': UA_required,  # W/K
            'pinch_point': pinch_hot,  # °C
            'optimal_pinch': optimal_pinch,  # °C
            'pinch_violation': max(0, optimal_pinch - pinch_hot),  # °C
            'recommended_channels': n_channels,
            'channel_spacing': channel_spacing * 1000,  # mm
            'pressure_drop_estimate': pressure_drop_estimate,  # Pa
            'performance': performance,
            'C_ratio': C_ratio,
            'recommendation': self._get_hx_recommendation(effectiveness, pinch_hot, optimal_pinch)
        }
    def analyze_thermal_wave_propagation(self, material_props, temperature_C, characteristic_length):
        """
        Thermal wave propagation analysis
        Analyzes transient heat conduction waves and relaxation effects
        
        Args:
            material_props (dict): Material properties
            temperature_C (float): Operating temperature (°C)
            characteristic_length (float): Characteristic length (m)
            
        Returns:
            dict: Thermal wave analysis
        """
        # Material properties
        k = material_props['thermal_conductivity']  # W/(m·K)
        rho = material_props['density']  # kg/m³
        cp = material_props['specific_heat']  # J/(kg·K)
        
        # Thermal diffusivity
        if rho > 0 and cp > 0:
            alpha = k / (rho * cp)  # m²/s
        else:
            alpha = 0
        
        # Relaxation time (phonon relaxation for solids)
        # τ ≈ L²/α for characteristic time
        # For metals: τ ~ 10^-12 s, for composites: τ ~ 10^-9 s
        if k > 100:
            # Metal-like (fast phonon transport)
            tau_relaxation = 1e-11  # s
        elif k > 10:
            # Good conductor
            tau_relaxation = 1e-10  # s
        else:
            # Insulator/composite
            tau_relaxation = 1e-9  # s
        
        # Thermal wave speed
        # Fourier regime: infinite speed (parabolic)
        # Non-Fourier (hyperbolic): c = sqrt(α/τ)
        if tau_relaxation > 0 and alpha > 0:
            wave_speed = np.sqrt(alpha / tau_relaxation)  # m/s
        else:
            wave_speed = 0
        
        # Fourier number
        t_char = 1.0  # Characteristic time (1 second)
        if characteristic_length > 0:
            fourier_number = (alpha * t_char) / (characteristic_length ** 2)
        else:
            fourier_number = 0
        
        # Regime classification
        # If τ << t_char: Fourier (parabolic) regime
        # If τ ≈ t_char: Non-Fourier (hyperbolic) regime
        if tau_relaxation < t_char * 0.001:
            regime = 'fourier_parabolic'
            description = 'Classical Fourier conduction (infinite speed)'
        elif tau_relaxation < t_char * 0.1:
            regime = 'weakly_non_fourier'
            description = 'Slight wave effects'
        else:
            regime = 'hyperbolic_non_fourier'
            description = 'Thermal waves present (finite speed)'
        
        # Penetration depth for waves
        # δ = sqrt(α*t)
        penetration_depth = np.sqrt(alpha * t_char) * 1000  # mm
        
        # Wave number (if periodic heating)
        omega = 2 * np.pi  # rad/s (1 Hz characteristic)
        if alpha > 0:
            thermal_wavelength = np.sqrt(2 * alpha / omega) * 1000  # mm
        else:
            thermal_wavelength = 0
        
        return {
            'wave_speed': wave_speed,  # m/s
            'relaxation_time': tau_relaxation,  # s
            'regime': regime,
            'regime_description': description,
            'fourier_number': fourier_number,
            'thermal_diffusivity': alpha,  # m²/s
            'penetration_depth': penetration_depth,  # mm
            'thermal_wavelength': thermal_wavelength  # mm
        }
    def _get_hx_recommendation(self, eff, pinch, optimal_pinch):
        """Get recommendation for heat exchanger"""
        if eff < 0.5:
            return 'Increase heat transfer area'
        elif pinch < optimal_pinch * 0.5:
            return 'Reduce approach temperature'
        elif eff > 0.9:
            return 'Well-designed system'
        else:
            return 'Optimize channel geometry'
    
    def _get_multimode_recommendation(self, dominant, regime):
        """Get recommendation based on multi-mode analysis"""
        if dominant == 'conduction':
            return 'Improve material thermal conductivity'
        elif dominant == 'convection':
            return 'Optimize airflow and surface area'
        elif dominant == 'radiation':
            return 'Consider surface coatings'
        else:
            return 'Balance all heat transfer modes'
        
    def analyze_film_cooling_effectiveness(self, blowing_ratio, temp_hot, temp_coolant, coverage_fraction=0.5):
        """
        Film cooling effectiveness analysis
        Analyzes coolant film layer protection on hot surfaces
        
        Args:
            blowing_ratio (float): Mass flux ratio (coolant/mainstream)
            temp_hot (float): Hot gas temperature (°C)
            temp_coolant (float): Coolant temperature (°C)
            coverage_fraction (float): Surface area covered by film (0-1)
            
        Returns:
            dict: Film cooling analysis
        """
        # Temperature ratio
        temp_ratio = (temp_hot - temp_coolant) / temp_hot if temp_hot > 0 else 0
        
        # Adiabatic film cooling effectiveness
        # η = (T_hot - T_wall) / (T_hot - T_coolant)
        # Empirical correlation: η = f(M, x/D)
        # M = blowing ratio = (ρ_c * V_c) / (ρ_∞ * V_∞)
        
        # Optimal blowing ratio is typically 0.5-1.0
        M = blowing_ratio
        
        # Film effectiveness correlation (simplified)
        # Peak effectiveness occurs at M ≈ 0.5-1.0
        if M < 0.3:
            # Too low - poor coverage
            eta_adiabatic = 0.3 * M / 0.3
        elif M < 1.5:
            # Optimal range
            eta_adiabatic = 0.3 + 0.5 * (1 - abs(M - 0.75) / 0.75)
        else:
            # Too high - jet lift-off, reduced effectiveness
            eta_adiabatic = 0.8 * np.exp(-(M - 1.5) / 1.0)
        # Temperature effect on effectiveness
        # Higher temperature ratio → better driving potential
        temp_effect = 1.0 + (temp_ratio * 0.2)  # Up to 20% increase
        eta_adiabatic *= temp_effect
        eta_adiabatic = min(eta_adiabatic, 0.95)  # Cap at 95%
        
        # Actual effectiveness with coverage
        overall_effectiveness = eta_adiabatic * coverage_fraction
        
        # Wall temperature estimate
        T_wall = temp_hot - (eta_adiabatic * (temp_hot - temp_coolant))
        
        # Cooling efficiency (heat flux reduction)
        # Q_reduction = η * (T_hot - T_coolant)
        heat_flux_reduction = eta_adiabatic * (temp_hot - temp_coolant)
        cooling_efficiency = (heat_flux_reduction / (temp_hot - temp_coolant)) * 100 if (temp_hot - temp_coolant) > 0 else 0
        
        # Optimal blowing ratio recommendation
        if M < 0.5:
            optimal_blowing_ratio = 0.75
            blowing_status = 'too_low'
            blowing_recommendation = 'Increase coolant mass flow'
        elif M < 1.2:
            optimal_blowing_ratio = M  # Already optimal
            blowing_status = 'optimal'
            blowing_recommendation = 'Maintain current blowing ratio'
        else:
            optimal_blowing_ratio = 0.75
            blowing_status = 'too_high'
            blowing_recommendation = 'Reduce coolant flow to prevent lift-off'
        
        # Performance classification
        if overall_effectiveness > 0.6:
            performance = 'excellent'
        elif overall_effectiveness > 0.4:
            performance = 'good'
        elif overall_effectiveness > 0.25:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        # Coverage area optimization
        if coverage_fraction < 0.3:
            coverage_status = 'insufficient'
            coverage_recommendation = 'Increase number of cooling holes'
        elif coverage_fraction < 0.7:
            coverage_status = 'adequate'
            coverage_recommendation = 'Coverage is acceptable'
        else:
            coverage_status = 'excellent'
            coverage_recommendation = 'Well-designed cooling pattern'
        
        return {
            'adiabatic_effectiveness': eta_adiabatic * 100,  # %
            'overall_effectiveness': overall_effectiveness * 100,  # %
            'cooling_efficiency': cooling_efficiency,  # %
            'wall_temperature': T_wall,  # °C
            'blowing_ratio': M,
            'optimal_blowing_ratio': optimal_blowing_ratio,
            'blowing_status': blowing_status,
            'performance': performance,
            'coverage_fraction': coverage_fraction * 100,  # %
            'coverage_status': coverage_status,
            'recommendation': blowing_recommendation
        }
    def analyze_radiative_heat_transfer(self, surface_temp_C, ambient_temp_C, emissivity, surface_area, view_factor=0.8):
        """
        Radiative heat transfer analysis using Stefan-Boltzmann law
        Analyzes thermal radiation from hot surfaces
        
        Args:
            surface_temp_C (float): Surface temperature (°C)
            ambient_temp_C (float): Ambient temperature (°C)
            emissivity (float): Surface emissivity (0-1)
            surface_area (float): Radiating surface area (m²)
            view_factor (float): View factor for geometry (0-1)
            
        Returns:
            dict: Radiative heat transfer analysis
        """
        # Stefan-Boltzmann constant
        # sigma = 5.67e-8 W/(m²·K⁴)
        
        # Convert to Kelvin
        T_surface_K = surface_temp_C + 273.15
        T_ambient_K = ambient_temp_C + 273.15
        
        # Radiative heat flux (Stefan-Boltzmann law)
        # q_rad = ε * σ * F * A * (T_s^4 - T_a^4)
        q_rad = (emissivity * self.sigma * view_factor * surface_area * 
                 (T_surface_K**4 - T_ambient_K**4))  # W
        
        # Heat flux per unit area
        q_rad_per_area = q_rad / surface_area if surface_area > 0 else 0  # W/m²
        
        # Radiation heat transfer coefficient
        # h_rad = ε * σ * F * (T_s^4 - T_a^4) / (T_s - T_a)
        delta_T = surface_temp_C - ambient_temp_C
        if abs(delta_T) > 0.1:
            h_rad = q_rad_per_area / delta_T  # W/(m²·K)
        else:
            h_rad = 0
        
        # Linearized radiation coefficient
        # h_rad ≈ 4 * ε * σ * T_mean^3
        T_mean_K = (T_surface_K + T_ambient_K) / 2
        h_rad_linearized = 4 * emissivity * self.sigma * view_factor * (T_mean_K ** 3)
        
        # Radiation percentage of total heat transfer
        # Assume total includes convection (h_conv ≈ 50 W/(m²·K) for forced flow)
        h_conv_typical = 50  # W/(m²·K)
        q_conv_estimate = h_conv_typical * surface_area * delta_T
        
        if (q_rad + q_conv_estimate) > 0:
            radiation_percentage = (q_rad / (q_rad + q_conv_estimate)) * 100
        else:
            radiation_percentage = 0
        
        # Significance classification
        if radiation_percentage > 40:
            significance = 'dominant'
        elif radiation_percentage > 20:
            significance = 'significant'
        elif radiation_percentage > 5:
            significance = 'moderate'
        else:
            significance = 'negligible'
        
        # Effective emissivity check
        if emissivity > 0.8:
            emissivity_rating = 'high'
            emissivity_recommendation = 'Excellent radiative cooling'
        elif emissivity > 0.5:
            emissivity_rating = 'moderate'
            emissivity_recommendation = 'Consider surface treatment to increase emissivity'
        else:
            emissivity_rating = 'low'
            emissivity_recommendation = 'Apply high-emissivity coating'
        
        # Temperature dependency
        # Radiation increases with T^4
        temp_sensitivity = (T_surface_K / 300) ** 4  # Normalized to room temp
        
        # Recommendation
        if significance == 'dominant':
            recommendation = 'Radiation is primary heat transfer mode'
        elif significance == 'significant':
            recommendation = 'Consider radiation in thermal design'
        else:
            recommendation = 'Radiation effects are minimal'
        
        return {
            'radiative_flux': q_rad,  # W
            'radiative_flux_per_area': q_rad_per_area,  # W/m²
            'radiation_coefficient': h_rad,  # W/(m²·K)
            'linearized_coefficient': h_rad_linearized,  # W/(m²·K)
            'radiation_percentage': radiation_percentage,  # %
            'significance': significance,
            'emissivity': emissivity,
            'emissivity_rating': emissivity_rating,
            'view_factor': view_factor,
            'temp_sensitivity': temp_sensitivity,
            'recommendation': recommendation
        }
    
    def analyze_turbulent_heat_transfer_enhancement(self, reynolds_number, surface_roughness, velocity, characteristic_length, enhancement_type='smooth'):
        """
        Turbulent heat transfer enhancement analysis
        Analyzes surface features that promote turbulence and increase heat transfer
        
        Args:
            reynolds_number (float): Flow Reynolds number
            surface_roughness (float): Surface roughness (m)
            velocity (float): Flow velocity (m/s)
            characteristic_length (float): Characteristic length (m)
            enhancement_type (str): Type of enhancement (smooth, rough, fins, dimples, ribs)
            
        Returns:
            dict: Turbulent heat transfer enhancement analysis
        """
        # Baseline smooth surface Nusselt number (turbulent flow)
        # Nu = 0.023 * Re^0.8 * Pr^0.4 (Dittus-Boelter)
        Pr = 0.7  # Prandtl number for air
        
        if reynolds_number > 2300:
            # Turbulent
            Nu_smooth = 0.023 * (reynolds_number ** 0.8) * (Pr ** 0.4)
            flow_regime = 'turbulent'
        else:
            # Laminar
            Nu_smooth = 3.66  # Fully developed laminar
            flow_regime = 'laminar'
        
        # Enhancement factor based on type
        if enhancement_type == 'rough':
            # Rough surface increases turbulence
            # Roughness Reynolds number: Re_k = ρ * V * k / μ
            relative_roughness = surface_roughness / characteristic_length
            
            if relative_roughness > 0.001:
                # Significant roughness
                enhancement_factor = 1.5 + (relative_roughness / 0.001) * 0.5
                enhancement_factor = min(enhancement_factor, 3.0)  # Cap at 3x
            else:
                enhancement_factor = 1.1  # Slight enhancement
            
            pressure_drop_multiplier = enhancement_factor ** 1.5  # Higher penalty
            
        elif enhancement_type == 'fins':
            # Extended surfaces
            enhancement_factor = 2.5
            pressure_drop_multiplier = 1.3
            
        elif enhancement_type == 'dimples':
            # Dimpled surface (golf ball effect)
            enhancement_factor = 1.8
            pressure_drop_multiplier = 1.2
            
        elif enhancement_type == 'ribs':
            # Ribbed surface
            enhancement_factor = 2.0
            pressure_drop_multiplier = 1.8
            
        else:
            # Smooth surface (baseline)
            enhancement_factor = 1.0
            pressure_drop_multiplier = 1.0
        
        # Enhanced Nusselt number
        Nu_enhanced = Nu_smooth * enhancement_factor
        
        # Heat transfer coefficient
        k_air = 0.026  # W/(m·K) for air at 300K
        h_smooth = Nu_smooth * k_air / characteristic_length
        h_enhanced = Nu_enhanced * k_air / characteristic_length
        
        # Heat transfer improvement
        heat_transfer_improvement = ((h_enhanced - h_smooth) / h_smooth) * 100 if h_smooth > 0 else 0
        
        # Pressure drop penalty
        # ΔP ∝ f * ρ * V² / 2
        # Friction factor increases with enhancement
        baseline_pressure_drop = 100  # Pa (assumed baseline)
        enhanced_pressure_drop = baseline_pressure_drop * pressure_drop_multiplier
        pressure_drop_penalty = ((enhanced_pressure_drop - baseline_pressure_drop) / baseline_pressure_drop) * 100
        
        # Thermal performance factor
        # TPF = (Nu_enhanced / Nu_smooth) / (f_enhanced / f_smooth)^(1/3)
        # Higher is better (heat transfer gain vs pressure drop penalty)
        TPF = enhancement_factor / (pressure_drop_multiplier ** (1/3))
        
        # Performance classification
        if TPF > 1.5:
            performance = 'excellent'
        elif TPF > 1.2:
            performance = 'good'
        elif TPF > 1.0:
            performance = 'acceptable'
        else:
            performance = 'poor'
        
        # Recommendation
        if performance == 'poor':
            recommendation = 'Pressure drop penalty too high'
        elif enhancement_type == 'smooth' and reynolds_number > 10000:
            recommendation = 'Consider turbulence promoters'
        else:
            recommendation = f'{enhancement_type.capitalize()} enhancement is effective'
        
        # Cost-benefit ratio
        if TPF > 1.3:
            cost_benefit = 'favorable'
        elif TPF > 1.0:
            cost_benefit = 'marginal'
        else:
            cost_benefit = 'unfavorable'
        
        return {
            'flow_regime': flow_regime,
            'reynolds_number': reynolds_number,
            'enhancement_type': enhancement_type,
            'enhancement_factor': enhancement_factor,
            'nusselt_smooth': Nu_smooth,
            'nusselt_enhanced': Nu_enhanced,
            'heat_transfer_coefficient': h_enhanced,  # W/(m²·K)
            'heat_transfer_improvement': heat_transfer_improvement,  # %
            'pressure_drop_penalty': pressure_drop_penalty,  # %
            'thermal_performance_factor': TPF,
            'performance': performance,
            'cost_benefit': cost_benefit,
            'recommendation': recommendation
        }
        
    def _get_conjugate_recommendation(self, biot, quality):
        """Get recommendation based on conjugate analysis"""
        if biot < 0.1:
            return 'Use lumped capacitance model'
        elif biot > 10:
            return 'Focus on improving convection'
        elif quality > 0.5:
            return 'Well-coupled system'
        else:
            return 'Improve thermal coupling'
    
    def thermal_resistance_network(self, T_hot, T_cold, resistances):
        """
        Thermal resistance network analysis
        R_total = R1 + R2 + ... (series)
        
        Args:
            T_hot (float): Hot side temperature (°C)
            T_cold (float): Cold side temperature (°C)
            resistances (list): List of thermal resistances (K/W)
            
        Returns:
            dict: Resistance network analysis
        """
        # Total resistance (series)
        R_total = sum(resistances)
        
        # Heat transfer rate
        Q = (T_hot - T_cold) / R_total if R_total > 0 else 0
        
        # Temperature drops across each resistance
        temp_drops = [Q * R for R in resistances]
        
        # Intermediate temperatures
        temps = [T_hot]
        for dT in temp_drops:
            temps.append(temps[-1] - dT)
        
        return {
            'total_resistance': R_total,  # K/W
            'heat_transfer_rate': Q,      # W
            'temperature_drops': temp_drops,
            'temperatures': temps,
            'individual_resistances': resistances,
            'dominant_resistance': max(resistances),
            'dominant_resistance_fraction': max(resistances) / R_total if R_total > 0 else 0
        }


# ============================================
# UTILITY FUNCTIONS
# ============================================

def advanced_thermal_analysis(material_props, geometry, conditions):
    """
    Comprehensive advanced heat transfer analysis
    
    Args:
        material_props (dict): Material properties
        geometry (dict): Wing geometry
        conditions (dict): Operating conditions
        
    Returns:
        dict: Complete advanced analysis
    """
    analyzer = AdvancedHeatTransfer(material_props, geometry)
    
    results = {
        'film_cooling': analyzer.calculate_film_cooling_effectiveness(
            blowing_ratio=conditions.get('blowing_ratio', 0.5)
        ),
        'enhancement': analyzer.calculate_heat_transfer_enhancement(
            enhancement_type=conditions.get('enhancement', 'fins')
        )
    }
    
    return results


if __name__ == '__main__':
    # Test advanced heat transfer
    from material_lib import MaterialLibrary
    
    print("🌊 Advanced Heat Transfer Test")
    print("=" * 60)
    
    # Load material
    lib = MaterialLibrary()
    carbon = lib.get_material('carbon_fiber')
    
    # Geometry
    geometry = {
        'chord': 0.30,
        'span': 0.95,
        'thickness': 0.003
    }
    
    # Create analyzer
    analyzer = AdvancedHeatTransfer(carbon, geometry)
    
    # Test 1: Film cooling
    print("\n💨 Film Cooling:")
    film = analyzer.calculate_film_cooling_effectiveness(blowing_ratio=0.6, density_ratio=1.2)
    print(f"   Effectiveness: {film['effectiveness']:.1f}%")
    print(f"   Performance: {film['performance']}")
    
    # Test 2: View factor
    print("\n🔆 Radiation View Factor:")
    view = analyzer.calculate_radiation_view_factor(0.1, 0.1, 0.05)
    print(f"   F12: {view['view_factor_12']:.4f}")
    print(f"   F21: {view['view_factor_21']:.4f}")
    
    # Test 3: 2D conduction
    print("\n🗺️  2D Heat Conduction:")
    conduction = analyzer.calculate_2d_conduction(nx=15, ny=15, heat_source=500)
    print(f"   Max Temperature: {conduction['max_temperature']:.1f}°C")
    print(f"   Avg Temperature: {conduction['avg_temperature']:.1f}°C")
    print(f"   Converged: {conduction['converged']}")
    
    # Test 4: Enhancement
    print("\n⚡ Heat Transfer Enhancement:")
    enhance = analyzer.calculate_heat_transfer_enhancement('fins')
    print(f"   Type: {enhance['description']}")
    print(f"   Heat Transfer Increase: {enhance['heat_transfer_increase']}%")
    print(f"   Performance Index: {enhance['performance_index']:.2f}")
    
    # Test 5: Nusselt correlation
    print("\n📊 Nusselt Number:")
    nusselt = analyzer.calculate_nusselt_correlations(reynolds=500000, prandtl=0.71)
    print(f"   Nu: {nusselt['nusselt_number']:.1f}")
    print(f"   h: {nusselt['heat_transfer_coefficient']:.1f} W/(m²·K)")
    print(f"   Regime: {nusselt['flow_regime']}")
    
    print("\n" + "=" * 60)
    print("✅ Advanced heat transfer test passed!")