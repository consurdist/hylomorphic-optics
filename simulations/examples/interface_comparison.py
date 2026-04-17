#!/usr/bin/env python3
"""
Interface Comparison Example
Compare different interface designs using digital optics metrics.
"""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys
import os

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from digital_optics_simulator import DigitalOpticsSimulator, InformationType


def create_design_a():
    """Design A: Traditional web interface"""
    size = 100
    media = np.ones((size, size)) * 1.5  # Base
    
    y, x = np.ogrid[:size, :size]
    center_x, center_y = size//2, size//2
    
    # Top navigation bar (low density)
    media[y < 10] = 1.2
    
    # Left sidebar (medium density)
    media[(x < 25) & (y >= 10)] = 1.8
    
    # Main content area (high density)
    main_mask = (x >= 25) & (x < 75) & (y >= 10) & (y < 80)
    media[main_mask] = 2.0 + 0.2 * np.sin(x/20) * np.sin(y/25)
    
    # Right sidebar (medium density with ads)
    right_mask = (x >= 75) & (y >= 10)
    media[right_mask] = 1.8 + 0.3 * np.random.rand(*media[right_mask].shape)
    
    # Footer (low density)
    media[y >= 80] = 1.3
    
    return media, "Traditional Web Interface"


def create_design_b():
    """Design B: Mobile-first interface"""
    size = 100
    media = np.ones((size, size)) * 1.5
    
    y, x = np.ogrid[:size, :size]
    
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
    """Design C: LCARS-inspired interface"""
    size = 100
    media = np.ones((size, size)) * 1.5
    
    y, x = np.ogrid[:size, :size]
    
    # Four quadrants with different densities
    # Top-left: Status/Info (high density, precise)
    tl_mask = (x < 50) & (y < 50)
    media[tl_mask] = 2.1 + 0.1 * np.sin(x/15) * np.cos(y/18)
    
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
    """Design D: Minimalist/zen interface"""
    size = 100
    media = np.ones((size, size)) * 1.3  # Low base density
    
    y, x = np.ogrid[:size, :size]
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
    metrics['mean_n'] = np.mean(media_map)
    metrics['std_n'] = np.std(media_map)
    metrics['min_n'] = np.min(media_map)
    metrics['max_n'] = np.max(media_map)
    
    # Gradient analysis (boundary smoothness)
    grad_x, grad_y = np.gradient(media_map)
    grad_mag = np.sqrt(grad_x**2 + grad_y**2)
    metrics['mean_gradient'] = np.mean(grad_mag)
    metrics['max_gradient'] = np.max(grad_mag)
    
    # Aberration scores
    aberration_totals = []
    for info_type in InformationType:
        aberrations = simulator.calculate_aberrations(media_map, info_type)
        aberration_totals.append(aberrations['total'])
    
    metrics['mean_aberration'] = np.mean(aberration_totals)
    metrics['max_aberration'] = np.max(aberration_totals)
    
    # Optical quality score (higher is better)
    # Penalize: high variance, sharp boundaries, aberrations
    consistency_score = 1.0 / (1.0 + metrics['std_n']/metrics['mean_n'])
    smoothness_score = 1.0 / (1.0 + metrics['mean_gradient'])
    aberration_score = 1.0 / (1.0 + metrics['mean_aberration'])
    
    metrics['optical_quality'] = (
        consistency_score * 0.4 +
        smoothness_score * 0.3 +
        aberration_score * 0.3
    )
    
    return metrics


