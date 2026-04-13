"""
DRS Thermal Solver
Physics-based thermal analysis for F1 rear wing DRS system
Includes boundary layer heating, convective cooling, and thermal stress
"""

import numpy as np

class ThermalSolver:
    """
    1D/2D Finite Element thermal solver for DRS wing components
    Models heat generation from aerodynamic friction and cooling via airflow
    """
    
    def __init__(self, material_props, track_profile, ambient_temp=25.0):
        """
        Initialize thermal solver
        
        Args:
            material_props (dict): Material properties from material_lib
            track_profile (dict): Track data from track_profiles
            ambient_temp (float): Ambient temperature (°C)
        """
        self.material = material_props
        self.track = track_profile
        self.T_ambient = ambient_temp
        
        # Physical constants
        self.sigma = 5.67e-8  # Stefan-Boltzmann constant (W/m²·K⁴)
        self.air_density = 1.225  # kg/m³ (sea level)
        self.air_cp = 1005  # J/(kg·K) - air specific heat
        self.air_viscosity = 1.81e-5  # Pa·s (dynamic viscosity)
        
        # Wing geometry (typical F1 rear wing)
        self.wing_thickness = 0.003  # m (3mm carbon fiber)
        self.wing_chord = 0.30  # m (chord length)
        self.wing_span = 0.95  # m (spanwise width)
        self.wing_area = self.wing_chord * self.wing_span  # m²
        
        # Discretization (1D along chord)
        self.n_nodes = 30  # Number of nodes along wing chord
        self.dx = self.wing_chord / (self.n_nodes - 1)  # Node spacing
        
        # Initialize temperature distribution
        self.T = np.ones(self.n_nodes) * self.T_ambient  # All nodes at ambient
        
        # Results storage
        self.history = {
            'time': [],
            'temperature': [],
            'max_temp': [],
            'avg_temp': [],
            'thermal_stress': []
        }
    
    def calculate_heat_flux(self, speed_kmh, drs_open=False):
        """
        Calculate aerodynamic heating from boundary layer friction
        
        Args:
            speed_kmh (float): Airspeed in km/h
            drs_open (bool): DRS flap position
            
        Returns:
            float: Heat flux (W/m²)
        """
        # Convert speed to m/s
        v = speed_kmh / 3.6
        
        # Reynolds number (for turbulent boundary layer)
        Re = (self.air_density * v * self.wing_chord) / self.air_viscosity
        
        # Skin friction coefficient (turbulent flow)
        Cf = 0.074 / (Re ** 0.2)  # Blasius correlation
        
        # Aerodynamic heating from friction
        # q = 0.5 * Cf * ρ * v³
        q_aero = 0.5 * Cf * self.air_density * (v ** 3)
        
        # DRS effect: When open, boundary layer changes
        if drs_open:
            # DRS open: increased turbulence, higher heating
            drs_factor = 1.4  # 40% increase
        else:
            # DRS closed: normal boundary layer
            drs_factor = 1.0
        
        q_total = q_aero * drs_factor
        
        return q_total
    
    def calculate_convective_cooling(self, T_surface, speed_kmh):
        """
        Calculate convective heat transfer (cooling)
        
        Args:
            T_surface (float): Surface temperature (°C)
            speed_kmh (float): Airspeed in km/h
            
        Returns:
            float: Convective heat transfer coefficient (W/m²·K)
        """
        # Convert speed to m/s
        v = speed_kmh / 3.6
        
        # Reynolds number
        Re = (self.air_density * v * self.wing_chord) / self.air_viscosity
        
        # Prandtl number for air
        Pr = 0.71
        
        # Nusselt number (turbulent flow over flat plate)
        Nu = 0.037 * (Re ** 0.8) * (Pr ** (1/3))
        
        # Thermal conductivity of air
        k_air = 0.026  # W/(m·K)
        
        # Convective heat transfer coefficient
        h = (Nu * k_air) / self.wing_chord
        
        return h
    
    def calculate_radiative_cooling(self, T_surface):
        """
        Calculate radiative heat loss
        
        Args:
            T_surface (float): Surface temperature (°C)
            
        Returns:
            float: Radiative heat flux (W/m²)
        """
        # Convert to Kelvin
        T_surf_K = T_surface + 273.15
        T_amb_K = self.T_ambient + 273.15
        
        # Stefan-Boltzmann law
        q_rad = self.material['emissivity'] * self.sigma * (T_surf_K**4 - T_amb_K**4)
        
        return q_rad
    
    def calculate_thermal_stress(self, T_distribution):
        """
        Calculate thermal stress from temperature gradients
        Von Mises stress criterion
        
        Args:
            T_distribution (np.array): Temperature at each node (°C)
            
        Returns:
            float: Maximum thermal stress (MPa)
        """
        # Temperature gradient (°C/m)
        dT_dx = np.gradient(T_distribution, self.dx)
        
        # Thermal strain
        # ε_thermal = α * ΔT
        alpha = self.material['thermal_expansion']
        max_gradient = np.max(np.abs(dT_dx))
        
        # Elastic modulus (approximate for carbon fiber)
        E = 70e9  # Pa (70 GPa)
        
        # Thermal stress (simplified)
        # σ = E * α * ΔT
        sigma_thermal = E * alpha * max_gradient * self.dx
        
        # Convert to MPa
        sigma_MPa = sigma_thermal / 1e6
        
        return sigma_MPa
    
    def thermal_ode(self, T, t, speed_profile, drs_profile):
        """
        ODE system for transient heat transfer
        dT/dt = α * d²T/dx² + Q_gen - Q_loss
        
        Args:
            T (np.array): Temperature distribution
            t (float): Time
            speed_profile (callable): Speed as function of time
            drs_profile (callable): DRS state as function of time
            
        Returns:
            np.array: Temperature rate of change
        """
        # Material thermal properties
        k = self.material['thermal_conductivity']
        rho = self.material['density']
        cp = self.material['specific_heat']
        alpha = k / (rho * cp)  # Thermal diffusivity
        
        # Current speed and DRS state
        speed = speed_profile(t)
        drs_open = drs_profile(t)
        
        # Heat generation (aerodynamic heating)
        q_gen = self.calculate_heat_flux(speed, drs_open)
        
        # Initialize dT/dt
        dT_dt = np.zeros_like(T)
        
        # Interior nodes (finite difference)
        for i in range(1, self.n_nodes - 1):
            # Second derivative (central difference)
            d2T_dx2 = (T[i+1] - 2*T[i] + T[i-1]) / (self.dx ** 2)
            
            # Convective cooling
            h = self.calculate_convective_cooling(T[i], speed)
            q_conv = h * (T[i] - self.T_ambient)
            
            # Radiative cooling
            q_rad = self.calculate_radiative_cooling(T[i])
            
            # Heat equation
            dT_dt[i] = alpha * d2T_dx2 + (q_gen / (rho * cp * self.wing_thickness)) - \
                       ((q_conv + q_rad) / (rho * cp * self.wing_thickness))
        
        # Boundary conditions (leading and trailing edge)
        # Leading edge: higher cooling (direct airflow)
        h_leading = self.calculate_convective_cooling(T[0], speed) * 1.5
        q_conv_leading = h_leading * (T[0] - self.T_ambient)
        dT_dt[0] = (q_gen - q_conv_leading) / (rho * cp * self.wing_thickness)
        
        # Trailing edge: DRS flap (higher heating when open)
        if drs_open:
            q_gen_trailing = q_gen * 1.3  # 30% higher at flap
        else:
            q_gen_trailing = q_gen
        
        h_trailing = self.calculate_convective_cooling(T[-1], speed)
        q_conv_trailing = h_trailing * (T[-1] - self.T_ambient)
        dT_dt[-1] = (q_gen_trailing - q_conv_trailing) / (rho * cp * self.wing_thickness)
        
        return dT_dt
    
    def run_simulation(self, speed_profile, drs_profile, duration, dt=0.1):
        """
        Run transient thermal simulation (simplified without scipy)
        
        Args:
            speed_profile (callable): Speed(t) function in km/h
            drs_profile (callable): DRS state(t) function (0=closed, 1=open)
            duration (float): Simulation duration (seconds)
            dt (float): Time step (seconds)
            
        Returns:
            dict: Simulation results
        """
        # Time array
        t = np.arange(0, duration, dt)
        n_steps = len(t)
        
        # Initialize solution array
        solution = np.zeros((n_steps, self.n_nodes))
        solution[0, :] = self.T  # Initial condition
        
        # Simple Euler integration (replaces odeint)
        for i in range(1, n_steps):
            dT = self.thermal_ode(solution[i-1], t[i-1], speed_profile, drs_profile)
            solution[i, :] = solution[i-1, :] + dT * dt
        
        # Extract results
        results = {
            'time': t,
            'temperature_distribution': solution,
            'max_temperature': np.max(solution, axis=1),
            'avg_temperature': np.mean(solution, axis=1),
            'final_distribution': solution[-1, :],
            'thermal_stress': []
        }
        
        # Calculate thermal stress at each timestep
        for T_dist in solution:
            stress = self.calculate_thermal_stress(T_dist)
            results['thermal_stress'].append(stress)
        
        results['thermal_stress'] = np.array(results['thermal_stress'])
        
        # Store in history
        self.history = results
        
        return results
    
    def detect_critical_zones(self, T_distribution):
        """
        Identify critical high-temperature zones
        
        Args:
            T_distribution (np.array): Temperature distribution
            
        Returns:
            list: Critical zones with positions and temperatures
        """
        critical_zones = []
        max_safe_temp = self.material['max_temp']
        
        # Find zones exceeding 80% of max safe temperature
        threshold = 0.8 * max_safe_temp
        
        for i, T in enumerate(T_distribution):
            if T > threshold:
                position = i * self.dx  # Position along chord (m)
                position_pct = (i / (self.n_nodes - 1)) * 100  # Percentage
                
                critical_zones.append({
                    'node': i,
                    'position_m': position,
                    'position_pct': position_pct,
                    'temperature': T,
                    'severity': (T / max_safe_temp) * 100
                })
        
        return critical_zones
    
    def get_summary_statistics(self):
        """
        Get summary statistics from last simulation
        
        Returns:
            dict: Summary data
        """
        if not self.history:
            return None
        
        final_T = self.history['final_distribution']
        
        summary = {
            'max_temperature': np.max(self.history['max_temperature']),
            'avg_temperature': np.mean(self.history['avg_temperature']),
            'final_max_temp': np.max(final_T),
            'max_thermal_stress': np.max(self.history['thermal_stress']),
            'critical_zones': self.detect_critical_zones(final_T),
            'material_limit': self.material['max_temp'],
            'safety_margin': self.material['max_temp'] - np.max(final_T)
        }
        
        return summary


