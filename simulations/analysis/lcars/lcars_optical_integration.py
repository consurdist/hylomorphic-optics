#!/usr/bin/env python3
"""
Integration of LCARS patterns with Digital Optics Simulator.

Extends optical equations with:
1. Primordial attention factors
2. Appearance intensity (Badiouian degree of existence)
3. LCARS quadrant organization algorithms
"""
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import matplotlib.pyplot as plt
from dataclasses import dataclass

# Import our LCARS patterns and digital optics simulator
try:
    from lcars_patterns import (
        LCARSElement, Department, AlertLevel, LCARSQuadrant,
        PrimordialAttentionCalculator, AppearanceIntensityCalculator,
        LCARSStateManager, create_example_layout
    )
    from digital_optics_simulator import DigitalOpticsSimulator
except ImportError:
    print("Warning: Could not import modules. Running in standalone mode.")
    # Define minimal versions for testing
    from enum import Enum
    
    class Department(Enum):
        COMMAND = "command"
        SCIENCE = "science"
    
    class AlertLevel(Enum):
        NORMAL = "normal"
        EMERGENCY = "emergency"
    
    @dataclass
    class LCARSElement:
        element_id: str
        department: Department
        importance: str
        frequency: str
        position: Tuple[float, float]
        size: Tuple[float, float]
        content: Any = None


@dataclass
class ExtendedOpticalProperties:
    """Extended optical properties with LCARS factors"""
    # Standard optical properties
    refractive_index: float  # n (information density)
    absorption: float        # α (information loss)
    scattering: float        # σ (information diffusion)
    
    # LCARS extensions
    primordial_factor: float     # P (0-1, primordial attention)
    appearance_intensity: float  # Id (0-1, Badiouian degree of existence)
    quadrant_priority: int       # Q (1-4, quadrant importance)
    alert_level: int            # A (0-10, emergency level)
    
    # Computed effective properties
    @property
    def effective_refractive_index(self) -> float:
        """Refractive index extended with LCARS factors"""
        # n_effective = n × (1 + α_p × P) × (1 + α_id × Id)
        alpha_p = 0.3   # Primordial weighting
        alpha_id = 0.4  # Appearance intensity weighting
        
        return (self.refractive_index * 
                (1 + alpha_p * self.primordial_factor) *
                (1 + alpha_id * self.appearance_intensity))
    
    @property  
    def attention_attraction(self) -> float:
        """How much this region attracts attention"""
        # Combination of all factors
        return (0.4 * self.primordial_factor + 
                0.3 * self.appearance_intensity +
                0.2 * (1.0 / self.quadrant_priority) +  # Higher priority = more attraction
                0.1 * (self.alert_level / 10.0))


