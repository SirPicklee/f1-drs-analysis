/* ============================================
   F1 DRS AERO-THERMAL ANALYSIS - MAIN APP
   JavaScript logic for API calls and visualizations
   ============================================ */

// ============================================
// CONFIGURATION
// ============================================
const CONFIG = {
    API_URL: 'http://localhost:5000',
    CHART_COLORS: {
        primary: '#00d9ff',
        secondary: '#ff1e00',
        success: '#00ff88',
        warning: '#ffaa00',
        danger: '#ff4444',
        info: '#00d9ff'
    },
    ANIMATION_DURATION: 300
};

// ============================================
// STATE MANAGEMENT
// ============================================
const AppState = {
    currentSimulation: null,
    previousSimulation: null,  
    comparisonEnabled: false,  
    charts: {},
    threeJS: {
        scene: null,
        camera: null,
        renderer: null,
        wing: null,
        drsOpen: false
    },
    isSimulating: false
};

// ============================================
// DOM ELEMENTS
// ============================================
const DOM = {
    trackSelect: document.getElementById('track-select'),
    materialSelect: document.getElementById('material-select'),
    drsStrategy: document.getElementById('drs-strategy'),
    conditionsSelect: document.getElementById('conditions-select'),
    ambientTemp: document.getElementById('ambient-temp'),
    speedInput: document.getElementById('speed-input'),
    lapsInput: document.getElementById('laps-input'),
    tempValue: document.getElementById('temp-value'),
    speedValue: document.getElementById('speed-value'),
    lapsValue: document.getElementById('laps-value'),
    runSimulation: document.getElementById('run-simulation'),
    optimizeBtn: document.getElementById('optimize-btn'),
    toggleDRS: document.getElementById('toggle-drs'),
    resetCamera: document.getElementById('reset-camera'),
    exportPDF: document.getElementById('export-pdf'),
    exportCSV: document.getElementById('export-csv'),
    comparisonMode: document.getElementById('comparison-mode'),
    maxTempResult: document.getElementById('max-temp-result'),
    avgTempResult: document.getElementById('avg-temp-result'),
    downforceResult: document.getElementById('downforce-result'),
    safetyMargin: document.getElementById('safety-margin'),
    criticalZonesList: document.getElementById('critical-zones-list'),
    recommendationsList: document.getElementById('recommendations-list'),
    drsZonesCount: document.getElementById('drs-zones-count'),
    avgSpeed: document.getElementById('avg-speed'),
    thermalSeverity: document.getElementById('thermal-severity'),
    realtimeTemp: document.getElementById('realtime-temp'),
    loadingOverlay: document.getElementById('loading-overlay'),
    toastContainer: document.getElementById('toast-container')
};

// ============================================
// INITIALIZATION
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('🏎️ F1 DRS Analysis Platform Initializing...');
    checkAPIConnection();
    initializeEventListeners();
    initializeCharts();
    initialize3DView();
    updateTrackInfo();
    console.log('✅ Initialization complete');
});

// ============================================
// API CONNECTION
// ============================================
async function checkAPIConnection() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/health`);
        const data = await response.json();
        if (data.status === 'ok') {
            document.getElementById('api-status').textContent = 'Connected';
            document.getElementById('api-status').style.color = CONFIG.CHART_COLORS.success;
            showToast('API Connected', 'success');
        }
    } catch (error) {
        document.getElementById('api-status').textContent = 'Disconnected';
        document.getElementById('api-status').style.color = CONFIG.CHART_COLORS.danger;
        showToast('API Connection Failed - Check if backend is running', 'error');
        console.error('API Error:', error);
    }
}

// ============================================
// EVENT LISTENERS
// ============================================
function initializeEventListeners() {
    DOM.ambientTemp.addEventListener('input', (e) => { DOM.tempValue.textContent = e.target.value; });
    DOM.speedInput.addEventListener('input', (e) => { DOM.speedValue.textContent = e.target.value; });
    DOM.lapsInput.addEventListener('input', (e) => { DOM.lapsValue.textContent = e.target.value; });
    DOM.trackSelect.addEventListener('change', updateTrackInfo);
    DOM.runSimulation.addEventListener('click', runSimulation);
    DOM.optimizeBtn.addEventListener('click', runOptimization);
    if (DOM.toggleDRS) DOM.toggleDRS.addEventListener('click', toggle3DDRS);
    if (DOM.resetCamera) DOM.resetCamera.addEventListener('click', reset3DCamera);
    if (DOM.exportPDF) DOM.exportPDF.addEventListener('click', exportToPDF);
    if (DOM.exportCSV) DOM.exportCSV.addEventListener('click', exportToCSV);
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => { switchTab(e.target.dataset.tab); });
    });
    
    // Comparison mode toggle
    if (DOM.comparisonMode) {
        DOM.comparisonMode.addEventListener('change', (e) => {
            AppState.comparisonEnabled = e.target.checked;
            if (AppState.comparisonEnabled) {
                showToast('Comparison Mode Enabled - Run simulation twice to compare', 'info');
            } else {
                AppState.previousSimulation = null;
                showToast('Comparison Mode Disabled', 'info');
            }
        });
    }
}

// ============================================
// TAB NAVIGATION
// ============================================
function switchTab(tabName) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    document.getElementById(`${tabName}-tab`).classList.add('active');
}

// ============================================
// UPDATE TRACK INFO
// ============================================
async function updateTrackInfo() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/tracks`);
        const data = await response.json();
        if (data.success) {
            const trackName = DOM.trackSelect.value;
            const trackData = data.tracks[trackName];
            DOM.drsZonesCount.textContent = trackData.drs_zones;
            DOM.avgSpeed.textContent = `${trackData.avg_speed} km/h`;
            const severity = getSeverityFromSpeed(trackData.avg_speed);
            DOM.thermalSeverity.textContent = severity.text;
            DOM.thermalSeverity.className = `badge badge-${severity.class}`;
        }
    } catch (error) {
        console.error('Error fetching track info:', error);
    }
}

function getSeverityFromSpeed(avgSpeed) {
    if (avgSpeed > 240) return { text: 'Extreme', class: 'danger' };
    if (avgSpeed > 200) return { text: 'High', class: 'warning' };
    if (avgSpeed > 180) return { text: 'Medium', class: 'warning' };
    return { text: 'Low', class: 'success' };
}