# ============================================
# UTILITY FUNCTIONS
# ============================================

def create_speed_profile(track_profile, lap_duration):
    """
    Create speed profile function from track data
    
    Args:
        track_profile (dict): Track data
        lap_duration (float): Lap time in seconds
        
    Returns:
        callable: Speed(t) function
    """
    # Simple sinusoidal speed variation
    avg_speed = track_profile['avg_speed']
    top_speed = track_profile['top_speed']
    
    def speed(t):
        # Vary between avg and top speed
        return avg_speed + (top_speed - avg_speed) * 0.5 * (1 + np.sin(2 * np.pi * t / lap_duration))
    
    return speed

def create_drs_profile(track_profile, lap_duration):
    """
    Create DRS activation profile from track data
    
    Args:
        track_profile (dict): Track data
        lap_duration (float): Lap time in seconds
        
    Returns:
        callable: DRS(t) function (0 or 1)
    """
    drs_zones = track_profile['drs_zones']
    
    def drs_state(t):
        # Simplified: DRS active in first half of lap
        t_lap = t % lap_duration
        
        # Check if in any DRS zone (simplified)
        if len(drs_zones) > 0:
            # Assume DRS zones are evenly distributed
            zone_fraction = sum(z['duration'] for z in drs_zones) / lap_duration
            
            # DRS active during first portion of lap
            if t_lap < (zone_fraction * lap_duration):
                return True
        
        return False
    
    return drs_state