class LCARSOpticalSimulator:
    """
    Simulator combining LCARS patterns with digital optics.
    
    Extends the standard optical simulator with:
    1. LCARS quadrant organization
    2. Primordial attention factors
    3. Appearance intensity calculations
    4. Emergency mode transitions
    """
    
    def __init__(self, size: Tuple[int, int] = (100, 100)):
        self.size = size
        self.elements: List[LCARSElement] = []
        self.optical_map: Optional[np.ndarray] = None
        self.state_manager = LCARSStateManager()
        
        # Initialize calculators
        self.primordial_calc = PrimordialAttentionCalculator()
        self.intensity_calc = AppearanceIntensityCalculator()
        
        # Create base optical simulator
        self.base_simulator = DigitalOpticsSimulator()
    
    def add_element(self, element: LCARSElement):
        """Add an LCARS element to the simulation"""
        self.elements.append(element)
    
    def create_optical_map(self, alert_level: int = 0) -> np.ndarray:
        """
        Create optical property map from LCARS elements.
        
        Converts LCARS layout into optical properties for simulation.
        """
        # Get state parameters based on alert level
        state_params = self.state_manager.set_alert_level(alert_level)
        
        # Initialize optical map
        height, width = self.size
        optical_map = np.ones((height, width))
        
        # Process each element
        for element in self.elements:
            # Apply state transformations
            transformed = self.state_manager.apply_mode_to_element(element, state_params)
            
            # Calculate extended properties
            primordial = self.primordial_calc.calculate_primordial_factor(transformed)
            intensity = self.intensity_calc.calculate_intensity(
                transformed,
                context_relevance='active_task',
                user_attention='normal'
            )
            
            # Get quadrant
            quadrant = LCARSQuadrant.allocate_element(transformed)
            quadrant_priority = LCARSQuadrant.QUADRANT_PRIORITY.get(quadrant, 4)
            
            # Calculate base refractive index
            # Higher importance = higher information density
            base_n = {
                'critical': 2.5,
                'high': 2.0,
                'medium': 1.7,
                'low': 1.4,
                'minimal': 1.2,
            }.get(transformed.importance, 1.5)
            
            # Adjust for department
            dept_multiplier = {
                Department.COMMAND: 1.2,
                Department.SECURITY: 1.1,
                Department.OPERATIONS: 1.1,
                Department.ENGINEERING: 1.0,
                Department.SCIENCE: 0.9,
                Department.MEDICAL: 0.9,
                Department.NEUTRAL: 0.8,
            }.get(transformed.department, 1.0)
            
            refractive_index = base_n * dept_multiplier
            
            # Alert level adjustment
            if transformed.alert_level == AlertLevel.EMERGENCY:
                refractive_index *= 1.5
            elif transformed.alert_level == AlertLevel.CRITICAL:
                refractive_index *= 1.3
            elif transformed.alert_level == AlertLevel.WARNING:
                refractive_index *= 1.1
            
            # Convert element position/size to pixel coordinates
            x_center = int(transformed.position[0] * width)
            y_center = int(transformed.position[1] * height)
            elem_width = int(transformed.size[0] * width)
            elem_height = int(transformed.size[1] * height)
            
            # Create element region
            x_start = max(0, x_center - elem_width // 2)
            x_end = min(width, x_center + elem_width // 2)
            y_start = max(0, y_center - elem_height // 2)
            y_end = min(height, y_center + elem_height // 2)
            
            # Apply to optical map
            if x_end > x_start and y_end > y_start:
                # Create gradient within element
                y_indices, x_indices = np.ogrid[y_start:y_end, x_start:x_end]
                
                # Distance from center (normalized)
                x_dist = np.abs(x_indices - x_center) / (elem_width / 2)
                y_dist = np.abs(y_indices - y_center) / (elem_height / 2)
                distance = np.sqrt(x_dist**2 + y_dist**2)
                
                # Apply with Gaussian falloff
                weight = np.exp(-distance**2 / 0.5)
                optical_map[y_start:y_end, x_start:x_end] += weight * (refractive_index - 1.0)
        
        # Apply emergency mode adjustments
        if state_params.get('mode') == 'emergency':
            # Emergency mode creates higher contrast
            optical_map = self._apply_emergency_contrast(optical_map)
        
        self.optical_map = optical_map
        return optical_map
    
    def _apply_emergency_contrast(self, optical_map: np.ndarray) -> np.ndarray:
        """Enhance contrast for emergency mode"""
        # Increase dynamic range
        min_val = optical_map.min()
        max_val = optical_map.max()
        
        if max_val > min_val:
            # Stretch contrast
            stretched = (optical_map - min_val) / (max_val - min_val)
            # Apply sigmoid to enhance extremes
            enhanced = 1 / (1 + np.exp(-10 * (stretched - 0.5)))
            # Rescale to original range
            optical_map = min_val + enhanced * (max_val - min_val)
        
        return optical_map
    
    def simulate_information_flow(self, start_pos: Tuple[float, float],
                                 target_pos: Tuple[float, float],
                                 alert_level: int = 0) -> Dict[str, any]:
        """
        Simulate information flow through LCARS layout.
        
        Extends standard ray tracing with LCARS factors.
        """
        # Create optical map for current state
        optical_map = self.create_optical_map(alert_level)
        
        # Convert positions to pixel coordinates
        height, width = self.size
        start_pixel = (int(start_pos[0] * width), int(start_pos[1] * height))
        target_pixel = (int(target_pos[0] * width), int(target_pos[1] * height))
        
        # Use base simulator for ray tracing
        # Note: simulate_ray_tracing returns a dictionary with 'paths' key
        ray_result = self.base_simulator.simulate_ray_tracing(
            media_map=optical_map,
            ray_start=np.array(start_pixel),
            ray_direction=np.array([1, 0]),  # Initial direction
            steps=100
        )
        
        # Extract path from result
        path = ray_result.get('path', []) if isinstance(ray_result, dict) else []
        
        # Calculate LCARS-specific metrics
        metrics = self._calculate_lcars_metrics(path, optical_map, alert_level)
        
        return {
            'path': path,
            'optical_map': optical_map,
            'alert_level': alert_level,
            'lcars_metrics': metrics,
            'elements': len(self.elements),
        }
    
    def _calculate_lcars_metrics(self, path: List[Tuple[float, float]],
                                optical_map: np.ndarray,
                                alert_level: int) -> Dict[str, float]:
        """Calculate LCARS-specific optical metrics"""
        if not path or len(path) < 2:
            return {}
        
        metrics = {}
        
        # Convert path to numpy array
        path_array = np.array(path)
        
        # Calculate path through different quadrants
        quadrant_counts = {q: 0 for q in LCARSQuadrant.Quadrant}
        for point in path:
            # Normalize point to 0-1
            x_norm = point[0] / self.size[1]
            y_norm = point[1] / self.size[0]
            
            # Determine quadrant
            if x_norm < 0.5 and y_norm < 0.5:
                quadrant_counts[LCARSQuadrant.Quadrant.TOP_LEFT] += 1
            elif x_norm >= 0.5 and y_norm < 0.5:
                quadrant_counts[LCARSQuadrant.Quadrant.TOP_RIGHT] += 1
            elif x_norm < 0.5 and y_norm >= 0.5:
                quadrant_counts[LCARSQuadrant.Quadrant.BOTTOM_LEFT] += 1
            else:
                quadrant_counts[LCARSQuadrant.Quadrant.BOTTOM_RIGHT] += 1
        
        metrics['quadrant_distribution'] = quadrant_counts
        
        # Calculate path efficiency (straightness)
        if len(path_array) > 1:
            straight_distance = np.linalg.norm(path_array[-1] - path_array[0])
            path_distance = sum(np.linalg.norm(path_array[i+1] - path_array[i]) 
                              for i in range(len(path_array)-1))
            
            if path_distance > 0:
                metrics['path_efficiency'] = straight_distance / path_distance
            else:
                metrics['path_efficiency'] = 1.0
        
        # Calculate attention attraction along path
        if path and optical_map is not None:
            attention_values = []
            for point in path:
                x, y = int(point[0]), int(point[1])
                if 0 <= x < self.size[1] and 0 <= y < self.size[0]:
                    attention_values.append(optical_map[y, x])
            
            if attention_values:
                metrics['avg_attention'] = np.mean(attention_values)
                metrics['max_attention'] = np.max(attention_values)
                metrics['attention_variance'] = np.var(attention_values)
        
        # Emergency mode effectiveness
        if alert_level >= 8:
            # In emergency, path should go through critical elements
            critical_count = sum(1 for elem in self.elements 
                               if elem.importance in ['critical', 'high'])
            metrics['emergency_efficiency'] = critical_count / len(self.elements) if self.elements else 0
        
        return metrics
    
    def visualize_simulation(self, simulation_result: Dict[str, any],
                            save_path: Optional[str] = None):
        """Visualize LCARS optical simulation"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Plot 1: Optical map
        if 'optical_map' in simulation_result:
            ax = axes[0, 0]
            im = ax.imshow(simulation_result['optical_map'], cmap='viridis', origin='lower')
            ax.set_title(f"LCARS Optical Map (Alert: {simulation_result['alert_level']})")
            plt.colorbar(im, ax=ax, label='Effective Refractive Index')
            
            # Overlay element positions
            for element in self.elements:
                x = element.position[0] * self.size[1]
                y = element.position[1] * self.size[0]
                ax.plot(x, y, 'ro', markersize=8, alpha=0.7)
                ax.text(x, y, element.element_id, fontsize=8, color='white',
                       ha='center', va='bottom')
        
        # Plot 2: Information path
        if 'path' in simulation_result and simulation_result['path']:
            ax = axes[0, 1]
            path_array = np.array(simulation_result['path'])
            ax.plot(path_array[:, 0], path_array[:, 1], 'r-', linewidth=2, alpha=0.7)
            ax.plot(path_array[0, 0], path_array[0, 1], 'go', markersize=10, label='Start')
            ax.plot(path_array[-1, 0], path_array[-1, 1], 'bs', markersize=10, label='End')
            
            # Add quadrant boundaries
            ax.axvline(x=self.size[1]/2, color='gray', linestyle='--', alpha=0.5)
            ax.axhline(y=self.size[0]/2, color='gray', linestyle='--', alpha=0.5)
            
            ax.set_xlim(0, self.size[1])
            ax.set_ylim(0, self.size[0])
            ax.set_title('Information Flow Path')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        # Plot 3: Quadrant distribution
        if 'lcars_metrics' in simulation_result:
            metrics = simulation_result['lcars_metrics']
            if 'quadrant_distribution' in metrics:
                ax = axes[1, 0]
                quadrant_data = metrics['quadrant_distribution']
                quadrants = list(quadrant_data.keys())
                counts = list(quadrant_data.values())
                
                bars = ax.bar([q.value for q in quadrants], counts)
                ax.set_xlabel('Quadrant')
                ax.set_ylabel('Path Points')
                ax.set_title('Path Distribution Across Quadrants')
                
                # Color bars by quadrant priority
                for bar, quadrant in zip(bars, quadrants):
                    priority = LCARSQuadrant.QUADRANT_PRIORITY.get(quadrant, 4)
                    bar.set_color(plt.cm.viridis(priority / 4))
        
        # Plot 4: Metrics summary
        ax = axes[1, 1]
        ax.axis('off')
        
        # Display key metrics
        metrics_text = "LCARS Optical Simulation Metrics\n"
        metrics_text += "=" * 40 + "\n\n"
        
        if 'lcars_metrics' in simulation_result:
            metrics = simulation_result['lcars_metrics']
            for key, value in metrics.items():
                if key != 'quadrant_distribution':
                    if isinstance(value, (int, float)):
                        metrics_text += f"{key.replace('_', ' ').title()}: {value:.3f}\n"
        
        metrics_text += f"\nElements: {len(self.elements)}"
        metrics_text += f"\nAlert Level: {simulation_result['alert_level']}/10"
        
        if 'path_efficiency' in metrics:
            efficiency = metrics['path_efficiency']
            if efficiency > 0.8:
                metrics_text += "\n\nPath Efficiency: Excellent ✅"
            elif efficiency > 0.6:
                metrics_text += "\n\nPath Efficiency: Good ✓"
            else:
                metrics_text += "\n\nPath Efficiency: Needs Improvement ⚠️"
        
        ax.text(0.05, 0.95, metrics_text, transform=ax.transAxes,
               fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Saved visualization: {save_path}")
        
        plt.show()
    
    def run_comprehensive_test(self):
        """Run comprehensive test of LCARS optical integration"""
        print("LCARS Optical Integration Test")
        print("=" * 60)
        
        # Create test layout
        self.elements = create_example_layout()
        print(f"Created layout with {len(self.elements)} elements")
        
        # Test different alert levels
        alert_levels = [0, 3, 5, 8]
        
        for alert in alert_levels:
            print(f"\nTesting Alert Level {alert}:")
            print("-" * 40)
            
            # Create optical map
            optical_map = self.create_optical_map(alert)
            print(f"  Optical map created: {optical_map.shape}")
            print(f"  Range: {optical_map.min():.3f} - {optical_map.max():.3f}")
            
            # Simulate information flow
            result = self.simulate_information_flow(
                start_pos=(0.1, 0.1),
                target_pos=(0.9, 0.9),
                alert_level=alert
            )
            
            # Display key metrics
            if 'lcars_metrics' in result:
                metrics = result['lcars_metrics']
                if 'path_efficiency' in metrics:
                    print(f"  Path efficiency: {metrics['path_efficiency']:.3f}")
                if 'avg_attention' in metrics:
                    print(f"  Average attention: {metrics['avg_attention']:.3f}")
            
            print(f"  Path length: {len(result['path']) if result['path'] else 0} points")
        
        print("\n" + "=" * 60)
        print("✅ LCARS Optical Integration Test Complete")
        
        # Generate visualization
        final_result = self.simulate_information_flow(
            start_pos=(0.1, 0.1),
            target_pos=(0.9, 0.9),
            alert_level=5
        )
        
        # Create output directory
        script_dir = Path(__file__).parent
        output_dir = script_dir.parent.parent.parent / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        self.visualize_simulation(final_result, save_path=str(output_dir / "lcars_optical_simulation.png"))


if __name__ == "__main__":
    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent.parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run test
    simulator = LCARSOpticalSimulator(size=(200, 200))
    simulator.run_comprehensive_test()