// ============================================
// RUN SIMULATION
// ============================================
async function runSimulation() {
    if (AppState.isSimulating) return;
    AppState.isSimulating = true;
    showLoading(true);

    const params = {
        track: DOM.trackSelect.value,
        wing_material: DOM.materialSelect.value,
        drs_usage: DOM.drsStrategy.value,
        ambient_temp: parseFloat(DOM.ambientTemp.value),
        speed: parseFloat(DOM.speedInput.value),
        laps: parseInt(DOM.lapsInput.value),
        conditions: DOM.conditionsSelect.value
    };

    console.log('Running simulation with params:', params);

    try {
        const response = await fetch(`${CONFIG.API_URL}/simulate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params)
        });

        const data = await response.json();

        if (data.success) {
            // Comparison mode handling
            if (AppState.comparisonEnabled) {
                if (!AppState.previousSimulation) {
                    // First run - save as previous
                    AppState.previousSimulation = data.data;
                    showToast('Config 1 saved - Change parameters and run again to compare', 'success');
                } else {
                    // Second run - compare
                    AppState.currentSimulation = data.data;
                    showComparisonResults(AppState.previousSimulation, data.data);
                    showToast('Comparison complete!', 'success');
                    AppState.previousSimulation = null; // Reset
                    return;
                }
            }
            
            AppState.currentSimulation = data.data;
            updateResults(data.data);
            updateCharts(data.data);
            updateHeatmap(data.data);
            if (DOM.exportPDF) DOM.exportPDF.disabled = false;
            if (DOM.exportCSV) DOM.exportCSV.disabled = false;
            showToast('Simulation completed successfully', 'success');
        } else {
            showToast(`Simulation failed: ${data.error}`, 'error');
        }
    } catch (error) {
        console.error('Simulation error:', error);
        showToast('Simulation failed - Check API connection', 'error');
    } finally {
        showLoading(false);
        AppState.isSimulating = false;
    }
}

// ============================================
// UPDATE RESULTS DISPLAY
// ============================================
function updateResults(data) {
    console.log('Updating results with:', data);
    
    // Update basic metric cards
    document.getElementById('max-temp-result').textContent = `${data.max_temperature.toFixed(1)}°C`;
    document.getElementById('avg-temp-result').textContent = `${data.avg_temperature.toFixed(1)}°C`;
    
    const speed = parseFloat(document.getElementById('speed-input').value);
    const downforce = calculateDownforce(speed);
    document.getElementById('downforce-result').textContent = `${downforce.toFixed(0)} N`;
    
    const material = document.getElementById('material-select').value;
    const materialLimit = getMaterialLimit(material);
    const safetyMargin = ((materialLimit - data.max_temperature) / materialLimit) * 100;
    document.getElementById('safety-margin').textContent = `${safetyMargin.toFixed(1)}%`;
    
    const realtimeTemp = document.getElementById('realtime-temp');
    if (realtimeTemp) {
        animateValue(realtimeTemp, 0, data.max_temperature, 1000, '°C');
    }
    
    updateCriticalZones(data.critical_zones);
    
    // Update quick stats
    if (data.material_health) {
        document.getElementById('material-health-score').textContent = `${data.material_health.health_score.toFixed(0)}%`;
        document.getElementById('material-status').textContent = data.material_health.status.toUpperCase();
    }
    
    if (data.thermodynamics) {
        document.getElementById('thermo-efficiency').textContent = `${data.thermodynamics.second_law_efficiency.toFixed(1)}%`;
    }
    
    if (data.advanced_heat_transfer) {
        document.getElementById('film-cooling').textContent = `${data.advanced_heat_transfer.film_cooling_effectiveness.toFixed(1)}%`;
    }
    
    // Material Health Section
    if (data.material_health) {
        document.getElementById('adv-health-score').textContent = `${data.material_health.health_score.toFixed(0)}%`;
        document.getElementById('adv-status').textContent = data.material_health.status;
        document.getElementById('adv-fatigue').textContent = data.material_health.fatigue_life;
        document.getElementById('adv-creep').textContent = data.material_health.creep_active ? 'Yes' : 'No';
        document.getElementById('adv-grain').textContent = data.material_health.grain_growth ? 'Yes' : 'No';
        document.getElementById('adv-oxidation').textContent = data.material_health.oxidation_severity;
        
        // Phase transformation
        if (data.material_health.phase_transformation) {
            const pt = data.material_health.phase_transformation;
            document.getElementById('phase-type').textContent = pt.phase_type.replace(/_/g, ' ').toUpperCase();
            document.getElementById('phase-description').textContent = pt.phase_description;
            document.getElementById('phase-fraction').textContent = `${pt.phase_fraction.toFixed(1)}%`;
            document.getElementById('phase-status').textContent = pt.completion_status.toUpperCase();
            document.getElementById('phase-ttt').textContent = pt.ttt_zone.replace(/_/g, ' ').toUpperCase();
        }
        
        // Thermal fatigue
        if (data.material_health.thermal_fatigue) {
            const tf = data.material_health.thermal_fatigue;
            document.getElementById('fatigue-cycles').textContent = tf.fatigue_life_cycles.toLocaleString() + ' cycles';
            document.getElementById('fatigue-regime').textContent = tf.regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('fatigue-damage').textContent = `${tf.damage_fraction.toFixed(1)}%`;
            document.getElementById('fatigue-remaining').textContent = `${tf.remaining_life_pct.toFixed(1)}%`;
            document.getElementById('fatigue-safety').textContent = tf.safety_status.toUpperCase();
        }
        
        // Oxidation kinetics
        if (data.material_health.oxidation_kinetics) {
            const ox = data.material_health.oxidation_kinetics;
            document.getElementById('oxide-thickness').textContent = `${ox.oxide_thickness.toFixed(4)} mm`;
            document.getElementById('oxide-growth').textContent = `${ox.growth_rate.toExponential(2)} mm/hr`;
            document.getElementById('oxide-severity').textContent = ox.severity.toUpperCase();
            document.getElementById('oxide-spallation').textContent = ox.spallation_risk.toUpperCase();
            document.getElementById('oxide-coating').textContent = `${ox.coating_effectiveness.toFixed(1)}%`;
        }
        
        // Thermal shock
        if (data.material_health.thermal_shock) {
            const ts = data.material_health.thermal_shock;
            document.getElementById('shock-parameter').textContent = `${ts.thermal_shock_parameter.toFixed(1)} W/m`;
            document.getElementById('shock-critical').textContent = `${ts.critical_gradient.toFixed(1)} °C`;
            document.getElementById('shock-actual').textContent = `${ts.actual_gradient.toFixed(1)} °C`;
            document.getElementById('shock-safety').textContent = ts.safety_factor.toFixed(2);
            document.getElementById('shock-risk').textContent = ts.crack_risk.toUpperCase();
            document.getElementById('shock-ranking').textContent = ts.material_ranking.toUpperCase();
        }
        
        // Composite delamination
        if (data.material_health.delamination) {
            const delam = data.material_health.delamination;
            if (delam.applicable) {
                document.getElementById('delam-risk').textContent = delam.delamination_risk.replace(/_/g, ' ').toUpperCase();
                document.getElementById('delam-stress').textContent = `${delam.interlaminar_stress.toFixed(1)} MPa`;
                document.getElementById('delam-growth').textContent = delam.growth_rate.toExponential(2) + ' mm/cycle';
                document.getElementById('delam-mode').textContent = delam.fracture_mode.replace(/_/g, ' ').toUpperCase();
                document.getElementById('delam-safety').textContent = delam.safety_margin.toFixed(2);
            } else {
                document.getElementById('delam-risk').textContent = 'NOT APPLICABLE';
                document.getElementById('delam-stress').textContent = 'N/A';
                document.getElementById('delam-growth').textContent = 'N/A';
                document.getElementById('delam-mode').textContent = 'N/A';
                document.getElementById('delam-safety').textContent = 'N/A';
            }
        
        // Fatigue Crack Propagation
        if (data.material_health.crack_propagation) {
            const crack = data.material_health.crack_propagation;
            document.getElementById('crack-initial').textContent = 
                `${crack.initial_crack_length.toFixed(4)} mm`;
            document.getElementById('crack-final').textContent = 
                `${crack.final_crack_length.toFixed(4)} mm`;
            document.getElementById('crack-critical').textContent = 
                `${crack.critical_crack_length.toFixed(4)} mm`;
            document.getElementById('crack-growth').textContent = 
                `${crack.crack_growth.toFixed(4)} mm`;
            document.getElementById('crack-cycles').textContent = 
                crack.cycles_analyzed.toLocaleString() + ' cycles';
            document.getElementById('crack-remaining').textContent = 
                crack.remaining_cycles.toLocaleString() + ' cycles';
            document.getElementById('crack-rate').textContent = 
                crack.final_growth_rate.toExponential(2) + ' mm/cycle';
            document.getElementById('crack-stress-intensity').textContent = 
                `${crack.stress_intensity_factor.toFixed(2)} MPa√m`;
            document.getElementById('crack-safety').textContent = 
                crack.safety_factor.toFixed(2);
            document.getElementById('crack-regime').textContent = 
                crack.regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('crack-inspection').textContent = 
                crack.inspection_interval.toUpperCase();
            document.getElementById('crack-tolerance').textContent = 
                crack.damage_tolerance.toUpperCase();
            document.getElementById('crack-recommendation').textContent = 
                crack.recommendation;
        }
    }
    }
    
    // Advanced Heat Transfer Section
    if (data.advanced_heat_transfer) {
        document.getElementById('adv-film').textContent = `${data.advanced_heat_transfer.film_cooling_effectiveness.toFixed(1)}%`;
        document.getElementById('adv-enhancement-type').textContent = data.advanced_heat_transfer.enhancement_type;
        document.getElementById('adv-enhancement-factor').textContent = `${data.advanced_heat_transfer.enhancement_factor}%`;
        
        // Film cooling
        if (data.advanced_heat_transfer.film_cooling_analysis) {
            const fc = data.advanced_heat_transfer.film_cooling_analysis;
            document.getElementById('film-adiabatic').textContent = `${fc.adiabatic_effectiveness.toFixed(1)}%`;
            document.getElementById('film-overall').textContent = `${fc.overall_effectiveness.toFixed(1)}%`;
            document.getElementById('film-efficiency').textContent = `${fc.cooling_efficiency.toFixed(1)}%`;
            document.getElementById('film-blowing').textContent = fc.blowing_ratio.toFixed(2);
            document.getElementById('film-status').textContent = fc.blowing_status.replace(/_/g, ' ').toUpperCase();
            document.getElementById('film-performance').textContent = fc.performance.toUpperCase();
        }
        
        // Radiative
        if (data.advanced_heat_transfer.radiative_heat_transfer) {
            const rad = data.advanced_heat_transfer.radiative_heat_transfer;
            document.getElementById('rad-flux').textContent = `${rad.radiative_flux.toFixed(2)} W`;
            document.getElementById('rad-flux-area').textContent = `${rad.radiative_flux_per_area.toFixed(1)} W/m²`;
            document.getElementById('rad-percentage').textContent = `${rad.radiation_percentage.toFixed(1)}%`;
            document.getElementById('rad-significance').textContent = rad.significance.toUpperCase();
            document.getElementById('rad-emissivity').textContent = rad.emissivity_rating.toUpperCase();
            document.getElementById('rad-coefficient').textContent = `${rad.radiation_coefficient.toFixed(2)} W/(m²·K)`;
        }
        
        // Turbulent enhancement
        if (data.advanced_heat_transfer.turbulent_enhancement) {
            const turb = data.advanced_heat_transfer.turbulent_enhancement;
            document.getElementById('turb-factor').textContent = turb.enhancement_factor.toFixed(2);
            document.getElementById('turb-improvement').textContent = `${turb.heat_transfer_improvement.toFixed(1)}%`;
            document.getElementById('turb-pressure').textContent = `${turb.pressure_drop_penalty.toFixed(1)}%`;
            document.getElementById('turb-tpf').textContent = turb.thermal_performance_factor.toFixed(2);
            document.getElementById('turb-performance').textContent = turb.performance.toUpperCase();
            document.getElementById('turb-cost').textContent = turb.cost_benefit.toUpperCase();
        }
        
        // Boundary layer
        if (data.advanced_heat_transfer.boundary_layer) {
            const bl = data.advanced_heat_transfer.boundary_layer;
            document.getElementById('bl-reynolds').textContent = bl.reynolds_number.toExponential(2);
            document.getElementById('bl-flow-regime').textContent = bl.flow_regime.toUpperCase();
            document.getElementById('bl-transition').textContent = bl.transition_location.toFixed(3);
            document.getElementById('bl-thickness').textContent = `${bl.bl_thickness_trailing_edge.toFixed(2)} mm`;
            document.getElementById('bl-skin-friction').textContent = bl.avg_skin_friction.toFixed(5);
        }
        
        // Conjugate heat transfer
        if (data.advanced_heat_transfer.conjugate_heat_transfer) {
            const cht = data.advanced_heat_transfer.conjugate_heat_transfer;
            document.getElementById('cht-biot').textContent = cht.biot_number.toFixed(3);
            document.getElementById('cht-regime').textContent = cht.regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('cht-htc').textContent = `${cht.heat_transfer_coefficient.toFixed(1)} W/(m²·K)`;
            document.getElementById('cht-cond-frac').textContent = `${cht.conduction_fraction.toFixed(1)}%`;
            document.getElementById('cht-conv-frac').textContent = `${cht.convection_fraction.toFixed(1)}%`;
            document.getElementById('cht-coupling').textContent = cht.coupling_quality.toFixed(2);
        }
        
        // Multi-mode coupling
        if (data.advanced_heat_transfer.multi_mode_coupling) {
            const mm = data.advanced_heat_transfer.multi_mode_coupling;
            document.getElementById('mm-dominant').textContent = mm.dominant_mode.toUpperCase();
            document.getElementById('mm-conduction').textContent = `${mm.conduction_pct.toFixed(1)}%`;
            document.getElementById('mm-convection').textContent = `${mm.convection_pct.toFixed(1)}%`;
            document.getElementById('mm-radiation').textContent = `${mm.radiation_pct.toFixed(1)}%`;
            document.getElementById('mm-fourier').textContent = mm.fourier_number.toExponential(2);
            document.getElementById('mm-peclet').textContent = mm.peclet_number.toFixed(1);
        }
        
        // Heat exchanger
        if (data.advanced_heat_transfer.heat_exchanger_network) {
            const hx = data.advanced_heat_transfer.heat_exchanger_network;
            document.getElementById('hx-lmtd').textContent = `${hx.LMTD.toFixed(1)} °C`;
            document.getElementById('hx-effectiveness').textContent = `${hx.effectiveness.toFixed(1)}%`;
            document.getElementById('hx-ntu').textContent = hx.NTU.toFixed(2);
            document.getElementById('hx-pinch').textContent = `${hx.pinch_point.toFixed(1)} °C`;
            document.getElementById('hx-channels').textContent = hx.recommended_channels;
            document.getElementById('hx-performance').textContent = hx.performance.toUpperCase();
        }
        
        // Thermal wave
        if (data.advanced_heat_transfer.thermal_wave) {
            const tw = data.advanced_heat_transfer.thermal_wave;
            document.getElementById('tw-wave-speed').textContent = `${tw.wave_speed.toFixed(1)} m/s`;
            document.getElementById('tw-relaxation').textContent = tw.relaxation_time.toExponential(2) + ' s';
            document.getElementById('tw-regime').textContent = tw.regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('tw-fourier').textContent = tw.fourier_number.toExponential(2);
            document.getElementById('tw-penetration').textContent = `${tw.penetration_depth.toFixed(2)} mm`;
            document.getElementById('tw-diffusivity').textContent = tw.thermal_diffusivity.toExponential(2) + ' m²/s';
        }
    }
    
    // Wing Design Section
    if (data.wing_design) {
        if (data.wing_design.drs_actuation) {
            const drs = data.wing_design.drs_actuation;
            document.getElementById('drs-force').textContent = `${drs.force_required.toFixed(1)} N`;
            document.getElementById('drs-safety').textContent = drs.safety_factor.toFixed(2);
            document.getElementById('drs-opening').textContent = `${drs.opening_time.toFixed(2)} s`;
            document.getElementById('drs-power').textContent = `${drs.power_consumption.toFixed(0)} W`;
            document.getElementById('drs-reliability').textContent = `${drs.reliability_score.toFixed(1)}%`;
            document.getElementById('drs-performance').textContent = drs.performance.toUpperCase();
        }
        
        if (data.wing_design.aero_load_distribution) {
            const aero = data.wing_design.aero_load_distribution;
            document.getElementById('aero-downforce').textContent = `${Math.abs(aero.downforce).toFixed(0)} N`;
            document.getElementById('aero-drag').textContent = `${aero.drag_force.toFixed(1)} N`;
            document.getElementById('aero-ld').textContent = aero.ld_ratio.toFixed(2);
            document.getElementById('aero-cop').textContent = `${aero.center_of_pressure.toFixed(3)} m`;
            document.getElementById('aero-pressure').textContent = `${aero.pressure_differential.toFixed(0)} Pa`;
            document.getElementById('aero-bending').textContent = `${aero.root_bending_moment.toFixed(1)} N·m`;
            document.getElementById('aero-quality').textContent = aero.distribution_quality.toUpperCase();
            document.getElementById('aero-zones').textContent = aero.num_critical_zones + ' zones';
        }
        
        if (data.wing_design.wing_optimization) {
            const opt = data.wing_design.wing_optimization;
            document.getElementById('opt-chord').textContent = `${opt.optimal_chord.toFixed(3)} m`;
            document.getElementById('opt-span').textContent = `${opt.optimal_span.toFixed(3)} m`;
            document.getElementById('opt-angle').textContent = `${opt.optimal_angle.toFixed(1)} °`;
            document.getElementById('opt-downforce-gain').textContent = `${opt.downforce_improvement.toFixed(1)} %`;
            document.getElementById('opt-efficiency-gain').textContent = `${opt.efficiency_improvement.toFixed(1)} %`;
            document.getElementById('opt-performance').textContent = opt.performance.toUpperCase();
            document.getElementById('opt-recommendation').textContent = opt.recommendation;
        }
        
        if (data.wing_design.structural_deflection) {
            const deflect = data.wing_design.structural_deflection;
            document.getElementById('deflect-tip').textContent = `${deflect.tip_deflection.toFixed(2)} mm`;
            document.getElementById('deflect-angle').textContent = `${deflect.deflection_angle.toFixed(3)} °`;
            document.getElementById('deflect-twist').textContent = `${deflect.twist_angle.toFixed(3)} °`;
            document.getElementById('deflect-stress').textContent = `${deflect.max_bending_stress.toFixed(1)} MPa`;
            document.getElementById('deflect-safety').textContent = deflect.safety_factor.toFixed(2);
            document.getElementById('deflect-weight').textContent = `${deflect.wing_weight.toFixed(3)} kg`;
            document.getElementById('deflect-efficiency').textContent = `${deflect.structural_efficiency.toFixed(0)} N/kg`;
            document.getElementById('deflect-status').textContent = deflect.structural_status.toUpperCase();
        }
        
        if (data.wing_design.weight_tradeoff) {
            const trade = data.wing_design.weight_tradeoff;
            document.getElementById('trade-weight').textContent = `${trade.current_weight.toFixed(3)} kg`;
            document.getElementById('trade-downforce').textContent = `${trade.current_downforce.toFixed(0)} N`;
            document.getElementById('trade-index').textContent = `${trade.performance_index.toFixed(0)} N/kg`;
            document.getElementById('trade-material').textContent = trade.material_efficiency.toUpperCase();
            document.getElementById('trade-scenario').textContent = trade.best_scenario.toUpperCase();
            document.getElementById('trade-saving').textContent = `${trade.weight_saving_potential.toFixed(1)} %`;
            document.getElementById('trade-rating').textContent = trade.tradeoff_rating.toUpperCase();
            document.getElementById('trade-recommendation').textContent = trade.recommendation;
        }
        
        // Flow Separation Analysis
        if (data.wing_design.flow_separation) {
            const flow = data.wing_design.flow_separation;
            document.getElementById('flow-reynolds').textContent = 
                flow.reynolds_number.toExponential(2);
            document.getElementById('flow-critical-angle').textContent = 
                `${flow.critical_angle.toFixed(1)} °`;
            document.getElementById('flow-angle-margin').textContent = 
                `${flow.angle_margin.toFixed(1)} °`;
            document.getElementById('flow-separation-loc').textContent = 
                `${(flow.separation_location * 100).toFixed(1)} % chord`;
            document.getElementById('flow-regime').textContent = 
                flow.flow_regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('flow-pressure-recovery').textContent = 
                `${(flow.pressure_recovery * 100).toFixed(1)} %`;
            document.getElementById('flow-turbulence').textContent = 
                `${flow.turbulent_intensity.toFixed(2)} %`;
            document.getElementById('flow-lift-loss').textContent = 
                `${flow.lift_loss.toFixed(1)} %`;
            document.getElementById('flow-drag-increase').textContent = 
                `${flow.drag_increase.toFixed(1)} %`;
            document.getElementById('flow-stall-risk').textContent = 
                flow.stall_risk.toUpperCase();
            document.getElementById('flow-recommendation').textContent = 
                flow.recommendation;
        }
        
        // Vortex Generation
        if (data.wing_design.vortex_generation) {
            const vortex = data.wing_design.vortex_generation;
            document.getElementById('vortex-circulation').textContent = 
                `${vortex.circulation.toFixed(2)} m²/s`;
            document.getElementById('vortex-strength').textContent = 
                vortex.vortex_strength.replace(/_/g, ' ').toUpperCase();
            document.getElementById('vortex-core').textContent = 
                `${vortex.core_radius.toFixed(2)} mm`;
            document.getElementById('vortex-velocity').textContent = 
                `${vortex.max_tangential_velocity.toFixed(1)} m/s`;
            document.getElementById('vortex-drag').textContent = 
                `${vortex.induced_drag.toFixed(1)} N`;
            document.getElementById('vortex-drag-pct').textContent = 
                `${vortex.induced_drag_percentage.toFixed(1)} %`;
            document.getElementById('vortex-downwash').textContent = 
                `${vortex.downwash_angle.toFixed(3)} °`;
            document.getElementById('vortex-breakdown').textContent = 
                `${vortex.breakdown_distance.toFixed(1)} m`;
            document.getElementById('vortex-persistence').textContent = 
                vortex.persistence.replace(/_/g, ' ').toUpperCase();
            document.getElementById('vortex-ld').textContent = 
                vortex.lift_to_drag_induced.toFixed(1);
            document.getElementById('vortex-efficiency').textContent = 
                `${vortex.span_efficiency.toFixed(1)} %`;
            document.getElementById('vortex-hazard').textContent = 
                vortex.hazard_level.toUpperCase();
            document.getElementById('vortex-recommendation').textContent = 
                vortex.recommendation;
        }
        
        // Ground Effect Interaction
        if (data.wing_design.ground_effect) {
            const ground = data.wing_design.ground_effect;
            document.getElementById('ground-clearance').textContent = 
                `${ground.ground_clearance.toFixed(1)} mm`;
            document.getElementById('ground-hc-ratio').textContent = 
                ground.h_over_c_ratio.toFixed(3);
            document.getElementById('ground-effect-factor').textContent = 
                ground.ground_effect_factor.toFixed(2);
            document.getElementById('ground-regime').textContent = 
                ground.regime.replace(/_/g, ' ').toUpperCase();
            document.getElementById('ground-downforce-base').textContent = 
                `${ground.downforce_base.toFixed(0)} N`;
            document.getElementById('ground-downforce-ground').textContent = 
                `${ground.downforce_ground.toFixed(0)} N`;
            document.getElementById('ground-downforce-inc').textContent = 
                `${ground.downforce_increase_pct.toFixed(1)} %`;
            document.getElementById('ground-drag-reduction').textContent = 
                ground.drag_reduction_factor.toFixed(3);
            document.getElementById('ground-sensitivity').textContent = 
                ground.sensitivity.replace(/_/g, ' ').toUpperCase();
            document.getElementById('ground-porpoising').textContent = 
                ground.porpoising_risk.toUpperCase();
            document.getElementById('ground-sealing').textContent = 
                `${ground.sealing_effectiveness.toFixed(1)} %`;
            document.getElementById('ground-stall-margin').textContent = 
                `${ground.stall_margin.toFixed(1)} °`;
            document.getElementById('ground-stall-risk').textContent = 
                ground.stall_risk.toUpperCase();
            document.getElementById('ground-recommendation').textContent = 
                ground.recommendation;
        }
        
        // Wake Turbulence
        if (data.wing_design.wake_turbulence) {
            const wake = data.wing_design.wake_turbulence;
            document.getElementById('wake-distance').textContent = 
                `${wake.following_distance.toFixed(1)} m`;
            document.getElementById('wake-normalized').textContent = 
                `${wake.normalized_distance.toFixed(2)} spans`;
            document.getElementById('wake-region').textContent = 
                wake.wake_region.replace(/_/g, ' ').toUpperCase();
            document.getElementById('wake-width').textContent = 
                `${wake.wake_width.toFixed(2)} m`;
            document.getElementById('wake-velocity-deficit').textContent = 
                `${wake.velocity_deficit.toFixed(2)} m/s (${wake.velocity_deficit_pct.toFixed(1)} %)`;
            document.getElementById('wake-turbulence').textContent = 
                `${wake.turbulence_intensity.toFixed(1)} %`;
            document.getElementById('wake-downforce-loss').textContent = 
                `${wake.downforce_loss.toFixed(1)} %`;
            document.getElementById('wake-drag-reduction').textContent = 
                `${wake.drag_reduction.toFixed(1)} %`;
            document.getElementById('wake-lateral').textContent = 
                `${wake.lateral_force.toFixed(1)} N`;
            document.getElementById('wake-advantage').textContent = 
                `${wake.overtaking_advantage.toFixed(1)} %`;
            document.getElementById('wake-difficulty').textContent = 
                wake.overtaking_difficulty.replace(/_/g, ' ').toUpperCase();
            document.getElementById('wake-drs').textContent = 
                `${wake.drs_effectiveness.toFixed(1)} %`;
            document.getElementById('wake-optimal').textContent = 
                wake.optimal_zone ? 'YES' : 'NO';
            document.getElementById('wake-safety').textContent = 
                wake.safety_rating.replace(/_/g, ' ').toUpperCase();
            document.getElementById('wake-recommendation').textContent = 
                wake.recommendation;
        }
    }
    
    // Thermodynamics Section
    if (data.thermodynamics) {
        document.getElementById('adv-entropy').textContent = `${data.thermodynamics.entropy_generation.toFixed(6)} W/K`;
        document.getElementById('adv-exergy').textContent = `${data.thermodynamics.exergy_efficiency.toFixed(1)}%`;
        document.getElementById('adv-carnot').textContent = `${data.thermodynamics.carnot_efficiency.toFixed(1)}%`;
        document.getElementById('adv-2nd-law').textContent = `${data.thermodynamics.second_law_efficiency.toFixed(1)}%`;
        document.getElementById('adv-reversibility').textContent = `${data.thermodynamics.reversibility_factor.toFixed(1)}%`;
        document.getElementById('adv-lost-work').textContent = `${data.thermodynamics.lost_work.toFixed(1)} W`;
        document.getElementById('adv-process-type').textContent = data.thermodynamics.classification.replace(/_/g, ' ').toUpperCase();
        
        if (data.thermodynamics.exergy_distribution) {
            const exDist = data.thermodynamics.exergy_distribution;
            document.getElementById('exergy-system-eff').textContent = `${exDist.system_efficiency.toFixed(1)}%`;
            document.getElementById('exergy-total-destroyed').textContent = `${exDist.total_destroyed.toFixed(1)} W`;
            document.getElementById('exergy-hotspot').textContent = exDist.hotspot_component.replace(/_/g, ' ').toUpperCase();
            document.getElementById('exergy-optimization').textContent = `${exDist.optimization_potential.toFixed(1)}%`;
        }
        
        if (data.thermodynamics.cycle_optimization) {
            const cycleOpt = data.thermodynamics.cycle_optimization;
            document.getElementById('cycle-opt-temp').textContent = `${cycleOpt.optimal_temperature.toFixed(1)} °C`;
            document.getElementById('cycle-opt-cop').textContent = cycleOpt.optimal_cop.toFixed(2);
            document.getElementById('cycle-perf-ratio').textContent = `${cycleOpt.performance_ratio.toFixed(1)}%`;
            document.getElementById('cycle-work-required').textContent = `${cycleOpt.work_required.toFixed(1)} W`;
            document.getElementById('cycle-energy-savings').textContent = `${cycleOpt.energy_savings.toFixed(1)}%`;
            document.getElementById('cycle-recommendation').textContent = cycleOpt.recommendation.replace(/_/g, ' ').toUpperCase();
        }
        
        if (data.thermodynamics.entropy_minimization) {
            const entropyMin = data.thermodynamics.entropy_minimization;
            document.getElementById('entropy-min-total').textContent = `${entropyMin.total_entropy_gen.toFixed(3)} kJ/K`;
            document.getElementById('entropy-min-hotspot').textContent = entropyMin.entropy_hotspot.replace(/_/g, ' ').toUpperCase();
            document.getElementById('entropy-min-bejan').textContent = entropyMin.avg_bejan_number.toFixed(3);
            document.getElementById('entropy-min-classification').textContent = entropyMin.classification.replace(/_/g, ' ').toUpperCase();
            document.getElementById('entropy-min-reduction').textContent = `${entropyMin.potential_reduction.toFixed(1)}%`;
        }
    }
    
    console.log('All results updated!');
}

function calculateDownforce(speed) {
    const speedMS = speed / 3.6;
    const Cl = 3.5;
    const S = 0.285;
    const rho = 1.225;
    return 0.5 * rho * (speedMS ** 2) * S * Cl;
}

function getMaterialLimit(material) {
    const limits = {
        'carbon_fiber': 200,
        'carbon_fiber_composite': 250,
        'aluminum': 150,
        'titanium': 400,
        'composite_hybrid': 180
    };
    return limits[material] || 200;
}

function updateCriticalZones(zones) {
    if (!zones || zones.length === 0) {
        DOM.criticalZonesList.innerHTML = '<p class="empty-state">No critical zones detected</p>';
        return;
    }
    DOM.criticalZonesList.innerHTML = zones.map(zone => `<div class="zone-item"><strong>${zone}</strong></div>`).join('');
}

async function runOptimization() {
    showLoading(true);
    const params = {
        track: DOM.trackSelect.value,
        conditions: DOM.conditionsSelect.value,
        ambient_temp: parseFloat(DOM.ambientTemp.value)
    };

    try {
        const response = await fetch(`${CONFIG.API_URL}/optimize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(params)
        });
        const data = await response.json();
        if (data.success) {
            displayRecommendations(data.optimal_config);
            showToast(`AI Optimization complete - ${data.optimal_config.confidence.toFixed(1)}% confidence`, 'success');
        }
    } catch (error) {
        console.error('Optimization error:', error);
        showToast('Optimization failed', 'error');
    } finally {
        showLoading(false);
    }
}

