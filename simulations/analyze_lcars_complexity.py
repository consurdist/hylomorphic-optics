#!/usr/bin/env python3
"""
Analyze visual complexity of LCARS screens.
Measures information density, visual "busyness", and interface complexity.
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
from PIL import Image
import numpy as np
import time
import math

# Configuration
CURATED_DIR = Path("../vault/Source material/external/lcars_curated")
COMPLEXITY_ANALYSIS_DIR = Path("../vault/Source material/external/complexity_analysis")
COMPLEXITY_ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

def calculate_complexity_metrics(img_path: Path) -> Optional[Dict]:
    """
    Calculate multiple complexity metrics for an LCARS screen.
    
    Metrics:
    1. Edge Density - Measures structural complexity
    2. Color Variety - Measures color complexity
    3. Entropy - Measures information content
    4. Symmetry - Measures visual balance
    5. Fractal Dimension - Measures detail complexity
    """
    try:
        with Image.open(img_path) as img:
            width, height = img.size
            
            # Skip very small images
            if width < 40 or height < 40:
                return None
            
            # Convert to grayscale for some metrics
            gray_img = img.convert('L')
            gray_array = np.array(gray_img)
            
            # Convert to RGB for color metrics
            rgb_img = img.convert('RGB')
            rgb_array = np.array(rgb_img)
            
            # 1. EDGE DENSITY (Simple gradient-based)
            if gray_array.shape[0] > 2 and gray_array.shape[1] > 2:
                # Calculate gradients
                grad_x = np.abs(gray_array[1:, :] - gray_array[:-1, :])
                grad_y = np.abs(gray_array[:, 1:] - gray_array[:, :-1])
                
                # Normalize to 0-100 scale
                max_possible_gradient = 255 * 2  # Max difference in both directions
                edge_density = (np.mean(grad_x) + np.mean(grad_y)) / max_possible_gradient * 100
                edge_density = min(100, max(0, edge_density))
            else:
                edge_density = 0
            
            # 2. COLOR VARIETY (Simplified without k-means)
            # Resize for faster processing
            small_rgb = rgb_img.resize((50, 50))
            small_array = np.array(small_rgb)
            
            # Count unique colors (approximate by binning)
            flattened = small_array.reshape(-1, 3)
            # Bin colors to reduce computation
            binned = (flattened // 32) * 32  # Reduce to 8 bins per channel (8x8x8 = 512 colors)
            unique_colors = len(np.unique(binned, axis=0))
            max_possible = 512  # 8x8x8 color bins
            color_variety = (unique_colors / max_possible) * 100
            
            # 3. ENTROPY (Information content)
            # Calculate histogram
            hist, _ = np.histogram(gray_array.flatten(), bins=256, range=(0, 256))
            hist = hist / hist.sum()  # Normalize to probabilities
            
            # Calculate entropy (avoid log(0))
            entropy = 0
            for p in hist:
                if p > 0:
                    entropy -= p * math.log2(p)
            
            # Normalize entropy (max is log2(256) = 8)
            normalized_entropy = (entropy / 8) * 100
            
            # 4. SYMMETRY (Horizontal and vertical)
            def symmetry_score(array, axis):
                """Calculate symmetry along given axis"""
                if axis == 0:  # Horizontal symmetry (left-right)
                    mid = array.shape[1] // 2
                    left = array[:, :mid]
                    right = array[:, -mid:]
                    # Flip right for comparison
                    right_flipped = np.flip(right, axis=1)
                else:  # Vertical symmetry (top-bottom)
                    mid = array.shape[0] // 2
                    top = array[:mid, :]
                    bottom = array[-mid:, :]
                    # Flip bottom for comparison
                    bottom_flipped = np.flip(bottom, axis=0)
                    left, right_flipped = top, bottom_flipped
                
                if left.size == 0 or right_flipped.size == 0:
                    return 0
                
                # Calculate difference
                diff = np.abs(left.astype(float) - right_flipped.astype(float))
                avg_diff = np.mean(diff)
                
                # Convert to similarity score (0-100)
                similarity = 100 - (avg_diff / 255 * 100)
                return max(0, min(100, similarity))
            
            horizontal_symmetry = symmetry_score(gray_array, axis=0)
            vertical_symmetry = symmetry_score(gray_array, axis=1)
            avg_symmetry = (horizontal_symmetry + vertical_symmetry) / 2
            
            # 5. FRACTAL DIMENSION (Box-counting approximation)
            def approximate_fractal_dimension(binary_array, max_box_size=16):
                """Approximate fractal dimension using box-counting"""
                sizes = []
                counts = []
                
                for box_size in range(2, min(max_box_size, min(binary_array.shape)//2)):
                    # Count boxes needed to cover "foreground"
                    count = 0
                    for i in range(0, binary_array.shape[0], box_size):
                        for j in range(0, binary_array.shape[1], box_size):
                            box = binary_array[i:i+box_size, j:j+box_size]
                            if np.any(box):
                                count += 1
                    
                    if count > 0:
                        sizes.append(box_size)
                        counts.append(count)
                
                if len(sizes) < 2:
                    return 1.0  # Default for simple shapes
                
                # Linear regression on log-log plot
                log_sizes = np.log(1.0 / np.array(sizes))
                log_counts = np.log(np.array(counts))
                
                # Simple slope calculation
                if len(log_sizes) > 1:
                    slope = (log_counts[-1] - log_counts[0]) / (log_sizes[-1] - log_sizes[0])
                    return abs(slope)
                else:
                    return 1.0
            
            # Create binary image for fractal analysis (edges as foreground)
            edge_threshold = np.mean(gray_array) * 1.5
            binary = (gray_array > edge_threshold).astype(int)
            fractal_dim = approximate_fractal_dimension(binary)
            
            # Normalize fractal dimension (typical range 1.0-2.0 for images)
            fractal_score = ((fractal_dim - 1.0) / 1.0) * 100  # Map 1.0-2.0 to 0-100
            fractal_score = max(0, min(100, fractal_score))
            
            # 6. OVERALL COMPLEXITY SCORE (Weighted combination)
            weights = {
                'edge_density': 0.30,      # Structural complexity
                'color_variety': 0.25,     # Color complexity
                'entropy': 0.20,           # Information content
                'symmetry': 0.15,          # Visual balance (inverse)
                'fractal': 0.10,           # Detail complexity
            }
            
            # Convert symmetry to complexity (low symmetry = high complexity)
            symmetry_complexity = 100 - avg_symmetry
            
            overall_score = (
                weights['edge_density'] * edge_density +
                weights['color_variety'] * color_variety +
                weights['entropy'] * normalized_entropy +
                weights['symmetry'] * symmetry_complexity +
                weights['fractal'] * fractal_score
            )
            
            # Categorize complexity
            if overall_score < 30:
                complexity_category = "simple"
            elif overall_score < 60:
                complexity_category = "moderate"
            else:
                complexity_category = "complex"
            
            return {
                'filename': img_path.name,
                'filepath': str(img_path.relative_to(CURATED_DIR)),
                'image_size': (width, height),
                'metrics': {
                    'edge_density': round(edge_density, 2),
                    'color_variety': round(color_variety, 2),
                    'entropy': round(normalized_entropy, 2),
                    'symmetry': round(avg_symmetry, 2),
                    'fractal_dimension': round(fractal_score, 2),
                },
                'overall_complexity': round(overall_score, 2),
                'complexity_category': complexity_category,
                'weights_used': weights,
            }
            
    except Exception as e:
        print(f"  Error analyzing {img_path.name}: {e}")
        return None

def analyze_complexity_batch(image_paths: List[Path], batch_size: int = 50) -> Dict:
    """Analyze complexity for a batch of images"""
    print(f"Analyzing {len(image_paths)} images for visual complexity...")
    
    all_results = []
    complexity_by_device = defaultdict(list)
    complexity_categories = defaultdict(int)
    
    start_time = time.time()
    
    for i, img_path in enumerate(image_paths, 1):
        if i % 20 == 0:
            elapsed = time.time() - start_time
            print(f"  Processed {i}/{len(image_paths)} images...")
        
        result = calculate_complexity_metrics(img_path)
        if result:
            all_results.append(result)
            
            # Categorize by device type from path
            path_str = str(img_path).lower()
            if 'console' in path_str:
                device_type = 'console'
            elif 'padd' in path_str or 'tricorder' in path_str:
                device_type = 'handheld'
            elif 'medical' in path_str:
                device_type = 'medical'
            elif 'science' in path_str:
                device_type = 'science'
            else:
                device_type = 'other'
            
            complexity_by_device[device_type].append(result['overall_complexity'])
            complexity_categories[result['complexity_category']] += 1
    
    elapsed = time.time() - start_time
    
    # Calculate statistics
    device_stats = {}
    for device, scores in complexity_by_device.items():
        if scores:
            device_stats[device] = {
                'count': len(scores),
                'average': round(np.mean(scores), 2),
                'std_dev': round(np.std(scores), 2),
                'min': round(min(scores), 2),
                'max': round(max(scores), 2),
            }
    
    all_scores = [r['overall_complexity'] for r in all_results]
    overall_stats = {
        'count': len(all_scores),
        'average': round(np.mean(all_scores), 2) if all_scores else 0,
        'std_dev': round(np.std(all_scores), 2) if all_scores else 0,
        'min': round(min(all_scores), 2) if all_scores else 0,
        'max': round(max(all_scores), 2) if all_scores else 0,
    }
    
    return {
        'results': all_results,
        'statistics': {
            'total_analyzed': len(all_results),
            'overall_complexity': overall_stats,
            'device_complexity': device_stats,
            'category_distribution': dict(complexity_categories),
        },
        'performance': {
            'total_time_seconds': round(elapsed, 2),
            'images_per_second': round(len(image_paths) / elapsed, 2) if elapsed > 0 else 0,
        }
    }

def generate_complexity_insights(analysis_data: Dict) -> Dict:
    """Generate insights from complexity analysis"""
    stats = analysis_data['statistics']
    
    # Calculate complexity ranges
    all_scores = [r['overall_complexity'] for r in analysis_data['results']]
    
    # Define complexity bands
    if all_scores:
        low_complexity = len([s for s in all_scores if s < 30])
        medium_complexity = len([s for s in all_scores if 30 <= s < 60])
        high_complexity = len([s for s in all_scores if s >= 60])
        
        total = len(all_scores)
        bands = {
            'simple': round(low_complexity / total * 100, 2),
            'moderate': round(medium_complexity / total * 100, 2),
            'complex': round(high_complexity / total * 100, 2),
        }
    else:
        bands = {'simple': 0, 'moderate': 0, 'complex': 0}
    
    # Analyze device patterns
    device_patterns = {}
    for device, device_stats in stats['device_complexity'].items():
        avg_score = device_stats['average']
        if avg_score < 30:
            category = "simple"
        elif avg_score < 60:
            category = "moderate"
        else:
            category = "complex"
        
        device_patterns[device] = {
            'average_complexity': avg_score,
            'category': category,
            'sample_size': device_stats['count'],
            'consistency': f"±{device_stats['std_dev']:.1f}",
        }
    
    # Most influential metrics
    if analysis_data['results']:
        # Calculate average of each metric
        metric_sums = defaultdict(float)
        for result in analysis_data['results']:
            for metric, value in result['metrics'].items():
                metric_sums[metric] += value
        
        metric_averages = {}
        for metric, total in metric_sums.items():
            metric_averages[metric] = round(total / len(analysis_data['results']), 2)
        
        # Find highest contributing metric
        highest_metric = max(metric_averages.items(), key=lambda x: x[1])[0] if metric_averages else None
    else:
        metric_averages = {}
        highest_metric = None
    
    return {
        'overview': {
            'images_analyzed': stats['total_analyzed'],
            'overall_average_complexity': stats['overall_complexity']['average'],
            'complexity_distribution': bands,
            'complexity_range': f"{stats['overall_complexity']['min']:.1f}-{stats['overall_complexity']['max']:.1f}",
        },
        'device_analysis': device_patterns,
        'metric_analysis': {
            'average_metrics': metric_averages,
            'highest_contributing_metric': highest_metric,
        },
        'design_implications': {
            'simple_interfaces': 'Clear, focused, minimal distraction',
            'moderate_interfaces': 'Balanced information density',
            'complex_interfaces': 'Information-rich, requires user expertise',
        },
        'recommendations': [
            "1. Match complexity level to user expertise and task criticality",
            "2. Use complexity metrics to optimize information density",
            "3. Balance visual richness with cognitive load",
            "4. Consider device-specific complexity constraints",
            "5. Validate complexity scores with user testing when possible",
        ],
    }

def main():
    """Main complexity analysis function"""
    print("LCARS VISUAL COMPLEXITY ANALYSIS")
    print("=" * 60)
    print("Measuring information density and visual complexity patterns")
    print("=" * 60)
    
    # Find images (skip hidden files)
    print("\nFinding images...")
    images = []
    for ext in ['.jpg', '.jpeg', '.png']:
        found = list(CURATED_DIR.rglob(f"*{ext}"))
        # Filter out hidden files
        found = [img for img in found if not img.name.startswith('._')]
        images.extend(found)
    
    print(f"Found {len(images)} images for complexity analysis")
    
    if len(images) < 10:
        print("Not enough images found for meaningful analysis.")
        return
    
    # Analyze all images
    sample_size = min(100, len(images))  # Start with 100 for testing
    print(f"Analyzing {sample_size} images...")
    
    analysis_data = analyze_complexity_batch(images[:sample_size])
    
    if not analysis_data['results']:
        print("No images could be analyzed for complexity patterns.")
        return
    
    # Generate insights
    insights = generate_complexity_insights(analysis_data)
    
    # Save results
    print("\nSaving results...")
    
    # 1. Full analysis data
    full_data = {
        'metadata': {
            'analysis_date': time.strftime("%Y-%m-%d %H:%M:%S"),
            'total_images_found': len(images),
            'sample_analyzed': sample_size,
            'successfully_analyzed': len(analysis_data['results']),
        },
        'analysis_results': analysis_data,
        'insights': insights,
    }
    
    with open(COMPLEXITY_ANALYSIS_DIR / "complexity_analysis_full.json", 'w') as f:
        json.dump(full_data, f, indent=2)
    
    # 2. Key insights summary
    summary = {
        'key_findings': insights['overview'],
        'device_patterns': insights['device_analysis'],
        'metric_analysis': insights['metric_analysis'],
        'design_implications': insights['design_implications'],
    }
    
    with open(COMPLEXITY_ANALYSIS_DIR / "complexity_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)
    
    # 3. Human-readable report
    report_lines = [
        "LCARS VISUAL COMPLEXITY ANALYSIS REPORT",
        "=" * 70,
        f"Analysis Date: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Images Analyzed: {len(analysis_data['results'])}",
        "",
        "EXECUTIVE SUMMARY",
        "-" * 70,
        f"Visual complexity quantified across {len(analysis_data['results'])} LCARS screens.",
        "Provides empirical measurement of interface information density and cognitive load.",
        "",
        "OVERALL COMPLEXITY DISTRIBUTION",
        "-" * 70,
        f"Average Complexity Score: {insights['overview']['overall_average_complexity']:.1f}/100",
        f"Range: {insights['overview']['complexity_range']}",
        "",
        "COMPLEXITY CATEGORIES",
        "-" * 70,
    ]
    
    for category, percentage in insights['overview']['complexity_distribution'].items():
        report_lines.append(f"{category.upper():15} {percentage:6.2f}%")
    
    report_lines.extend([
        "",
        "DEVICE-SPECIFIC COMPLEXITY PATTERNS",
        "-" * 70,
    ])
    
    for device, patterns in insights['device_analysis'].items():
        report_lines.append(f"{device.upper():15}")
        report_lines.append(f"  Average: {patterns['average_complexity']:.1f}/100 ({patterns['category']})")
        report_lines.append(f"  Samples: {patterns['sample_size']} interfaces")
        report_lines.append(f"  Consistency: {patterns['consistency']}")
        report_lines.append("")
    
    report_lines.extend([
        "METRIC CONTRIBUTIONS TO COMPLEXITY",
        "-" * 70,
    ])
    
    for metric, avg_value in insights['metric_analysis']['average_metrics'].items():
        report_lines.append(f"{metric.replace('_', ' ').title():20} {avg_value:6.2f}/100")
    
    report_lines.extend([
        "",
        "DESIGN IMPLICATIONS",
        "-" * 70,
    ])
    
    for category, implication in insights['design_implications'].items():
        report_lines.append(f"{category.replace('_', ' ').title()}:")
        report_lines.append(f"  {implication}")
        report_lines.append("")
    
    report_lines.extend([
        "PHASE 0.2 IMPLICATIONS",
        "-" * 70,
        "1. COGNITIVE LOAD QUANTIFIED:",
        "   • Interface complexity now measurable",
        "   • Information density can be optimized",
        "   • User expertise requirements estimable",
        "",
        "2. OPTICAL SIMULATION ENHANCEMENT:",
        "   • Complexity scores inform refraction models",
        "   • Attention distribution affected by complexity",
        "   • Interface quality includes complexity balance",
        "",
        "3. INTERFACE DESIGN VALIDATION:",
        "   • Target complexity levels for different users",
        "   • Balance visual richness with usability",
        "   • Device-appropriate complexity guidelines",
        "",
        "FILES GENERATED",
        "-" * 70,
        "1. complexity_analysis_full.json - Complete analysis data",
        "2. complexity_summary.json - Key findings and patterns",
        "3. This report - Human-readable summary",
        "",
        "LOCATION: vault/Source material/external/complexity_analysis/",
    ])
    
    with open(COMPLEXITY_ANALYSIS_DIR / "complexity_analysis_report.txt", 'w') as f:
        f.write("\n".join(report_lines))
    
    print(f"\n✅ Results saved to: {COMPLEXITY_ANALYSIS_DIR}/")
    print(f"   • complexity_analysis_full.json - Complete data")
    print(f"   • complexity_summary.json - Key patterns")
    print(f"   • complexity_analysis_report.txt - Summary report")
    
    # Print quick summary
    print("\n" + "=" * 70)
    print("COMPLEXITY ANALYSIS COMPLETE")
    print("=" * 70)
    
    print(f"\nKey Findings:")
    print(f"  • Images analyzed: {len(analysis_data['results'])}")
    print(f"  • Average complexity: {insights['overview']['overall_average_complexity']:.1f}/100")
    print(f"  • Complexity distribution: {insights['overview']['complexity_distribution']}")
    
    print(f"\nDevice Complexity Averages:")
    for device, patterns in insights['device_analysis'].items():
        print(f"  {device}: {patterns['average_complexity']:.1f}/100 ({patterns['category']})")
    
    print(f"\nPhase 0.2 Progress: Complexity analysis framework READY")
    print("(Note: Needs numpy and math modules for full functionality)")

if __name__ == "__main__":
    main()