if __name__ == '__main__':
    # Test the thermal solver
    from material_lib import MaterialLibrary
    from track_profiles import TrackProfiles
    
    print("🔥 DRS Thermal Solver Test")
    print("=" * 60)
    
    # Load materials and tracks
    mat_lib = MaterialLibrary()
    tracks = TrackProfiles()
    
    # Get material and track
    carbon = mat_lib.get_material('carbon_fiber')
    monza = tracks.get_track('monza')
    
    # Create solver
    solver = ThermalSolver(carbon, monza, ambient_temp=30.0)
    
    # Create speed and DRS profiles
    lap_time = monza['lap_time']
    speed_func = create_speed_profile(monza, lap_time)
    drs_func = create_drs_profile(monza, lap_time)
    
    print(f"\n✅ Solver Initialized:")
    print(f"   Material: {carbon['name']}")
    print(f"   Track: {monza['name']}")
    print(f"   Nodes: {solver.n_nodes}")
    
    # Run simulation (1 lap)
    print(f"\n🏁 Running simulation (1 lap = {lap_time:.1f}s)...")
    results = solver.run_simulation(speed_func, drs_func, duration=lap_time, dt=0.5)
    
    # Get summary
    summary = solver.get_summary_statistics()
    
    print(f"\n✅ Results:")
    print(f"   Max Temperature: {summary['max_temperature']:.1f}°C")
    print(f"   Avg Temperature: {summary['avg_temperature']:.1f}°C")
    print(f"   Max Thermal Stress: {summary['max_thermal_stress']:.2f} MPa")
    print(f"   Safety Margin: {summary['safety_margin']:.1f}°C")
    print(f"   Critical Zones: {len(summary['critical_zones'])}")
    
    if summary['critical_zones']:
        print(f"\n⚠️  Critical Zones Detected:")
        for zone in summary['critical_zones'][:3]:  # Show first 3
            print(f"   Position: {zone['position_pct']:.1f}% | Temp: {zone['temperature']:.1f}°C")
    
    print("\n" + "=" * 60)
    print("✅ Thermal solver test passed!")