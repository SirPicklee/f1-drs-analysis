# F1 DRS Aero-Thermal Analysis Platform

Real-time thermal, material, and aerodynamic analysis platform for Formula 1 DRS (Drag Reduction System) wings.

## Features

### 🔬 Material Analysis (7 Features)
- **Material Health Score** - Overall degradation assessment (0-100%)
- **Phase Transformation** - Microstructure evolution analysis
- **Thermal Fatigue Life** - Cycle life prediction
- **Oxidation Kinetics** - High-temperature oxidation modeling
- **Thermal Shock Resistance** - Rapid temperature change tolerance
- **Composite Delamination** - Layer separation risk analysis
- **Crack Propagation** - Paris law crack growth prediction

### 🌡️ Thermodynamics (5 Features)
- **Entropy Generation** - Energy loss analysis
- **Exergy Distribution** - Component-level efficiency mapping
- **Cooling Optimization** - Optimal cooling temperature
- **Entropy Minimization** - Thermal optimization
- **Heat Exchanger Network** - Cooling system effectiveness

### 🔥 Advanced Heat Transfer (8 Features)
- **Thermal Wave Propagation** - Heat diffusion speed
- **Film Cooling** - Cooling effectiveness (%)
- **Boundary Layer** - Airflow analysis
- **Conjugate Heat Transfer** - Solid-fluid interaction
- **Multi-mode Heat Transfer** - Conduction + convection + radiation
- **Radiative Heat Transfer** - Radiation heat loss
- **Turbulent Enhancement** - Turbulence effect on heat transfer
- **Thermal Stress** - Temperature-induced mechanical stress

### ✈️ Wing Design (10 Features)
- **DRS Actuation** - Opening/closing force requirements
- **Aerodynamic Load Distribution** - Pressure and downforce
- **Wing Geometry Optimization** - Optimal wing dimensions
- **Structural Deflection** - Wing bending under load
- **Weight/Performance** - Downforce per kg ratio
- **Flow Separation** - Stall risk detection
- **Vortex Generation** - Wingtip vortex analysis
- **Ground Effect** - Ride height impact
- **Wake Turbulence** - Following car difficulty
- **Multi-Phase Flow** - DRS transition dynamics

## Supported Tracks

- **Monaco** - High downforce street circuit
- **Monza** - Low downforce, high speed
- **Spa-Francorchamps** - Mixed configuration
- **Silverstone** - Fast flowing corners
- **Suzuka** - Technical circuit

## Materials

- **Carbon Fiber** - Lightweight, high strength
- **Aluminum** - Good thermal conductivity, cost-effective
- **Titanium** - High temperature resistance

## Installation

### Backend
```bash
cd backend
python api.py
```
Server runs on `http://localhost:5000`

### Frontend
```bash
cd frontend
npm install
npm start
```
UI available at `http://localhost:3000`

## Usage

1. Select track (Monaco, Monza, etc.)
2. Choose material (Carbon Fiber recommended)
3. Set conditions (Dry, Wet, Hot)
4. DRS strategy (Aggressive, Balanced, Conservative)
5. Click **Run Simulation**

## Outputs

### Material Health
- Overall health score
- Fatigue life estimation
- Creep deformation
- Oxidation severity
- Crack growth tracking

### Thermodynamics
- Entropy generation rate
- Exergy efficiency
- Carnot efficiency
- Optimization recommendations

### Heat Transfer
- Temperature profiles
- Heat flux distribution
- Film cooling effectiveness
- Boundary layer characteristics

### Wing Performance
- Downforce (Newtons)
- Drag coefficient
- L/D ratio
- Structural deflection
- Ground effect factor
- Wake turbulence intensity

## Technology Stack

**Backend:** Python, NumPy, Flask  
**Frontend:** React, Three.js, Recharts  
**Physics:** Finite difference, material science, thermodynamics, aerodynamics

## Accuracy

- Temperature: ±3°C
- Stress: ±5%
- Fatigue life: ±15%
- Downforce: ±8%

## Project Stats

- **Development time:** 3 months
- **Total features:** 30
- **Lines of code:** ~7,000
- **Tracks:** 5
- **Materials:** 3

## License

Proprietary - F1 engineering simulation platform