function displayRecommendations(config) {
    const recommendations = [
        `Wing Angle: ${config.wing_angle}°`,
        `Activation Zones: ${config.activation_zones.join(', ')}`,
        `Material: ${config.recommended_material}`,
        `Cooling: ${config.cooling_strategy}`,
        `Confidence: ${config.confidence.toFixed(1)}%`
    ];
    DOM.recommendationsList.innerHTML = recommendations.map(rec => `
        <div class="recommendation-item">
            <i class="fas fa-check-circle" style="color: ${CONFIG.CHART_COLORS.success}"></i>
            ${rec}
        </div>
    `).join('');
}

function initializeCharts() {
    const tempCtx = document.getElementById('temp-chart');
    if (tempCtx) {
        AppState.charts.temperature = new Chart(tempCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: CONFIG.CHART_COLORS.danger,
                    backgroundColor: 'rgba(255, 68, 68, 0.1)',
                    borderWidth: 2,
                    tension: 0.4
                }]
            },
            options: getChartOptions('Temperature (°C)')
        });
    }

    const drsCtx = document.getElementById('drs-effect-chart');
    if (drsCtx) {
        AppState.charts.drsEffect = new Chart(drsCtx, {
            type: 'bar',
            data: {
                labels: ['Downforce', 'Drag', 'Top Speed'],
                datasets: [{
                    label: 'DRS Closed',
                    data: [100, 100, 100],
                    backgroundColor: CONFIG.CHART_COLORS.primary
                }, {
                    label: 'DRS Open',
                    data: [23, 29, 115],
                    backgroundColor: CONFIG.CHART_COLORS.success
                }]
            },
            options: getChartOptions('Percentage (%)', 'bar')
        });
    }

    const aeroCtx = document.getElementById('aero-chart');
    if (aeroCtx) {
        AppState.charts.aero = new Chart(aeroCtx, {
            type: 'radar',
            data: {
                labels: ['Downforce', 'Drag', 'Efficiency', 'Stability', 'Speed'],
                datasets: [{
                    label: 'Performance',
                    data: [85, 70, 90, 88, 92],
                    borderColor: CONFIG.CHART_COLORS.primary,
                    backgroundColor: 'rgba(0, 217, 255, 0.2)'
                }]
            },
            options: {
                ...getChartOptions(),
                scales: {
                    r: {
                        min: 0,
                        max: 100,
                        ticks: { color: '#b0b0b0' },
                        grid: { color: '#333' }
                    }
                }
            }
        });
    }

    const stressCtx = document.getElementById('stress-chart');
    if (stressCtx) {
        AppState.charts.stress = new Chart(stressCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Thermal Stress (MPa)',
                    data: [],
                    borderColor: CONFIG.CHART_COLORS.warning,
                    backgroundColor: 'rgba(255, 170, 0, 0.1)',
                    borderWidth: 2,
                    fill: true
                }]
            },
            options: getChartOptions('Stress (MPa)')
        });
    }
}

