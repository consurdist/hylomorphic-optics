#!/usr/bin/env python3
"""
Fixed LCARS Optical Integration using calculate_cognitive_path method.

Simple version that works with the actual DigitalOpticsSimulator API.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os

# Import our LCARS patterns
try:
    from lcars_patterns import (
        LCARSElement, Department, AlertLevel, LCARSQuadrant,
        PrimordialAttentionCalculator, AppearanceIntensityCalculator,
        LCARSStateManager, create_example_layout
    )
    from digital_optics_simulator import DigitalOpticsSimulator
    print("✅ All imports successful")
except ImportError as e:
    print(f"❌ Import error: {e}")
    # Create minimal versions for testing
    from enum import Enum
    
    class Department(Enum):
        COMMAND = "command"
        SCIENCE = "science"
    
    class AlertLevel(Enum):
        NORMAL = "normal"
        EMERGENCY = "emergency"
    
    class LCARSQuadrant:
        class Quadrant(Enum):
            TOP_LEFT = "top_left"
            TOP_RIGHT = "top_right"
    
    @dataclass
    class LCARSElement:
        element_id: str
        department: Department
        importance: str
        position: tuple


class SimpleLCARSOpticalSimulator:
    """
    Simple simulator that creates optical maps from LCARS layouts
    and calculates paths through them.
    """
    
    def __init__(self, size=(200, 200)):
        self.size = size
        self.elements = []
        self.base_simulator = DigitalOpticsSimulator()
    
    def add_element(self, element):
        self.elements.append(element)
    
    def create_optical_map(self, alert_level=0):
        """Create a simple optical map from LCARS elements"""
        height, width = self.size
        optical_map = np.ones((height, width))
        
        # Add Gaussian blobs for each element
        for element in self.elements:
            # Map importance to refractive index
            n_value = {
                'critical': 2.5,
                'high': 2.0,
                'medium': 1.7,
                'low': 1.4,
                'minimal': 1.2,
            }.get(element.importance, 1.5)
            
            # Position in pixels
            x = int(element.position[0] * width)
            y = int(element.position[1] * height)
            
            # Create Gaussian influence
            y_grid, x_grid = np.ogrid[:height, :width]
            distance = np.sqrt((x_grid - x)**2 + (y_grid - y)**2)
            
            # Gaussian with radius based on importance
            radius = {
                'critical': 40,
                'high': 30,
                'medium': 20,
                'low': 15,
                'minimal': 10,
            }.get(element.importance, 20)
            
            influence = np.exp(-distance**2 / (2 * radius**2))
            optical_map += influence * (n_value - 1.0)
        
        return optical_map
    
    def simulate_path(self, start_pos, end_pos, optical_map):
        """Calculate path through optical map"""
        # Use the simulator's path calculation
        path = self.base_simulator.calculate_cognitive_path(
            start=start_pos,  # Already normalized
            end=end_pos,      # Already normalized
            media_map=optical_map
        )
        return path
    
    def visualize(self, optical_map, path=None, save_path=None):
        """Visualize optical map and path"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Plot optical map
        im = ax1.imshow(optical_map, cmap='viridis', origin='lower')
        ax1.set_title("LCARS Optical Map")
        plt.colorbar(im, ax=ax1, label='Refractive Index')
        
        # Mark element positions
        height, width = optical_map.shape
        for element in self.elements:
            x = int(element.position[0] * width)
            y = int(element.position[1] * height)
            ax1.plot(x, y, 'ro', markersize=8, alpha=0.7)
            ax1.text(x, y, element.element_id[:10], fontsize=8, color='white',
                    ha='center', va='bottom')
        
        # Plot path if provided
        if path and len(path) > 0:
            ax2.set_title("Information Path")
            path_array = np.array(path)
            
            # Scale from normalized to pixels for display
            path_array[:, 0] *= width
            path_array[:, 1] *= height
            
            ax2.plot(path_array[:, 0], path_array[:, 1], 'r-', linewidth=2, alpha=0.7)
            ax2.plot(path_array[0, 0], path_array[0, 1], 'go', markersize=10, label='Start')
            ax2.plot(path_array[-1, 0], path_array[-1, 1], 'bs', markersize=10, label='End')
            
            # Add quadrant boundaries
            ax2.axvline(x=width/2, color='gray', linestyle='--', alpha=0.5)
            ax2.axhline(y=height/2, color='gray', linestyle='--', alpha=0.5)
            
            ax2.set_xlim(0, width)
            ax2.set_ylim(0, height)
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        else:
            ax2.text(0.5, 0.5, "No path calculated", 
                    ha='center', va='center', transform=ax2.transAxes)
            ax2.set_title("Path Visualization")
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Saved to: {save_path}")
        
        plt.show()


