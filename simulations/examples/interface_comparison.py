#!/usr/bin/env python3
"""
Interface Design Comparison using Digital Optics.

Compare different interface designs using optical simulation.
"""
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
from pathlib import Path

# Add parent directory to path to import simulator
sys.path.append(str(Path(__file__).parent.parent))

from digital_optics_simulator import DigitalOpticsSimulator


def create_design_a():
    """Design A: Traditional web interface (header, sidebar, main, footer)"""
    size = 100
    media = np.ones((size, size)) * 1.5  # Base density
    
    y, x = np.mgrid[:size, :size]  # Fixed: use mgrid for 2D arrays
    center_x, center_y = size//2, size//2
    
    # Top navigation bar (low density)
    media[y < 10] = 1.2
    
    # Left sidebar (medium density)
    media[(x < 25) & (y >= 10)] = 1.8
    
    # Main content area (high density)
    main_mask = (x >= 25) & (x < 75) & (y >= 10) & (y < 80)
    media[main_mask] = 2.0 + 0.2 * np.sin(x[main_mask]/20) * np.sin(y[main_mask]/25)
    
    # Right sidebar (medium density with ads)
    right_mask = (x >= 75) & (y >= 10)
    media[right_mask] = 1.8 + 0.3 * np.random.randn(right_mask.sum())
    
    # Footer (low density)
    media[y >= 80] = 1.3
    
    return media, "Traditional Web Interface"


def create_design_b():
    """Design B: Mobile-first interface (cards, bottom nav)"""
    size = 100
    media = np.ones((size, size)) * 1.5
    
    y, x = np.mgrid[:size, :size]  # Fixed: use mgrid for 2D arrays
    
    # Top bar with search (medium density)
    media[y < 15] = 1.6
    
    # Main content cards (focal points)
    card_centers = [(25, 40), (75, 40), (50, 70)]
    for cx, cy in card_centers:
        distance = np.sqrt((x - cx)**2 + (y - cy)**2)
        card_mask = distance < 12
        media[card_mask] = 2.2 - 0.1 * (distance[card_mask] / 12)
    
    # Bottom navigation (medium density)
    media[y > 85] = 1.7
    
    # Smooth background gradient
    media += 0.1 * np.sin(x/30 + y/40)
    
    return media, "Mobile-First Interface"


def create_design_c():
    """Design C: LCARS-inspired (quadrant-based, high contrast)"""
    size = 100
    media = np.ones((size, size)) * 1.0  # Low base for contrast
    
    y, x = np.mgrid[:size, :size]  # Fixed: use mgrid for 2D arrays
    
    # Four quadrants with different densities
    # Top-left: Status/Info (high density, precise)
    tl_mask = (x < 50) & (y < 50)
    media[tl_mask] = 2.1 + 0.1 * np.sin(x[tl_mask]/15) * np.cos(y[tl_mask]/18)
    
    # Top-right: Primary controls (very high density)
    tr_mask = (x >= 50) & (y < 50)
    media[tr_mask] = 2.4 - 0.05 * np.abs(x[tr_mask] - 75)
    
    # Bottom-left: Secondary info (medium density)
    bl_mask = (x < 50) & (y >= 50)
    media[bl_mask] = 1.8 + 0.05 * np.cos(x[bl_mask]/20 + y[bl_mask]/25)
    
    # Bottom-right: Tertiary functions (low-medium density)
    br_mask = (x >= 50) & (y >= 50)
    media[br_mask] = 1.6 + 0.1 * np.sin((x[br_mask] + y[br_mask])/25)
    
    # Interstitial zones (shared functions)
    interstitial = np.abs(x - 50) < 5
    media[interstitial] = 1.9  # Moderate density for shared functions
    
    return media, "LCARS-Inspired Interface"


def create_design_d():
    """Design D: Minimalist/zen interface (single focal point)"""
    size = 100
    media = np.ones((size, size)) * 1.3  # Low base density
    
    y, x = np.mgrid[:size, :size]  # Fixed: use mgrid for 2D arrays
    center_x, center_y = size//2, size//2
    
    # Single focal point in center
    distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
    focal_mask = distance < 20
    media[focal_mask] = 1.8 * np.exp(-distance[focal_mask]**2 / 200)
    
    # Very subtle gradients
    media += 0.05 * np.sin(x/50) * np.sin(y/50)
    
    return media, "Minimalist Interface"


