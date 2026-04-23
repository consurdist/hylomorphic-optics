#!/usr/bin/env python3
"""
Digital Optics Simulator for Urbit UI Research
Phase 0: Foundational Research - Optical Metaphor Formalization

This module implements mathematical mappings between optical principles and UI concepts
based on the definitions in the Digital Optics Dictionary.
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Tuple, List, Dict, Callable
import json
from dataclasses import dataclass
from enum import Enum


class InformationType(Enum):
    """Types of information based on digital optics theory"""
    FUNCTIONAL = "functional"      # Action possibilities, commands
    AESTHETIC = "aesthetic"        # Emotional responses, visual design
    ETHICAL = "ethical"            # Moral implications, consequences
    TEMPORAL = "temporal"          # Urgency, timing considerations


@dataclass
class InterfaceMedium:
    """Represents a medium with specific information density properties"""
    name: str
    base_refractive_index: float  # n value
    anisotropy: Dict[str, float] = None  # Direction-dependent n values
    absorption_coefficient: float = 0.0  # Information loss per unit distance
    
    def __post_init__(self):
        if self.anisotropy is None:
            self.anisotropy = {"horizontal": 1.0, "vertical": 1.0, "depth": 1.0}


@dataclass
class InformationRay:
    """Represents a 'ray' of information propagating through interface space"""
    origin: Tuple[float, float]  # (x, y) in attention space
    direction: float  # Angle in radians relative to attention axis
    intensity: float  # Information strength (0-1)
    information_type: InformationType
    wavelength: float  # "Color" in meaning spectrum
    
    def propagate(self, distance: float) -> Tuple[float, float]:
        """Propagate ray by given distance in current direction"""
        dx = distance * np.cos(self.direction)
        dy = distance * np.sin(self.direction)
        return (self.origin[0] + dx, self.origin[1] + dy)


class DigitalOpticsSimulator:
    """Main simulator for digital optical principles"""
    
    def __init__(self):
        # Define standard interface media based on Digital Optics Dictionary
        self.media = {
            "text": InterfaceMedium("Pure Text", 1.33),
            "text_icons": InterfaceMedium("Text + Icons", 1.5),
            "multimedia": InterfaceMedium("Multimedia", 1.8),
            "ar_vr": InterfaceMedium("AR/VR", 2.2),
            "expert": InterfaceMedium("Expert Mode", 1.2, 
                                     anisotropy={"horizontal": 1.0, "vertical": 0.8, "depth": 0.7}),
            "novice": InterfaceMedium("Novice Mode", 1.6,
                                     anisotropy={"horizontal": 1.0, "vertical": 1.2, "depth": 1.3}),
        }
        
    def snells_law(self, n1: float, n2: float, theta1: float) -> float:
        """
        Calculate refraction angle using Snell's Law of Digital Refraction
        
        Parameters:
        -----------
        n1 : float
            Refractive index of first medium (current interface region)
        n2 : float
            Refractive index of second medium (target function/region)
        theta1 : float
            Angle of incidence (radians)
            
        Returns:
        --------
        theta2 : float
            Angle of refraction (radians)
        """
        if n1 == 0 or n2 == 0:
            raise ValueError("Refractive indices must be non-zero")
        
        # Calculate sin(theta2) = (n1/n2) * sin(theta1)
        sin_theta2 = (n1 / n2) * np.sin(theta1)
        
        # Handle total internal reflection
        if abs(sin_theta2) > 1.0:
            # Total reflection - information cannot pass boundary
            return None
        
        return np.arcsin(sin_theta2)
    
    def calculate_cognitive_path(self, 
                                start: Tuple[float, float],
                                end: Tuple[float, float],
                                media_map: np.ndarray) -> List[Tuple[float, float]]:
        """
        Calculate optimal information path using Fermat's Principle of Least Cognitive Time
        
        Parameters:
        -----------
        start : (x, y)
            Starting point in attention space
        end : (x, y)
            Ending point in attention space
        media_map : np.ndarray
            2D array of refractive indices representing interface
            
        Returns:
        --------
        path : list of (x, y)
            Optimal path minimizing ∫ n·ds
        """
        # Simplified implementation using gradient descent
        # In full implementation, would use proper path optimization
        
        path = [start]
        current = np.array(start, dtype=float)
        target = np.array(end, dtype=float)
        
        step_size = 0.1
        max_steps = 1000
        convergence_threshold = 0.01
        
        for _ in range(max_steps):
            # Calculate direction to target
            direction = target - current
            distance = np.linalg.norm(direction)
            
            if distance < convergence_threshold:
                break
                
            # Normalize direction
            direction = direction / distance
            
            # Adjust direction based on local refractive index gradient
            # Information prefers lower n values (easier paths)
            x_idx = int(current[0] * (media_map.shape[1] - 1))
            y_idx = int(current[1] * (media_map.shape[0] - 1))
            x_idx = max(0, min(media_map.shape[1] - 1, x_idx))
            y_idx = max(0, min(media_map.shape[0] - 1, y_idx))
            
            local_n = media_map[y_idx, x_idx]
            
            # Simple heuristic: move toward lower n if possible
            # This approximates minimizing ∫ n·ds
            if x_idx > 0 and media_map[y_idx, x_idx-1] < local_n:
                direction[0] -= 0.1
            if x_idx < media_map.shape[1] - 1 and media_map[y_idx, x_idx+1] < local_n:
                direction[0] += 0.1
            if y_idx > 0 and media_map[y_idx-1, x_idx] < local_n:
                direction[1] -= 0.1
            if y_idx < media_map.shape[0] - 1 and media_map[y_idx+1, x_idx] < local_n:
                direction[1] += 0.1
                
            # Normalize again after adjustment
            direction_norm = np.linalg.norm(direction)
            if direction_norm > 0:
                direction = direction / direction_norm
            
            # Take step
            current = current + direction * min(step_size, distance)
            path.append(tuple(current))
        
        path.append(tuple(target))
        return path
    
    def lensmakers_equation(self, 
                           n1: float, n2: float, 
                           R1: float, R2: float,
                           d: float) -> float:
        """
        Calculate focal length for interface elements
        
        Parameters:
        -----------
        n1, n2 : float
            Refractive indices of interface layers
        R1, R2 : float
            Curvature radii of conceptual boundaries (positive for convex)
        d : float
            Thickness of mediation layer
            
        Returns:
        --------
        f : float
            Focal length (optimal viewing distance)
        """
        if n1 == 0:
            raise ValueError("n1 cannot be zero")
            
        term1 = (n2/n1 - 1)
        term2 = (1/R1 - 1/R2)
        term3 = (n2/n1 - 1) * d / (n1 * R1 * R2)
        
        optical_power = term1 * (term2 + term3)
        
        if optical_power == 0:
            return float('inf')  # No focusing
        
        return 1.0 / optical_power
    
    def calculate_aberrations(self, 
                             media_map: np.ndarray,
                             information_type: InformationType) -> Dict[str, float]:
        """
        Calculate optical aberrations in interface
        
        Parameters:
        -----------
        media_map : np.ndarray
            2D array of refractive indices
        information_type : InformationType
            Type of information being analyzed
            
        Returns:
        --------
        aberrations : dict
            Dictionary of aberration scores
        """
        # Calculate statistics of refractive index map
        mean_n = np.mean(media_map)
        std_n = np.std(media_map)
        grad_x, grad_y = np.gradient(media_map)
        mean_grad = np.mean(np.sqrt(grad_x**2 + grad_y**2))
        
        # Different information types are sensitive to different aberrations
        aberration_weights = {
            InformationType.FUNCTIONAL: {"chromatic": 0.1, "spherical": 0.3, "coma": 0.4, "distortion": 0.2},
            InformationType.AESTHETIC: {"chromatic": 0.4, "spherical": 0.2, "coma": 0.3, "distortion": 0.1},
            InformationType.ETHICAL: {"chromatic": 0.2, "spherical": 0.1, "coma": 0.2, "distortion": 0.5},
            InformationType.TEMPORAL: {"chromatic": 0.3, "spherical": 0.4, "coma": 0.1, "distortion": 0.2},
        }
        
        weights = aberration_weights[information_type]
        
        # Calculate aberration scores (simplified)
        aberrations = {
            "chromatic": std_n * 2.0,  # Variation in n causes wavelength separation
            "spherical": mean_grad * 1.5,  # Gradients cause edge distortion
            "coma": np.max(np.abs(grad_x - grad_y)) * 3.0,  # Asymmetric gradients
            "distortion": np.std([grad_x.flatten(), grad_y.flatten()]) * 2.5,
            "total": 0.0
        }
        
        # Weighted total
        total = sum(aberrations[k] * weights[k] for k in weights.keys())
        aberrations["total"] = total
        
        return aberrations
    
    def simulate_ray_tracing(self,
                            rays: List[InformationRay],
                            media_boundaries: List[Tuple[float, float, float, str, str]]) -> Dict:
        """
        Simulate ray tracing through interface with multiple media
        
        Parameters:
        -----------
        rays : list of InformationRay
            Initial rays to trace
        media_boundaries : list of (x, y, radius, medium1, medium2)
            Circular boundaries between media
            
        Returns:
        --------
        results : dict
            Ray paths, intersections, and optical calculations
        """
        results = {
            "ray_paths": [],
            "intersections": [],
            "refractions": [],
            "reflections": [],
            "total_internal_reflections": 0
        }
        
        for ray in rays:
            path = [ray.origin]
            current_ray = ray
            current_medium = "text"  # Default starting medium
            
            # Trace for up to 10 boundary interactions
            for _ in range(10):
                # Find closest boundary intersection
                closest_intersection = None
                closest_boundary = None
                closest_distance = float('inf')
                
                for boundary in media_boundaries:
                    bx, by, radius, m1, m2 = boundary
                    
                    # Determine which medium we're coming from
                    if current_medium == m1:
                        next_medium = m2
                        n1 = self.media[m1].base_refractive_index
                        n2 = self.media[m2].base_refractive_index
                    elif current_medium == m2:
                        next_medium = m1
                        n1 = self.media[m2].base_refractive_index
                        n2 = self.media[m1].base_refractive_index
                    else:
                        continue  # Not relevant for current ray
                    
                    # Calculate intersection with circular boundary
                    # (simplified - assumes ray heading toward center)
                    dx = bx - current_ray.origin[0]
                    dy = by - current_ray.origin[1]
                    distance_to_center = np.sqrt(dx**2 + dy**2)
                    
                    if distance_to_center < radius:
                        # Already inside boundary
                        continue
                    
                    # Estimate intersection distance
                    intersection_distance = distance_to_center - radius
                    
                    if 0 < intersection_distance < closest_distance:
                        closest_distance = intersection_distance
                        closest_intersection = (
                            current_ray.origin[0] + np.cos(current_ray.direction) * intersection_distance,
                            current_ray.origin[1] + np.sin(current_ray.direction) * intersection_distance
                        )
                        closest_boundary = (bx, by, radius, current_medium, next_medium, n1, n2)
                
                if closest_intersection is None:
                    # No more boundaries hit, propagate to edge
                    edge_point = current_ray.propagate(2.0)  # Arbitrary large distance
                    path.append(edge_point)
                    break
                
                # Add intersection to path
                path.append(closest_intersection)
                
                # Calculate surface normal at intersection
                nx = closest_intersection[0] - closest_boundary[0]
                ny = closest_intersection[1] - closest_boundary[1]
                normal_angle = np.arctan2(ny, nx)
                
                # Calculate incidence angle relative to normal
                incidence_angle = current_ray.direction - normal_angle
                
                # Apply Snell's Law
                refraction_angle = self.snells_law(
                    closest_boundary[5],  # n1
                    closest_boundary[6],  # n2
                    incidence_angle
                )
                
                if refraction_angle is None:
                    # Total internal reflection
                    results["total_internal_reflections"] += 1
                    # Reflect ray (simplified)
                    current_ray.direction = current_ray.direction + np.pi - 2 * incidence_angle
                    current_ray.origin = closest_intersection
                    results["reflections"].append({
                        "point": closest_intersection,
                        "new_direction": current_ray.direction
                    })
                else:
                    # Refraction occurs
                    new_direction = normal_angle + refraction_angle
                    current_ray.direction = new_direction
                    current_ray.origin = closest_intersection
                    current_medium = closest_boundary[4]  # Switch to new medium
                    
                    results["refractions"].append({
                        "point": closest_intersection,
                        "incidence_angle": incidence_angle,
                        "refraction_angle": refraction_angle,
                        "new_direction": new_direction,
                        "new_medium": current_medium
                    })
                
                results["intersections"].append(closest_intersection)
            
            results["ray_paths"].append(path)
        
        return results

    def trace_ray_through_medium(self,
                                 media_map: np.ndarray,
                                 start_pos: np.ndarray,
                                 direction: np.ndarray,
                                 steps: int = 50) -> np.ndarray:
        """
        Trace a ray through a continuous gradient-index medium.

        Unlike simulate_ray_tracing (which handles discrete circular boundaries),
        this method propagates a ray through a 2D refractive index field where n
        varies continuously. The ray bends toward regions of higher n (greater
        cognitive resistance) following Fermat's principle.

        Parameters:
        -----------
        media_map : np.ndarray
            2D array of refractive indices (float64)
        start_pos : np.ndarray
            [x, y] starting position in map coordinates
        direction : np.ndarray
            [dx, dy] initial direction vector (will be normalized)
        steps : int
            Number of propagation steps

        Returns:
        --------
        path : np.ndarray or None
            Nx2 array of positions, or None if ray exits the map immediately
        """
        # Pre-compute gradient of refractive index field
        grad_y, grad_x = np.gradient(media_map)

        # Normalize initial direction
        dir_norm = np.linalg.norm(direction)
        if dir_norm < 1e-10:
            return None
        d = direction / dir_norm

        # Step size in map units (fraction of map dimensions)
        step_size = max(media_map.shape[0], media_map.shape[1]) / steps / 2.0

        pos = np.array(start_pos, dtype=float)
        path = [pos.copy()]
        height, width = media_map.shape

        for _ in range(steps):
            # Bounds check — stop if ray exits the map
            px, py = pos[0], pos[1]
            if px < 0 or px >= width - 1 or py < 0 or py >= height - 1:
                break

            # Bilinear interpolation indices
            ix = int(px)
            iy = int(py)
            fx = px - ix
            fy = py - iy

            # Clamp to valid range
            ix = min(ix, width - 2)
            iy = min(iy, height - 2)

            # Interpolate gradient at current position
            gx = (1 - fx) * (1 - fy) * grad_x[iy, ix] + \
                 fx * (1 - fy) * grad_x[iy, ix + 1] + \
                 (1 - fx) * fy * grad_x[iy + 1, ix] + \
                 fx * fy * grad_x[iy + 1, ix + 1]

            gy = (1 - fx) * (1 - fy) * grad_y[iy, ix] + \
                 fx * (1 - fy) * grad_y[iy, ix + 1] + \
                 (1 - fx) * fy * grad_y[iy + 1, ix] + \
                 fx * fy * grad_y[iy + 1, ix + 1]

            grad_n = np.array([gx, gy])

            # Component of gradient perpendicular to ray direction
            # Ray bends toward higher n — adjust direction by perpendicular gradient
            parallel = np.dot(grad_n, d) * d
            perpendicular = grad_n - parallel

            # Update direction: bend toward higher n
            # Strength proportional to perpendicular gradient magnitude
            bend_strength = 0.5  # Tuning parameter — controls how sharply rays bend
            d = d + bend_strength * step_size * perpendicular

            # Renormalize
            d_norm = np.linalg.norm(d)
            if d_norm < 1e-10:
                break
            d = d / d_norm

            # Advance position
            pos = pos + step_size * d
            path.append(pos.copy())

        if len(path) < 2:
            return None

        return np.array(path)


def create_example_interface() -> np.ndarray:
    """
    Create an example interface media map for simulation
    
    Returns:
    --------
    media_map : np.ndarray
        2D array of refractive indices
    """
    # Create a 100x100 grid
    size = 100
    media_map = np.ones((size, size)) * 1.5  # Base value
    
    # Add some interface features
    # Center has high information density (complex controls)
    center_x, center_y = size//2, size//2
    y, x = np.ogrid[:size, :size]
    distance_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    
    # High density in center
    media_map[distance_from_center < 20] = 2.0
    
    # Medium density ring
    ring_mask = (distance_from_center >= 30) & (distance_from_center < 40)
    media_map[ring_mask] = 1.8
    
    # Low density corners
    corner_mask = (x < 20) & (y < 20) | (x > size-20) & (y > size-20)
    media_map[corner_mask] = 1.3
    
    # Add some directional anisotropy (expert vs novice patterns)
    # Experts: horizontal scanning (lower horizontal n)
    # Novices: vertical reading (lower vertical n)
    expert_pattern = np.sin(x / 10) * 0.1 + 1.0
    novice_pattern = np.sin(y / 10) * 0.1 + 1.0
    
    # Blend based on position (left: expert, right: novice)
    blend = x / size
    directional_factor = (1 - blend) * expert_pattern + blend * novice_pattern
    media_map = media_map * directional_factor
    
    return media_map


def plot_simulation_results(media_map: np.ndarray, 
                          simulator: DigitalOpticsSimulator,
                          results: Dict = None):
    """
    Plot simulation results
    
    Parameters:
    -----------
    media_map : np.ndarray
        Interface media map
    simulator : DigitalOpticsSimulator
        Simulator instance
    results : dict
        Ray tracing results (optional)
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Plot 1: Interface media map
    ax1 = axes[0, 0]
    im1 = ax1.imshow(media_map, cmap='viridis', origin='lower')
    ax1.set_title('Interface Media Map (Refractive Index n)')
    ax1.set_xlabel('Horizontal Attention')
    ax1.set_ylabel('Vertical Attention')
    plt.colorbar(im1, ax=ax1, label='Information Density (n)')
    
    # Plot 2: Gradient magnitude (shows boundaries)
    ax2 = axes[0, 1]
    grad_x, grad_y = np.gradient(media_map)
    grad_mag = np.sqrt(grad_x**2 + grad_y**2)
    im2 = ax2.imshow(grad_mag, cmap='hot', origin='lower')
    ax2.set_title('Information Density Gradients (Interface Boundaries)')
    ax2.set_xlabel('Horizontal Attention')
    ax2.set_ylabel('Vertical Attention')
    plt.colorbar(im2, ax=ax2, label='Gradient Magnitude')
    
    # Plot 3: Example ray tracing
    ax3 = axes[1, 0]
    ax3.imshow(media_map, cmap='viridis', alpha=0.3, origin='lower')
    
    if results and "ray_paths" in results:
        for i, path in enumerate(results["ray_paths"]):
            path_array = np.array(path)
            ax3.plot(path_array[:, 0], path_array[:, 1], 'r-', linewidth=2, alpha=0.7)
            ax3.scatter(path_array[0, 0], path_array[0, 1], c='g', s=100, marker='o', label='Start' if i == 0 else "")
            ax3.scatter(path_array[-1, 0], path_array[-1, 1], c='b', s=100, marker='s', label='End' if i == 0 else "")
        
        # Plot intersections
        if results["intersections"]:
            intersections = np.array(results["intersections"])
            ax3.scatter(intersections[:, 0], intersections[:, 1], c='yellow', s=50, marker='x', label='Boundary')
    
    ax3.set_title('Information Ray Tracing')
    ax3.set_xlabel('Horizontal Attention')
    ax3.set_ylabel('Vertical Attention')
    ax3.legend()
    
    # Plot 4: Aberration analysis
    ax4 = axes[1, 1]
    
    information_types = list(InformationType)
    aberration_types = ["chromatic", "spherical", "coma", "distortion", "total"]
    
    aberration_data = []
    for info_type in information_types:
        aberrations = simulator.calculate_aberrations(media_map, info_type)
        aberration_data.append([aberrations[ab] for ab in aberration_types])
    
    aberration_data = np.array(aberration_data)
    
    x = np.arange(len(information_types))
    width = 0.15
    
    for i, ab_type in enumerate(aberration_types):
        offset = (i - len(aberration_types)/2) * width
        ax4.bar(x + offset, aberration_data[:, i], width, label=ab_type)
    
    ax4.set_xlabel('Information Type')
    ax4.set_ylabel('Aberration Score')
    ax4.set_title('Aberration Analysis by Information Type')
    ax4.set_xticks(x)
    ax4.set_xticklabels([it.value for it in information_types])
    ax4.legend()
    
    plt.tight_layout()
    return fig