function getChartOptions(yLabel = '', type = 'line') {
    return {
        responsive: true,
        maintainAspectRatio: true,
        plugins: { legend: { labels: { color: '#b0b0b0' } } },
        scales: type !== 'radar' ? {
            x: { ticks: { color: '#b0b0b0' }, grid: { color: '#333' } },
            y: {
                ticks: { color: '#b0b0b0' },
                grid: { color: '#333' },
                title: { display: !!yLabel, text: yLabel, color: '#b0b0b0' }
            }
        } : undefined
    };
}

function updateCharts(data) {
    if (AppState.charts.temperature && data.temperature_profile) {
        const labels = data.temperature_profile.map((_, i) => i);
        AppState.charts.temperature.data.labels = labels;
        AppState.charts.temperature.data.datasets[0].data = data.temperature_profile;
        AppState.charts.temperature.update();
    }
    if (AppState.charts.stress && data.lap_data) {
        const labels = data.lap_data.map(lap => `Lap ${lap.lap}`);
        const stressData = data.lap_data.map(lap => lap.peak_temp / 5);
        AppState.charts.stress.data.labels = labels;
        AppState.charts.stress.data.datasets[0].data = stressData;
        AppState.charts.stress.update();
    }
}

function updateHeatmap(data) {
    const canvas = document.getElementById('heatmap-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const width = 800;
    const height = 400;
    canvas.width = width;
    canvas.height = height;
    ctx.fillStyle = '#1a1a1a';
    ctx.fillRect(0, 0, width, height);
    const tempProfile = data.temperature_profile || [];
    const numSegments = 30;
    const segmentWidth = width / numSegments;
    for (let i = 0; i < numSegments; i++) {
        const temp = tempProfile[Math.floor(i * tempProfile.length / numSegments)] || 25;
        const color = getHeatmapColor(temp, 25, data.max_temperature);
        ctx.fillStyle = color;
        ctx.fillRect(i * segmentWidth, height * 0.3, segmentWidth, height * 0.4);
    }
    ctx.fillStyle = '#ffffff';
    ctx.font = '14px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('Leading Edge', width * 0.1, height * 0.2);
    ctx.fillText('DRS Flap', width * 0.9, height * 0.2);
}

function getHeatmapColor(temp, minTemp, maxTemp) {
    const ratio = (temp - minTemp) / (maxTemp - minTemp);
    if (ratio < 0.25) return '#00d9ff';
    if (ratio < 0.5) return '#00ff88';
    if (ratio < 0.75) return '#ffaa00';
    return '#ff4444';
}

function initialize3DView() {
    const container = document.getElementById('threejs-container');
    if (!container) return;
    AppState.threeJS.scene = new THREE.Scene();
    AppState.threeJS.scene.background = new THREE.Color(0x0a0a0a);
    const aspect = container.clientWidth / container.clientHeight;
    AppState.threeJS.camera = new THREE.PerspectiveCamera(45, aspect, 0.1, 1000);
    AppState.threeJS.camera.position.set(2, 1, 3);
    AppState.threeJS.camera.lookAt(0, 0, 0);
    AppState.threeJS.renderer = new THREE.WebGLRenderer({ antialias: true });
    AppState.threeJS.renderer.setSize(container.clientWidth, container.clientHeight);
    container.appendChild(AppState.threeJS.renderer.domElement);
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
    AppState.threeJS.scene.add(ambientLight);
    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(5, 5, 5);
    AppState.threeJS.scene.add(directionalLight);
    createWingGeometry();
    animate3D();
}

function createWingGeometry() {
    const mainPlaneGeometry = new THREE.BoxGeometry(1.5, 0.05, 0.7);
    const mainPlaneMaterial = new THREE.MeshPhongMaterial({ color: 0x00d9ff, shininess: 100 });
    const mainPlane = new THREE.Mesh(mainPlaneGeometry, mainPlaneMaterial);
    mainPlane.position.y = 0.2;
    const flapGeometry = new THREE.BoxGeometry(1.5, 0.03, 0.25);
    const flapMaterial = new THREE.MeshPhongMaterial({ color: 0xff1e00, shininess: 100 });
    const flap = new THREE.Mesh(flapGeometry, flapMaterial);
    flap.position.set(0, 0.4, -0.3);
    const wingGroup = new THREE.Group();
    wingGroup.add(mainPlane);
    wingGroup.add(flap);
    AppState.threeJS.wing = wingGroup;
    AppState.threeJS.scene.add(wingGroup);
}

function animate3D() {
    requestAnimationFrame(animate3D);
    if (AppState.threeJS.wing) AppState.threeJS.wing.rotation.y += 0.005;
    AppState.threeJS.renderer.render(AppState.threeJS.scene, AppState.threeJS.camera);
}

function toggle3DDRS() {
    if (!AppState.threeJS.wing) return;
    AppState.threeJS.drsOpen = !AppState.threeJS.drsOpen;
    const flap = AppState.threeJS.wing.children[1];
    if (AppState.threeJS.drsOpen) {
        flap.rotation.x = -0.3;
        DOM.toggleDRS.innerHTML = '<i class="fas fa-exchange-alt"></i> Close DRS';
    } else {
        flap.rotation.x = 0;
        DOM.toggleDRS.innerHTML = '<i class="fas fa-exchange-alt"></i> Open DRS';
    }
}

function reset3DCamera() {
    if (!AppState.threeJS.camera) return;
    AppState.threeJS.camera.position.set(2, 1, 3);
    AppState.threeJS.camera.lookAt(0, 0, 0);
}

function showLoading(show) {
    if (show) {
        DOM.loadingOverlay.classList.remove('hidden');
    } else {
        DOM.loadingOverlay.classList.add('hidden');
    }
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<strong>${type.toUpperCase()}</strong><p>${message}</p>`;
    DOM.toastContainer.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function animateValue(element, start, end, duration, suffix = '') {
    const range = end - start;
    const increment = range / (duration / 16);
    let current = start;
    const timer = setInterval(() => {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
        }
        element.textContent = current.toFixed(1) + suffix;
    }, 16);
}

async function exportToPDF() {
    if (!AppState.currentSimulation) {
        showToast('No simulation data to export', 'warning');
        return;
    }
    
    showLoading(true);
    
    try {
        const params = {
            track: DOM.trackSelect.value,
            wing_material: DOM.materialSelect.value,
            speed: parseFloat(DOM.speedInput.value),
            laps: parseInt(DOM.lapsInput.value),
            conditions: DOM.conditionsSelect.value,
            ambient_temp: parseFloat(DOM.ambientTemp.value)
        };
        
        const response = await fetch(`${CONFIG.API_URL}/export/pdf`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                simulation_data: AppState.currentSimulation,
                input_params: params
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `DRS_Report_${new Date().toISOString().slice(0,10)}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            showToast('PDF exported successfully!', 'success');
        } else {
            showToast('PDF export failed', 'error');
        }
    } catch (error) {
        console.error('PDF export error:', error);
        showToast('PDF export failed - Check API connection', 'error');
    } finally {
        showLoading(false);
    }
}

