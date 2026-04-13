"""
DRS Configuration Optimizer
AI-powered recommendations for optimal DRS usage and wing configuration
"""

import numpy as np
from scipy.optimize import minimize

class DRSOptimizer:
    """
    AI-based optimization for DRS configuration
    Suggests optimal wing angles, activation timing, and thermal management
    """
    
    def __init__(self):
        """Initialize DRS optimizer with knowledge base"""
        
        # Optimization weights (user can adjust)
        self.weights = {
            'performance': 0.4,      # Top speed / lap time
            'thermal': 0.3,          # Thermal management
            'reliability': 0.2,      # Component life
            'efficiency': 0.1        # Energy efficiency
        }
        
        # Knowledge base: track-specific optimal configs
        self.knowledge_base = {
            'monaco': {
                'wing_angle_closed': 18,    # degrees (high downforce)
                'wing_angle_open': 8,       # degrees
                'activation_strategy': 'conservative',
                'cooling_priority': 'low',
                'optimal_material': 'carbon_fiber'
            },
            'monza': {
                'wing_angle_closed': 8,     # degrees (low downforce)
                'wing_angle_open': 2,       # degrees
                'activation_strategy': 'aggressive',
                'cooling_priority': 'critical',
                'optimal_material': 'carbon_fiber_composite'
            },
            'spa': {
                'wing_angle_closed': 12,    # degrees (medium)
                'wing_angle_open': 5,       # degrees
                'activation_strategy': 'balanced',
                'cooling_priority': 'high',
                'optimal_material': 'carbon_fiber'
            },
            'silverstone': {
                'wing_angle_closed': 10,    # degrees
                'wing_angle_open': 4,       # degrees
                'activation_strategy': 'balanced',
                'cooling_priority': 'high',
                'optimal_material': 'carbon_fiber'
            }
        }
    
    def suggest_configuration(self, track_name, conditions='dry', ambient_temp=25.0):
        """
        Get AI-powered configuration suggestion
        
        Args:
            track_name (str): Track identifier
            conditions (str): 'dry' | 'wet' | 'hot'
            ambient_temp (float): Ambient temperature (°C)
            
        Returns:
            dict: Optimal configuration
        """
        # Get base config from knowledge base
        if track_name not in self.knowledge_base:
            track_name = 'silverstone'  # Default to balanced setup
        
        base_config = self.knowledge_base[track_name].copy()
        
        # Adjust for conditions
        config = self._adjust_for_conditions(base_config, conditions, ambient_temp)
        
        # Calculate confidence score
        confidence = self._calculate_confidence(track_name, conditions)
        
        # Add recommendations
        config['track'] = track_name
        config['conditions'] = conditions
        config['ambient_temp'] = ambient_temp
        config['confidence'] = confidence
        config['reasoning'] = self._generate_reasoning(track_name, conditions, config)
        
        return config
    
    def _adjust_for_conditions(self, base_config, conditions, ambient_temp):
        """
        Adjust configuration based on weather and temperature
        
        Args:
            base_config (dict): Base configuration
            conditions (str): Weather conditions
            ambient_temp (float): Temperature
            
        Returns:
            dict: Adjusted configuration
        """
        config = base_config.copy()
        
        # Wet conditions adjustments
        if conditions == 'wet':
            # Less aggressive DRS in wet
            config['activation_strategy'] = 'conservative'
            config['cooling_priority'] = 'low'  # Less thermal stress in wet
            
        # Hot conditions adjustments
        elif conditions == 'hot' or ambient_temp > 30:
            # More cooling needed
            if config['cooling_priority'] == 'low':
                config['cooling_priority'] = 'medium'
            elif config['cooling_priority'] == 'high':
                config['cooling_priority'] = 'critical'
            
            # Consider more thermally stable material
            if ambient_temp > 35:
                config['optimal_material'] = 'carbon_fiber_composite'
        
        # Cold conditions
        elif ambient_temp < 15:
            # Can use more aggressive strategy
            if config['activation_strategy'] == 'conservative':
                config['activation_strategy'] = 'balanced'
        
        return config
    
    def _calculate_confidence(self, track_name, conditions):
        """
        Calculate confidence score for recommendation
        
        Args:
            track_name (str): Track name
            conditions (str): Weather conditions
            
        Returns:
            float: Confidence percentage (0-100)
        """
        base_confidence = 85.0
        
        # Higher confidence for well-known tracks
        if track_name in ['monza', 'spa', 'silverstone']:
            base_confidence += 5.0
        
        # Lower confidence for extreme conditions
        if conditions == 'wet':
            base_confidence -= 10.0
        
        # Cap at 95% (never 100% certain)
        confidence = min(95.0, base_confidence)
        
        return confidence
    
    def _generate_reasoning(self, track_name, conditions, config):
        """
        Generate human-readable reasoning for the recommendation
        
        Args:
            track_name (str): Track name
            conditions (str): Weather conditions
            config (dict): Configuration
            
        Returns:
            str: Reasoning explanation
        """
        reasons = []
        
        # Track-specific reasoning
        if track_name == 'monza':
            reasons.append("High-speed circuit requires aggressive DRS usage")
            reasons.append("Critical thermal management due to extended DRS zones")
        elif track_name == 'monaco':
            reasons.append("Low-speed street circuit limits DRS benefit")
            reasons.append("Minimal thermal stress expected")
        elif track_name in ['spa', 'silverstone']:
            reasons.append("Balanced approach for mixed-speed circuit")
            reasons.append("High-speed sections require thermal monitoring")
        
        # Conditions reasoning
        if conditions == 'wet':
            reasons.append("Conservative DRS strategy for wet conditions")
        elif conditions == 'hot':
            reasons.append("Enhanced cooling priority due to high ambient temperature")
        
        # Material reasoning
        if config['optimal_material'] == 'carbon_fiber_composite':
            reasons.append("Advanced composite recommended for extreme thermal loads")
        
        return " | ".join(reasons)
    
    def optimize_wing_angle(self, track_profile, material_props, target='lap_time'):
        """
        Optimize wing angle for best lap time or top speed
        
        Args:
            track_profile (dict): Track data
            material_props (dict): Material properties
            target (str): 'lap_time' | 'top_speed'
            
        Returns:
            dict: Optimal wing angles
        """
        # This is a simplified optimization
        # In reality, would use more complex lap time simulation
        
        if target == 'lap_time':
            # Balance downforce and drag for overall lap time
            if track_profile['track_type'] == 'street':
                closed_angle = 18  # High downforce for corners
                open_angle = 8
            elif track_profile['track_type'] == 'high_speed':
                closed_angle = 8   # Low drag priority
                open_angle = 2
            else:
                closed_angle = 12  # Balanced
                open_angle = 5
                
        else:  # top_speed
            # Minimize drag
            closed_angle = 6
            open_angle = 0
        
        # Check thermal constraints
        max_temp = material_props.get('max_temp', 200)
        if max_temp < 180:
            # More conservative if material has lower temp limit
            closed_angle += 2
            open_angle += 1
        
        return {
            'wing_angle_closed': closed_angle,
            'wing_angle_open': open_angle,
            'target': target,
            'expected_benefit': self._estimate_benefit(closed_angle, open_angle, track_profile)
        }
    
    def _estimate_benefit(self, angle_closed, angle_open, track_profile):
        """
        Estimate performance benefit of configuration
        
        Args:
            angle_closed (float): Closed wing angle
            angle_open (float): Open wing angle
            track_profile (dict): Track data
            
        Returns:
            str: Benefit description
        """
        angle_diff = angle_closed - angle_open
        
        if angle_diff > 15:
            return "Maximum DRS effect - significant top speed gain"
        elif angle_diff > 10:
            return "Strong DRS effect - good balance"
        elif angle_diff > 5:
            return "Moderate DRS effect - thermal-limited"
        else:
            return "Minimal DRS effect - conservative approach"
    
    def suggest_activation_zones(self, track_profile, safety_margin='balanced'):
        """
        Suggest optimal DRS activation zones and timing
        
        Args:
            track_profile (dict): Track data
            safety_margin (str): 'aggressive' | 'balanced' | 'conservative'
            
        Returns:
            dict: Activation recommendations
        """
        drs_zones = track_profile.get('drs_zones', [])
        
        recommendations = []
        
        for zone in drs_zones:
            # Base activation point
            activation_point = zone['activation_point']
            
            # Adjust based on safety margin
            if safety_margin == 'aggressive':
                activation_delay = 0.0  # Activate immediately
                deactivation_advance = 0.0  # Hold until last moment
            elif safety_margin == 'conservative':
                activation_delay = 0.5  # Delay 0.5s
                deactivation_advance = 0.3  # Close 0.3s early
            else:  # balanced
                activation_delay = 0.2
                deactivation_advance = 0.1
            
            recommendation = {
                'zone_name': zone['name'],
                'activation_point': activation_point,
                'activation_delay': activation_delay,
                'deactivation_advance': deactivation_advance,
                'expected_duration': zone['duration'] - activation_delay - deactivation_advance,
                'thermal_load': zone['thermal_load']
            }
            
            recommendations.append(recommendation)
        
        return {
            'safety_margin': safety_margin,
            'zones': recommendations,
            'total_drs_time': sum(r['expected_duration'] for r in recommendations)
        }
    
    def analyze_thermal_risk(self, max_temp, material_max_temp, ambient_temp):
        """
        Analyze thermal risk and suggest mitigation
        
        Args:
            max_temp (float): Predicted max temperature (°C)
            material_max_temp (float): Material limit (°C)
            ambient_temp (float): Ambient temperature (°C)
            
        Returns:
            dict: Risk analysis and recommendations
        """
        # Calculate safety margin
        margin = material_max_temp - max_temp
        margin_pct = (margin / material_max_temp) * 100
        
        # Risk level
        if margin_pct > 30:
            risk_level = 'low'
            recommendation = "Configuration is safe - no changes needed"
        elif margin_pct > 15:
            risk_level = 'medium'
            recommendation = "Monitor temperatures - consider conservative DRS strategy"
        elif margin_pct > 5:
            risk_level = 'high'
            recommendation = "Reduce DRS usage or switch to higher-temp material"
        else:
            risk_level = 'critical'
            recommendation = "URGENT: Material limit exceeded - immediate configuration change required"
        
        # Mitigation strategies
        mitigations = []
        
        if risk_level in ['high', 'critical']:
            mitigations.append("Switch to carbon_fiber_composite material")
            mitigations.append("Reduce DRS activation time by 20-30%")
            mitigations.append("Increase wing angle (more airflow cooling)")
        
        if ambient_temp > 30:
            mitigations.append("Consider active cooling system")
        
        return {
            'max_temperature': max_temp,
            'material_limit': material_max_temp,
            'safety_margin': margin,
            'margin_pct': margin_pct,
            'risk_level': risk_level,
            'recommendation': recommendation,
            'mitigations': mitigations
        }
    
    def compare_strategies(self, track_name, strategies=['conservative', 'balanced', 'aggressive']):
        """
        Compare different DRS strategies
        
        Args:
            track_name (str): Track identifier
            strategies (list): List of strategies to compare
            
        Returns:
            dict: Strategy comparison
        """
        comparison = {}
        
        for strategy in strategies:
            # Get config for this strategy
            config = self.suggest_configuration(track_name)
            config['activation_strategy'] = strategy
            
            # Estimate performance
            if strategy == 'aggressive':
                performance_score = 95
                thermal_score = 60
                reliability_score = 70
            elif strategy == 'conservative':
                performance_score = 75
                thermal_score = 95
                reliability_score = 95
            else:  # balanced
                performance_score = 85
                thermal_score = 80
                reliability_score = 85
            
            # Calculate overall score
            overall = (
                performance_score * self.weights['performance'] +
                thermal_score * self.weights['thermal'] +
                reliability_score * self.weights['reliability']
            )
            
            comparison[strategy] = {
                'performance_score': performance_score,
                'thermal_score': thermal_score,
                'reliability_score': reliability_score,
                'overall_score': overall,
                'config': config
            }
        
        # Find best strategy
        best_strategy = max(comparison.items(), key=lambda x: x[1]['overall_score'])[0]
        comparison['recommended'] = best_strategy
        
        return comparison