def main():
    """Main test function"""
    print("LCARS Optical Integration Test (Fixed)")
    print("=" * 60)
    
    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent.parent.parent / "output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Create simulator
    simulator = SimpleLCARSOpticalSimulator(size=(200, 200))
    
    # Create example layout
    example_elements = [
        LCARSElement(
            element_id="helm_control",
            department=Department.COMMAND,
            importance="critical",
            frequency="constant",
            position=(0.2, 0.3),
            size=(0.15, 0.1),
            content="Helm",
        ),
        LCARSElement(
            element_id="tactical",
            department=Department.SECURITY, 
            importance="high",
            frequency="constant",
            position=(0.7, 0.3),
            size=(0.15, 0.1),
            content="Tactical",
        ),
        LCARSElement(
            element_id="science",
            department=Department.SCIENCE,
            importance="medium",
            frequency="frequent",
            position=(0.3, 0.7),
            size=(0.12, 0.08),
            content="Science",
        ),
        LCARSElement(
            element_id="engineering",
            department=Department.ENGINEERING,
            importance="medium",
            frequency="regular",
            position=(0.7, 0.7),
            size=(0.12, 0.08),
            content="Engineering",
        ),
    ]
    
    for element in example_elements:
        simulator.add_element(element)
    
    print(f"Created layout with {len(simulator.elements)} elements")
    
    # Create optical map
    optical_map = simulator.create_optical_map()
    print(f"Optical map shape: {optical_map.shape}")
    print(f"Refractive index range: {optical_map.min():.3f} - {optical_map.max():.3f}")
    
    # Calculate path
    print("\nCalculating information path...")
    start_pos = (0.1, 0.1)  # Top-left
    end_pos = (0.9, 0.9)    # Bottom-right
    
    path = simulator.simulate_path(start_pos, end_pos, optical_map)
    
    if path:
        print(f"Path calculated with {len(path)} points")
        
        # Calculate some simple metrics
        if len(path) > 1:
            path_array = np.array(path)
            straight_dist = np.linalg.norm(path_array[-1] - path_array[0])
            path_dist = sum(np.linalg.norm(path_array[i+1] - path_array[i]) 
                          for i in range(len(path_array)-1))
            
            if path_dist > 0:
                efficiency = straight_dist / path_dist
                print(f"Path efficiency: {efficiency:.3f} (1.0 = perfectly straight)")
                
                # Check which quadrants the path goes through
                quadrant_counts = {'TL': 0, 'TR': 0, 'BL': 0, 'BR': 0}
                for point in path:
                    x, y = point[0], point[1]
                    if x < 0.5 and y < 0.5:
                        quadrant_counts['TL'] += 1
                    elif x >= 0.5 and y < 0.5:
                        quadrant_counts['TR'] += 1
                    elif x < 0.5 and y >= 0.5:
                        quadrant_counts['BL'] += 1
                    else:
                        quadrant_counts['BR'] += 1
                
                print("Path distribution by quadrant:")
                for quad, count in quadrant_counts.items():
                    percentage = count / len(path) * 100
                    print(f"  {quad}: {count} points ({percentage:.1f}%)")
    else:
        print("No path returned")
    
    # Visualize
    print("\nGenerating visualization...")
    simulator.visualize(
        optical_map, 
        path, 
        save_path=str(output_dir / "lcars_optical_test.png")
    )
    
    print("\n" + "=" * 60)
    print("✅ LCARS Optical Integration Test Complete")


if __name__ == "__main__":
    main()