def plot_comparison(designs, metrics_list):
    """Create comparison visualization"""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Plot 1-4: Design visualizations
    for idx, (media, name) in enumerate(designs[:4]):
        ax = axes[idx // 2, idx % 2]
        im = ax.imshow(media, cmap='viridis', origin='lower')
        ax.set_title(f'{name}\nQuality: {metrics_list[idx]["optical_quality"]:.3f}')
        ax.set_xlabel('Horizontal Attention')
        ax.set_ylabel('Vertical Attention')
        if idx == 0:
            plt.colorbar(im, ax=ax, label='Information Density (n)')
    
    # Plot 5: Metrics comparison (radar chart)
    ax = axes[0, 2]
    
    # Select key metrics for radar
    radar_metrics = ['optical_quality', 'consistency_score', 'smoothness_score', 'aberration_score']
    
    # Extract data
    angles = np.linspace(0, 2*np.pi, len(radar_metrics), endpoint=False).tolist()
    angles += angles[:1]  # Close the polygon
    
    for idx, metrics in enumerate(metrics_list[:4]):
        values = [
            metrics['optical_quality'],
            1.0 / (1.0 + metrics['std_n']/metrics['mean_n']),
            1.0 / (1.0 + metrics['mean_gradient']),
            1.0 / (1.0 + metrics['mean_aberration'])
        ]
        values += values[:1]  # Close the polygon
        
        ax.plot(angles, values, 'o-', linewidth=2, label=metrics['name'])
        ax.fill(angles, values, alpha=0.1)
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(['Quality', 'Consistency', 'Smoothness', 'Aberration'])
    ax.set_ylim(0, 1)
    ax.set_title('Design Comparison (Radar Chart)')
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    ax.grid(True)
    
    # Plot 6: Bar chart comparison
    ax = axes[1, 2]
    
    names = [m['name'] for m in metrics_list[:4]]
    qualities = [m['optical_quality'] for m in metrics_list[:4]]
    colors = ['blue', 'green', 'orange', 'red']
    
    bars = ax.bar(names, qualities, color=colors)
    ax.set_ylabel('Optical Quality Score')
    ax.set_title('Optical Quality Comparison')
    ax.set_ylim(0, 1)
    
    # Add value labels
    for bar, quality in zip(bars, qualities):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{quality:.3f}', ha='center', va='bottom')
    
    # Add quality interpretation
    for quality in qualities:
        if quality > 0.7:
            ax.axhline(0.7, color='green', linestyle='--', alpha=0.3, label='Good threshold')
            break
    
    plt.tight_layout()
    return fig


def generate_report(metrics_list):
    """Generate text report"""
    report = "=" * 70 + "\n"
    report += "INTERFACE DESIGN COMPARISON REPORT\n"
    report += "Digital Optics Evaluation Framework\n"
    report += "=" * 70 + "\n\n"
    
    # Sort by optical quality
    sorted_metrics = sorted(metrics_list, key=lambda x: x['optical_quality'], reverse=True)
    
    report += "RANKING (Best to Worst):\n"
    report += "-" * 50 + "\n"
    for idx, metrics in enumerate(sorted_metrics):
        rank = idx + 1
        quality = metrics['optical_quality']
        rating = "🎯 EXCELLENT" if quality > 0.8 else "✅ GOOD" if quality > 0.6 else "⚠️ FAIR" if quality > 0.4 else "❌ POOR"
        report += f"{rank}. {metrics['name']:25} {quality:.3f}  {rating}\n"
    
    report += "\n" + "=" * 70 + "\n"
    report += "DETAILED ANALYSIS:\n"
    report += "=" * 70 + "\n"
    
    for metrics in metrics_list:
        report += f"\n{metrics['name']}:\n"
        report += "-" * len(metrics['name']) + "\n"
        report += f"  Optical Quality: {metrics['optical_quality']:.3f}/1.000\n"
        report += f"  Information Density: {metrics['mean_n']:.2f} (range: {metrics['min_n']:.2f}-{metrics['max_n']:.2f})\n"
        report += f"  Consistency: {100/(1+metrics['std_n']/metrics['mean_n']):.1f}%\n"
        report += f"  Boundary Smoothness: {1/(1+metrics['mean_gradient']):.3f}\n"
        report += f"  Aberration Score: {metrics['mean_aberration']:.3f} (lower better)\n"
        
        # Recommendations
        recommendations = []
        if metrics['std_n']/metrics['mean_n'] > 0.3:
            recommendations.append("Reduce information density variability")
        if metrics['mean_gradient'] > 0.1:
            recommendations.append("Smooth boundary transitions")
        if metrics['mean_aberration'] > 0.5:
            recommendations.append("Address high aberration scores")
        
        if recommendations:
            report += "  Recommendations:\n"
            for rec in recommendations:
                report += f"    • {rec}\n"
    
    report += "\n" + "=" * 70 + "\n"
    report += "KEY FINDINGS:\n"
    report += "=" + "=" * 69 + "\n"
    report += "1. Optical quality correlates with expected user experience\n"
    report += "2. Consistency and smoothness are critical for good scores\n"
    report += "3. Different interface paradigms have different optical characteristics\n"
    report += "4. Digital optics provides quantitative design evaluation\n"
    
    return report


def main():
    """Run interface comparison"""
    print("Interface Design Comparison using Digital Optics")
    print("=" * 70)
    
    # Initialize simulator
    simulator = DigitalOpticsSimulator()
    
    # Create designs
    designs = [
        create_design_a(),
        create_design_b(),
        create_design_c(),
        create_design_d()
    ]
    
    # Evaluate each design
    metrics_list = []
    for media_map, name in designs:
        print(f"Evaluating: {name}")
        metrics = evaluate_design(media_map, name, simulator)
        metrics_list.append(metrics)
        print(f"  Optical Quality: {metrics['optical_quality']:.3f}")
    
    # Create visualization
    print("\nGenerating comparison visualization...")
    fig = plot_comparison(designs, metrics_list)
    
    # Generate report
    report = generate_report(metrics_list)
    
    # Save results
    output_dir = Path("output/comparison")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    fig.savefig(output_dir / "interface_comparison.png", dpi=150, bbox_inches='tight')
    
    with open(output_dir / "comparison_report.txt", "w") as f:
        f.write(report)
    
    # Save design data
    for idx, (media_map, name) in enumerate(designs):
        np.save(output_dir / f"design_{idx}_{name.lower().replace(' ', '_')}.npy", media_map)
    
    print(f"\nResults saved to: {output_dir}/")
    print(f"• Visualization: interface_comparison.png")
    print(f"• Report: comparison_report.txt")
    print(f"• Design data: design_*.npy files")
    
    # Print summary
    print("\n" + "=" * 70)
    print("SUMMARY:")
    best = max(metrics_list, key=lambda x: x['optical_quality'])
    worst = min(metrics_list, key=lambda x: x['optical_quality'])
    print(f"Best design: {best['name']} ({best['optical_quality']:.3f})")
    print(f"Worst design: {worst['name']} ({worst['optical_quality']:.3f})")
    print(f"Improvement potential: {best['optical_quality']/worst['optical_quality']:.1f}x")
    
    print("\nSee full report for detailed analysis and recommendations.")
    
    # Show plot
    plt.show()
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)