def evaluate_design(media_map, name, simulator):
    """Evaluate a design and return metrics"""
    metrics = {}
    
    # Basic statistics
    metrics['name'] = name
    metrics['size'] = media_map.shape
    metrics['mean_density'] = float(np.mean(media_map))
    metrics['std_density'] = float(np.std(media_map))
    metrics['min_density'] = float(np.min(media_map))
    metrics['max_density'] = float(np.max(media_map))
    
    # Cognitive load estimate (lower is better)
    # More uniform = lower cognitive load
    uniformity = 1.0 / (1.0 + metrics['std_density'])
    metrics['uniformity_score'] = uniformity
    
    # Focal points (regions with density > mean + std)
    focal_threshold = metrics['mean_density'] + metrics['std_density']
    focal_mask = media_map > focal_threshold
    metrics['focal_area'] = float(np.sum(focal_mask)) / media_map.size
    metrics['num_focal_regions'] = 0  # Would need connected components
    
    # Information flow analysis
    # Simulate rays through the medium
    num_rays = 10
    ray_angles = np.linspace(0, np.pi/3, num_rays)
    total_deflection = 0
    rays_completed = 0
    
    for angle in ray_angles:
        try:
            # Create a test ray
            start_pos = np.array([0, 50])
            direction = np.array([np.cos(angle), np.sin(angle)])
            
            # Trace through medium (simplified)
            path = simulator.trace_ray_through_medium(
                media_map, start_pos, direction, steps=50
            )
            
            if path is not None and len(path) > 1:
                # Calculate total deflection
                initial_dir = direction
                final_dir = (path[-1] - path[-2]) / np.linalg.norm(path[-1] - path[-2])
                deflection = np.arccos(np.clip(np.dot(initial_dir, final_dir), -1, 1))
                total_deflection += deflection
                rays_completed += 1
                
        except Exception as e:
            # Skip rays that fail
            continue
    
    if rays_completed > 0:
        metrics['avg_deflection'] = total_deflection / rays_completed
        metrics['rays_completed'] = rays_completed
    else:
        metrics['avg_deflection'] = 0
        metrics['rays_completed'] = 0
    
    # Clarity score (lower deflection = clearer information flow)
    clarity = 1.0 / (1.0 + metrics['avg_deflection'])
    metrics['clarity_score'] = clarity
    
    # Overall quality score (combines uniformity and clarity)
    metrics['quality_score'] = 0.6 * clarity + 0.4 * uniformity
    
    return metrics


def plot_design(media_map, name, metrics, ax):
    """Plot a design with its metrics"""
    im = ax.imshow(media_map, cmap='viridis', origin='lower')
    ax.set_title(f"{name}\nQuality: {metrics['quality_score']:.3f}")
    ax.set_xlabel(f"Uniformity: {metrics['uniformity_score']:.3f}")
    ax.set_ylabel(f"Clarity: {metrics['clarity_score']:.3f}")
    
    # Add colorbar
    plt.colorbar(im, ax=ax, label='Information Density')
    
    return im


def plot_comparison(metrics_list, output_dir=None):
    if output_dir is None:
        script_dir = Path(__file__).parent
        output_dir = script_dir.parent / "output"
    """Plot comparison of all designs"""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    for idx, (media_map, name, metrics) in enumerate(metrics_list):
        plot_design(media_map, name, metrics, axes[idx])
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, "interface_comparison.png")
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"Saved comparison plot: {output_path}")
    
    # Create metrics comparison table
    print("\n" + "="*80)
    print("INTERFACE DESIGN COMPARISON METRICS")
    print("="*80)
    
    headers = ["Design", "Quality", "Uniformity", "Clarity", "Avg Density", "Focal Area"]
    print(f"{headers[0]:20} {headers[1]:>10} {headers[2]:>10} {headers[3]:>10} {headers[4]:>12} {headers[5]:>10}")
    print("-"*80)
    
    for _, name, metrics in metrics_list:
        print(f"{name:20} {metrics['quality_score']:10.3f} {metrics['uniformity_score']:10.3f} "
              f"{metrics['clarity_score']:10.3f} {metrics['mean_density']:12.3f} "
              f"{metrics['focal_area']:10.3f}")
    
    return True