def main():
    """Main demonstration function"""
    print("=" * 60)
    print("Digital Optics Simulator for Urbit UI Research")
    print("Phase 0: Foundational Research - Optical Metaphor Formalization")
    print("=" * 60)
    
    # Initialize simulator
    simulator = DigitalOpticsSimulator()
    
    # Example 1: Snell's Law demonstration
    print("\n1. Snell's Law of Digital Refraction:")
    print("-" * 40)
    
    n_text = simulator.media["text"].base_refractive_index
    n_multimedia = simulator.media["multimedia"].base_refractive_index
    
    for incidence_deg in [0, 15, 30, 45, 60]:
        incidence_rad = np.radians(incidence_deg)
        refraction_rad = simulator.snells_law(n_text, n_multimedia, incidence_rad)
        
        if refraction_rad is not None:
            refraction_deg = np.degrees(refraction_rad)
            print(f"  Text→Multimedia: θ₁={incidence_deg}° → θ₂={refraction_deg:.1f}°")
        else:
            print(f"  Text→Multimedia: θ₁={incidence_deg}° → Total Internal Reflection")
    
    # Example 2: Lensmaker's Equation
    print("\n2. Lensmaker's Equation for Interface Elements:")
    print("-" * 40)
    
    # Example interface "lens" parameters
    f = simulator.lensmakers_equation(
        n1=1.5,    # Outer interface layer
        n2=2.0,    # Inner functional layer
        R1=10.0,   # Convex boundary toward user
        R2=5.0,    # Concave boundary away from user
        d=2.0      # Mediation thickness
    )
    
    print(f"  Calculated focal length: f = {f:.2f}")
    if abs(f) < 100:
        print(f"  Interpretation: Optimal viewing distance = {abs(f):.1f} attention units")
    else:
        print("  Interpretation: Minimal focusing (nearly flat interface)")
    
    # Example 3: Create and analyze example interface
    print("\n3. Interface Analysis:")
    print("-" * 40)
    
    media_map = create_example_interface()
    
    # Calculate aberrations for different information types
    for info_type in InformationType:
        aberrations = simulator.calculate_aberrations(media_map, info_type)
        print(f"  {info_type.value.capitalize()} information:")
        print(f"    Total aberration score: {aberrations['total']:.3f}")
        print(f"    Primary issue: {max(aberrations, key=aberrations.get)}")
    
    # Example 4: Ray tracing simulation
    print("\n4. Ray Tracing Simulation Setup:")
    print("-" * 40)
    
    # Create some test rays
    rays = [
        InformationRay(
            origin=(10, 50),
            direction=np.radians(30),
            intensity=0.8,
            information_type=InformationType.FUNCTIONAL,
            wavelength=0.5
        ),
        InformationRay(
            origin=(90, 50),
            direction=np.radians(150),
            intensity=0.6,
            information_type=InformationType.AESTHETIC,
            wavelength=0.7
        ),
    ]
    
    # Define media boundaries (circular regions)
    media_boundaries = [
        (50, 50, 20, "text", "multimedia"),  # Center multimedia region
        (30, 30, 15, "text", "text_icons"),  # Top-left icon region
        (70, 70, 15, "text", "ar_vr"),       # Bottom-right AR/VR region
    ]
    
    # Run simulation
    results = simulator.simulate_ray_tracing(rays, media_boundaries)
    
    print(f"  Simulated {len(rays)} information rays")
    print(f"  Total boundary interactions: {len(results['intersections'])}")
    print(f"  Refractions: {len(results['refractions'])}")
    print(f"  Total internal reflections: {results['total_internal_reflections']}")
    
    # Generate plots
    print("\n5. Generating Visualization...")
    fig = plot_simulation_results(media_map, simulator, results)
    
    # Save results
    from pathlib import Path
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    fig.savefig(f"{output_dir}/digital_optics_simulation.png", dpi=150, bbox_inches='tight')
    
    # Save simulation data
    with open(f"{output_dir}/simulation_results.json", 'w') as f:
        # Convert results to JSON-serializable format
        json_results = {
            "ray_paths": results["ray_paths"],
            "intersections": results["intersections"],
            "refractions": [
                {k: (list(v) if isinstance(v, tuple) else v) 
                 for k, v in r.items()} 
                for r in results["refractions"]
            ],
            "total_internal_reflections": results["total_internal_reflections"]
        }
        json.dump(json_results, f, indent=2)
    
    print(f"\nResults saved to {output_dir}/")
    print("Simulation complete!")
    
    # Show plot
    plt.show()


if __name__ == "__main__":
    main()