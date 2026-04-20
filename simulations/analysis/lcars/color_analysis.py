#!/usr/bin/env python3
"""
Consolidated LCARS color analysis tool for Phase 0.2.
Combines functionality from:
- analyze_colors_now.py (immediate analysis)
- final_color_analysis.py (safe analysis with error handling)
- simple_color_analysis.py (basic analysis)
- fixed_color_analysis.py (corrected/fixed analysis)

Features:
- Safe image handling with error recovery
- Comprehensive color extraction and categorization
- Multiple output formats (JSON, CSV, text)
- Batch processing of curated LCARS images
- Color clustering and pattern detection
"""
import json
import csv
import sys
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image
import colorsys
import time
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any

class LcarsColorAnalyzer:
    """Consolidated LCARS color analysis tool"""
    
    def __init__(self, curated_dir: Path = None, output_base: Path = None):
        # Compute default paths relative to this script
        script_dir = Path(__file__).parent
        vault_root = script_dir.parent.parent.parent / "vault"
        
        self.curated_dir = curated_dir or vault_root / "materials" / "external" / "lcars_curated"
        self.output_base = output_base or vault_root / "Research" / "Analysis" / "Color" / "color_analysis_results"
        self.output_base.mkdir(parents=True, exist_ok=True)
        
    def analyze_image_safe(self, img_path: Path) -> Optional[Dict]:
        """Safe image analysis with comprehensive error handling"""
        try:
            # Skip hidden/system files
            if img_path.name.startswith('._') or img_path.name.startswith('~'):
                return None
            
            with Image.open(img_path) as img:
                # Skip very small images
                if img.size[0] < 20 or img.size[1] < 20:
                    return None
                
                # Convert to RGB (ensure consistency)
                rgb_img = img.convert('RGB')
                
                # Smart resizing based on image size
                width, height = rgb_img.size
                if width < 100 or height < 100:
                    # For small images, don't resize too much
                    resize_w = max(50, width)
                    resize_h = max(50, height)
                    small_img = rgb_img.resize((resize_w, resize_h))
                else:
                    # For larger images, resize to manageable size
                    small_img = rgb_img.resize((100, 100))
                
                # Get colors with appropriate maxcolors
                max_colors = min(256, small_img.size[0] * small_img.size[1])
                colors = small_img.getcolors(maxcolors=max_colors)
                
                if not colors:
                    return None
                
                # Sort by frequency
                colors.sort(key=lambda x: x[0], reverse=True)
                
                # Analyze colors
                total_pixels = sum(c[0] for c in colors)
                analysis = {
                    'filename': img_path.name,
                    'path': str(img_path),
                    'original_size': {'width': width, 'height': height},
                    'analysis_size': {'width': small_img.size[0], 'height': small_img.size[1]},
                    'total_pixels': total_pixels,
                    'unique_colors': len(colors),
                    'top_colors': [],
                    'color_categories': defaultdict(int),
                    'dominant_hues': []
                }
                
                # Process top colors (up to 5)
                for count, (r, g, b) in colors[:5]:
                    percentage = (count / total_pixels) * 100
                    hex_color = f"#{r:02x}{g:02x}{b:02x}"
                    
                    # Convert to HSV for categorization
                    r_norm, g_norm, b_norm = r/255.0, g/255.0, b/255.0
                    h, s, v = colorsys.rgb_to_hsv(r_norm, g_norm, b_norm)
                    hue_deg = h * 360
                    
                    # Categorize color
                    color_category = self.categorize_color(hue_deg, s, v)
                    
                    color_info = {
                        'rgb': (r, g, b),
                        'hex': hex_color,
                        'count': count,
                        'percentage': round(percentage, 2),
                        'hsv': {
                            'hue': round(hue_deg, 1),
                            'saturation': round(s * 100, 1),
                            'value': round(v * 100, 1)
                        },
                        'category': color_category
                    }
                    
                    analysis['top_colors'].append(color_info)
                    analysis['color_categories'][color_category] += count
                    
                    # Track dominant hues (if saturated enough)
                    if s > 0.3 and v > 0.1:
                        analysis['dominant_hues'].append(hue_deg)
                
                # Calculate category percentages
                for category in analysis['color_categories']:
                    count = analysis['color_categories'][category]
                    analysis['color_categories'][category] = {
                        'count': count,
                        'percentage': round((count / total_pixels) * 100, 2)
                    }
                
                return analysis
                
        except Exception as e:
            print(f"  ⚠️ Error analyzing {img_path.name}: {e}")
            return None
    
    def categorize_color(self, hue: float, saturation: float, value: float) -> str:
        """Categorize color based on HSV values"""
        # Check for grayscale
        if saturation < 0.1:
            if value < 0.2:
                return 'black'
            elif value > 0.8:
                return 'white'
            else:
                return 'gray'
        
        # Color categories based on hue
        if (hue >= 0 and hue < 15) or hue >= 345:
            return 'red'
        elif hue >= 15 and hue < 45:
            return 'orange'
        elif hue >= 45 and hue < 75:
            return 'yellow'
        elif hue >= 75 and hue < 165:
            return 'green'
        elif hue >= 165 and hue < 195:
            return 'cyan'
        elif hue >= 195 and hue < 255:
            return 'blue'
        elif hue >= 255 and hue < 285:
            return 'purple'
        elif hue >= 285 and hue < 315:
            return 'magenta'
        elif hue >= 315 and hue < 345:
            return 'pink'
        else:
            return 'other'
    
    def analyze_batch(self, image_pattern: str = "*.png") -> Dict:
        """Analyze a batch of images"""
        print("=" * 80)
        print("LCARS COLOR ANALYSIS - BATCH PROCESSING")
        print(f"Source directory: {self.curated_dir}")
        print(f"Output directory: {self.output_base}")
        print("=" * 80)
        
        # Find all matching images
        image_files = list(self.curated_dir.rglob(image_pattern))
        print(f"Found {len(image_files)} image files")
        
        if not image_files:
            print("❌ No image files found")
            return {}
        
        # Analyze each image
        results = []
        successful = 0
        failed = 0
        skipped = 0
        
        start_time = time.time()
        
        for i, img_path in enumerate(image_files):
            print(f"\r  Processing {i+1}/{len(image_files)}: {img_path.name}", end="")
            
            # Skip macOS resource forks
            if img_path.name.startswith('._'):
                skipped += 1
                continue
            
            analysis = self.analyze_image_safe(img_path)
            
            if analysis:
                results.append(analysis)
                successful += 1
            else:
                failed += 1
        
        elapsed = time.time() - start_time
        print(f"\n\n✅ Analysis complete: {successful} successful, {failed} failed, {skipped} skipped")
        print(f"⏱️  Time: {elapsed:.2f}s ({elapsed/len(image_files):.3f}s per image)")
        
        # Generate summary statistics
        summary = self.generate_summary(results)
        
        # Save results
        output_files = self.save_results(results, summary)
        
        return {
            'results': results,
            'summary': summary,
            'output_files': output_files,
            'stats': {
                'total': len(image_files),
                'successful': successful,
                'failed': failed,
                'skipped': skipped,
                'elapsed_time': elapsed
            }
        }
    
    def generate_summary(self, results: List[Dict]) -> Dict:
        """Generate summary statistics from analysis results"""
        if not results:
            return {}
        
        summary = {
            'total_images': len(results),
            'color_frequencies': defaultdict(int),
            'category_frequencies': defaultdict(int),
            'average_colors_per_image': 0,
            'most_common_colors': [],
            'timestamp': datetime.now().isoformat()
        }
        
        total_colors = 0
        
        for result in results:
            total_colors += result['unique_colors']
            
            # Count color frequencies
            for color_info in result['top_colors']:
                hex_color = color_info['hex']
                summary['color_frequencies'][hex_color] += 1
            
            # Count category frequencies
            for category, data in result['color_categories'].items():
                summary['category_frequencies'][category] += 1
        
        summary['average_colors_per_image'] = total_colors / len(results)
        
        # Find most common colors
        sorted_colors = sorted(
            summary['color_frequencies'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        summary['most_common_colors'] = sorted_colors[:10]
        
        return summary
    
    def save_results(self, results: List[Dict], summary: Dict) -> Dict:
        """Save analysis results in multiple formats"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = self.output_base / f"analysis_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = {}
        
        # Save detailed results as JSON
        detailed_path = output_dir / "detailed_results.json"
        with open(detailed_path, 'w') as f:
            json.dump({
                'metadata': {
                    'timestamp': timestamp,
                    'total_images': len(results),
                    'analysis_date': datetime.now().isoformat()
                },
                'results': results,
                'summary': summary
            }, f, indent=2)
        output_files['detailed_json'] = detailed_path
        
        # Save summary as JSON
        summary_path = output_dir / "summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        output_files['summary_json'] = summary_path
        
        # Save as CSV for spreadsheet analysis
        csv_path = output_dir / "color_data.csv"
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            # Write header
            writer.writerow([
                'filename', 'width', 'height', 'total_pixels', 'unique_colors',
                'top_color_hex', 'top_color_percentage', 'top_color_category',
                'dominant_hue', 'analysis_timestamp'
            ])
            
            # Write data
            for result in results:
                top_color = result['top_colors'][0] if result['top_colors'] else {}
                dominant_hue = result['dominant_hues'][0] if result['dominant_hues'] else ''
                
                writer.writerow([
                    result['filename'],
                    result['original_size']['width'],
                    result['original_size']['height'],
                    result['total_pixels'],
                    result['unique_colors'],
                    top_color.get('hex', ''),
                    top_color.get('percentage', ''),
                    top_color.get('category', ''),
                    dominant_hue,
                    timestamp
                ])
        output_files['csv'] = csv_path
        
        # Save a readable text report
        report_path = output_dir / "analysis_report.txt"
        with open(report_path, 'w') as f:
            f.write("LCARS COLOR ANALYSIS REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Analysis date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total images analyzed: {len(results)}\n\n")
            
            f.write("SUMMARY STATISTICS:\n")
            f.write("-" * 40 + "\n")
            f.write(f"Average unique colors per image: {summary.get('average_colors_per_image', 0):.1f}\n\n")
            
            f.write("COLOR CATEGORY DISTRIBUTION:\n")
            f.write("-" * 40 + "\n")
            for category, count in sorted(summary.get('category_frequencies', {}).items()):
                f.write(f"{category:12s}: {count:4d} images\n")
            
            f.write("\nMOST COMMON COLORS:\n")
            f.write("-" * 40 + "\n")
            for hex_color, count in summary.get('most_common_colors', [])[:5]:
                f.write(f"{hex_color}: {count} images\n")
        
        output_files['report'] = report_path
        
        print(f"\n📊 Results saved to: {output_dir}")
        for file_type, path in output_files.items():
            print(f"  {file_type}: {path.name}")
        
        return output_files

def main():
    """Main execution function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Consolidated LCARS color analysis tool")
    parser.add_argument("--curated-dir", help="Path to curated LCARS images directory")
    parser.add_argument("--output-dir", help="Output directory for analysis results")
    parser.add_argument("--pattern", default="*.png", help="Image file pattern (default: *.png)")
    parser.add_argument("--single", help="Analyze a single image file")
    
    args = parser.parse_args()
    
    analyzer = LcarsColorAnalyzer(
        curated_dir=Path(args.curated_dir) if args.curated_dir else None,
        output_base=Path(args.output_dir) if args.output_dir else None
    )
    
    if args.single:
        # Single image analysis
        img_path = Path(args.single)
        result = analyzer.analyze_image_safe(img_path)
        if result:
            print("\n📊 Single Image Analysis:")
            print(json.dumps(result, indent=2))
        else:
            print(f"❌ Could not analyze {img_path}")
    else:
        # Batch analysis
        analyzer.analyze_batch(args.pattern)

if __name__ == "__main__":
    main()