def plot_metrics_radar(metrics_list, output_dir=None):
    if output_dir is None:
        script_dir = Path(__file__).parent
        output_dir = script_dir.parent / "output"
    """Create radar chart comparing metrics"""
    try:
        from matplotlib.patches import Circle, RegularPolygon
        from matplotlib.path import Path
        from matplotlib.spines import Spine
        from matplotlib.projections.polar import PolarAxes
        from matplotlib.projections import register_projection
        
        # Define radar projection
        def radar_factory(num_vars, frame='circle'):
            theta = np.linspace(0, 2*np.pi, num_vars, endpoint=False)
            
            class RadarAxes(PolarAxes):
                name = 'radar'
                
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, **kwargs)
                    self.set_theta_zero_location('N')
                
                def fill(self, *args, closed=True, **kwargs):
                    return super().fill(closed=closed, *args, **kwargs)
                
                def plot(self, *args, **kwargs):
                    lines = super().plot(*args, **kwargs)
                    for line in lines:
                        self._close_line(line)
                
                def _close_line(self, line):
                    x, y = line.get_data()
                    if x[0] != x[-1]:
                        x = np.concatenate((x, [x[0]]))
                        y = np.concatenate((y, [y[0]]))
                        line.set_data(x, y)
            
            register_projection(RadarAxes)
            return theta
        
        # Prepare data for radar chart
        categories = ['Quality', 'Uniformity', 'Clarity', 'Mean Density', 'Focal Area']
        num_vars = len(categories)
        
        theta = radar_factory(num_vars, frame='polygon')
        
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='radar'))
        
        # Plot each design
        designs_data = []
        design_names = []
        
        for _, name, metrics in metrics_list:
            # Normalize metrics for radar chart
            # Quality, Uniformity, Clarity are already 0-1
            # Normalize density and focal area to 0-1 range
            norm_density = metrics['mean_density'] / 3.0  # Max expected density ~3.0
            norm_focal = metrics['focal_area'] * 5.0  # Scale up focal area
            
            data = [
                metrics['quality_score'],
                metrics['uniformity_score'],
                metrics['clarity_score'],
                np.clip(norm_density, 0, 1),
                np.clip(norm_focal, 0, 1)
            ]
            
            designs_data.append(data)
            design_names.append(name)
        
        colors = ['b', 'g', 'r', 'c']
        for idx, (data, name) in enumerate(zip(designs_data, design_names)):
            ax.plot(theta, data, color=colors[idx], label=name)
            ax.fill(theta, data, color=colors[idx], alpha=0.25)
        
        # Set variable labels - different matplotlib versions have different APIs
        try:
            # Newer matplotlib
            ax.set_varlabels(categories)
        except AttributeError:
            # Older matplotlib
            ax.set_xticklabels(categories)
        ax.set_title('Interface Design Comparison (Radar Chart)', size=15, pad=20)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        
        plt.tight_layout()
        output_path = os.path.join(output_dir, "interface_radar_comparison.png")
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"Saved radar chart: {output_path}")
        return True
        
    except ImportError as e:
        print(f"Radar chart skipped (matplotlib version may not support): {e}")
        return False


def main():
    """Main comparison function"""
    print("Interface Design Comparison using Digital Optics")
    print("=" * 80)
    
    # Create output directory
    script_dir = Path(__file__).parent
    output_dir = script_dir.parent / "output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize simulator
    simulator = DigitalOpticsSimulator()
    
    # Create designs
    design_creators = [
        create_design_a,
        create_design_b, 
        create_design_c,
        create_design_d
    ]
    
    print("\nCreating interface designs...")
    designs = []
    for creator in design_creators:
        media, name = creator()
        designs.append((media, name))
        print(f"  ✅ Created: {name}")
    
    # Evaluate designs
    print("\nEvaluating designs with digital optics...")
    metrics_list = []
    for media, name in designs:
        metrics = evaluate_design(media, name, simulator)
        metrics_list.append((media, name, metrics))
        print(f"  ✅ Evaluated: {name}")
        print(f"     Quality: {metrics['quality_score']:.3f}, "
              f"Uniformity: {metrics['uniformity_score']:.3f}, "
              f"Clarity: {metrics['clarity_score']:.3f}")
    
    # Generate visualizations
    print("\nGenerating visualizations...")
    plot_comparison(metrics_list, output_dir)
    plot_metrics_radar(metrics_list, output_dir)
    
    # Save metrics to JSON
    import json
    metrics_dict = {}
    for media, name, metrics in metrics_list:
        # Convert numpy types to Python types for JSON
        clean_metrics = {}
        for key, value in metrics.items():
            if isinstance(value, (np.integer, np.floating)):
                clean_metrics[key] = float(value)
            else:
                clean_metrics[key] = value
        metrics_dict[name] = clean_metrics
    
    json_path = os.path.join(output_dir, "interface_metrics.json")
    with open(json_path, 'w') as f:
        json.dump(metrics_dict, f, indent=2)
    
    print(f"\nSaved metrics: {json_path}")
    
    # Determine best design
    best_design = max(metrics_list, key=lambda x: x[2]['quality_score'])
    worst_design = min(metrics_list, key=lambda x: x[2]['quality_score'])
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Best design: {best_design[1]} (Quality: {best_design[2]['quality_score']:.3f})")
    print(f"Worst design: {worst_design[1]} (Quality: {worst_design[2]['quality_score']:.3f})")
    
    print("\n" + "="*80)
    print("OPTICAL INSIGHTS")
    print("="*80)
    
    insights = []
    for media, name, metrics in metrics_list:
        insight = f"{name}: "
        clarity = metrics['clarity_score']
        if clarity > 0.9:
            insight += "Outstanding information flow clarity. "
        elif clarity > 0.75:
            insight += "Good information flow clarity. "
        elif clarity > 0.5:
            insight += "Moderate information flow. "
        else:
            insight += "Information flow could be improved. "

        if metrics['uniformity_score'] > 0.8:
            insight += "Well-balanced density distribution."
        elif metrics['uniformity_score'] > 0.6:
            insight += "Reasonably balanced density."
        else:
            insight += "Density varies significantly."
        
        insights.append(insight)
    
    for insight in insights:
        print(f"• {insight}")
    
    print("\n" + "="*80)
    print("✅ Interface comparison completed successfully!")
    print(f"📁 Output saved in: {output_dir}/")
    print("="*80)
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)