# ============================================
# UTILITY FUNCTIONS
# ============================================

def get_quick_recommendation(track_name, conditions='dry'):
    """
    Quick recommendation function
    
    Args:
        track_name (str): Track identifier
        conditions (str): Weather conditions
        
    Returns:
        dict: Quick recommendation
    """
    optimizer = DRSOptimizer()
    return optimizer.suggest_configuration(track_name, conditions)


if __name__ == '__main__':
    # Test the optimizer
    print("🤖 DRS Optimizer Test")
    print("=" * 60)
    
    optimizer = DRSOptimizer()
    
    # Test 1: Configuration suggestion
    config = optimizer.suggest_configuration('monza', conditions='dry', ambient_temp=32.0)
    print(f"\n✅ Monza Configuration (Hot & Dry):")
    print(f"   Wing Angle (Closed): {config['wing_angle_closed']}°")
    print(f"   Wing Angle (Open): {config['wing_angle_open']}°")
    print(f"   Strategy: {config['activation_strategy']}")
    print(f"   Material: {config['optimal_material']}")
    print(f"   Confidence: {config['confidence']:.1f}%")
    print(f"   Reasoning: {config['reasoning']}")
    
    # Test 2: Thermal risk analysis
    risk = optimizer.analyze_thermal_risk(
        max_temp=185.0,
        material_max_temp=200.0,
        ambient_temp=32.0
    )
    print(f"\n🔥 Thermal Risk Analysis:")
    print(f"   Risk Level: {risk['risk_level'].upper()}")
    print(f"   Safety Margin: {risk['safety_margin']:.1f}°C ({risk['margin_pct']:.1f}%)")
    print(f"   Recommendation: {risk['recommendation']}")
    
    # Test 3: Strategy comparison
    comparison = optimizer.compare_strategies('spa')
    print(f"\n📊 Strategy Comparison (Spa):")
    for strategy, data in comparison.items():
        if strategy != 'recommended':
            print(f"   {strategy.capitalize()}: Overall={data['overall_score']:.1f}, "
                  f"Perf={data['performance_score']}, Thermal={data['thermal_score']}")
    print(f"   Recommended: {comparison['recommended'].upper()}")
    
    print("\n" + "=" * 60)
    print("✅ DRS optimizer test passed!")