function exportToCSV() {
    if (!AppState.currentSimulation) {
        showToast('No simulation data to export', 'warning');
        return;
    }
    const data = AppState.currentSimulation;
    let csv = 'Parameter,Value\n';
    csv += `Max Temperature,${data.max_temperature}\n`;
    csv += `Avg Temperature,${data.avg_temperature}\n`;
    csv += `Thermal Stress,${data.thermal_stress}\n`;
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'drs_simulation_results.csv';
    a.click();
    showToast('CSV exported successfully', 'success');
}
function showComparisonResults(config1, config2) {
    const comparison = `
╔═══════════════════════════════════════════════════════════╗
║           CONFIGURATION COMPARISON                          ║
╠═══════════════════════════════════════════════════════════╣
║ Metric              │ Config 1      │ Config 2      │ Δ   ║
╠═══════════════════════════════════════════════════════════╣
║ Max Temp (°C)       │ ${config1.max_temperature.toFixed(1).padEnd(13)} │ ${config2.max_temperature.toFixed(1).padEnd(13)} │ ${((config2.max_temperature - config1.max_temperature) > 0 ? '+' : '') + (config2.max_temperature - config1.max_temperature).toFixed(1)}°C
║ Avg Temp (°C)       │ ${config1.avg_temperature.toFixed(1).padEnd(13)} │ ${config2.avg_temperature.toFixed(1).padEnd(13)} │ ${((config2.avg_temperature - config1.avg_temperature) > 0 ? '+' : '') + (config2.avg_temperature - config1.avg_temperature).toFixed(1)}°C
║ Thermal Stress (MPa)│ ${config1.thermal_stress.toFixed(1).padEnd(13)} │ ${config2.thermal_stress.toFixed(1).padEnd(13)} │ ${((config2.thermal_stress - config1.thermal_stress) > 0 ? '+' : '') + (config2.thermal_stress - config1.thermal_stress).toFixed(1)}
╚═══════════════════════════════════════════════════════════╝
    `;
    
    console.log('%c' + comparison, 'font-family: monospace; color: #00d9ff');
    
    // Update current results with config2
    updateResults(config2);
    updateCharts(config2);
    updateHeatmap(config2);
}

console.log('%c🏎️ F1 DRS Aero-Thermal Analysis Platform', 'font-size: 20px; font-weight: bold; color: #00d9ff');
console.log('%cPhysics-based simulation for F1 rear wing thermal management', 'color: #00ff88');
console.log('%cAPI URL:', 'font-weight: bold', CONFIG.API_URL);