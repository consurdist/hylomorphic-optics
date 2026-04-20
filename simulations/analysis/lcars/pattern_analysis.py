#!/usr/bin/env python3
"""
Consolidated LCARS pattern analysis tool.
Combines functionality from:
- analyze_lcars_screens.py (screen analysis)
- analyze_lcars_quadrants.py (quadrant analysis)
- analyze_lcars_complexity.py (complexity analysis)
- analyze_science_medical_patterns.py (functional patterns)
- analyze_curated_lcars.py (curated analysis)

Features:
- Screen metadata extraction and categorization
- Quadrant distribution analysis
- Complexity scoring and pattern detection
- Functional area identification
- Batch processing of curated screens
"""
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from enum import Enum
from PIL import Image
import numpy as np
from datetime import datetime

class ScreenFunction(Enum):
    """LCARS screen functional categories"""
    SCIENCE = "science"
    MEDICAL = "medical"
    ENGINEERING = "engineering"
    TACTICAL = "tactical"
    OPERATIONS = "operations"
    NAVIGATION = "navigation"
    COMMUNICATION = "communication"
    UNKNOWN = "unknown"

@dataclass
class ScreenAnalysis:
    """Comprehensive screen analysis results"""
    filename: str
    path: str
    source: str  # TNG, DS9, VOY, ENT, Films
    episode: Optional[str] = None
    function: Optional[str] = None
    quadrant_distribution: Optional[Dict[str, float]] = None
    complexity_score: Optional[float] = None
    color_palette: Optional[List[str]] = None
    element_count: Optional[int] = None
    animation_present: Optional[bool] = None
    timestamp: Optional[str] = None

class LcarsPatternAnalyzer:
    """Consolidated LCARS pattern analysis tool"""
    
    def __init__(self, curated_dir: Path = None, output_base: Path = None):
        # Compute default paths relative to this script
        script_dir = Path(__file__).parent
        vault_root = script_dir.parent.parent.parent / "vault"
        
        self.curated_dir = curated_dir or vault_root / "materials" / "external" / "lcars_curated"
        self.output_base = output_base or vault_root / "Research" / "Analysis" / "LCARS" / "pattern_analysis_results"
        self.output_base.mkdir(parents=True, exist_ok=True)
        
        # Precompiled regex patterns for filename parsing
        self.source_patterns = {
            'TNG': re.compile(r'(TNG|tng|next.*gen)', re.IGNORECASE),
            'DS9': re.compile(r'(DS9|ds9|deep.*space.*nine)', re.IGNORECASE),
            'VOY': re.compile(r'(VOY|voy|voyager)', re.IGNORECASE),
            'ENT': re.compile(r'(ENT|ent|enterprise)', re.IGNORECASE),
            'Films': re.compile(r'(film|movie|motion)', re.IGNORECASE)
        }
        
        self.function_patterns = {
            ScreenFunction.SCIENCE: re.compile(r'(sci|research|lab|analy)', re.IGNORECASE),
            ScreenFunction.MEDICAL: re.compile(r'(med|doc|sick|health|bio)', re.IGNORECASE),
            ScreenFunction.ENGINEERING: re.compile(r'(eng|warp|power|engineer|maint)', re.IGNORECASE),
            ScreenFunction.TACTICAL: re.compile(r'(tac|weap|secur|defense|phaser)', re.IGNORECASE),
            ScreenFunction.OPERATIONS: re.compile(r'(ops|control|bridge|helm)', re.IGNORECASE),
            ScreenFunction.NAVIGATION: re.compile(r'(nav|course|pilot|steering)', re.IGNORECASE),
            ScreenFunction.COMMUNICATION: re.compile(r'(comms?|talk|transmit|signal)', re.IGNORECASE)
        }
    
    def analyze_screen_metadata(self, filename: str) -> Dict:
        """Extract metadata from filename and path patterns"""
        metadata = {
            'source': 'Unknown',
            'episode': None,
            'function': ScreenFunction.UNKNOWN.value,
            'confidence': 0.0
        }
        
        # Determine source
        for source_name, pattern in self.source_patterns.items():
            if pattern.search(filename):
                metadata['source'] = source_name
                metadata['confidence'] += 0.3
                break
        
        # Determine function
        best_match = ScreenFunction.UNKNOWN
        best_score = 0
        
        for func, pattern in self.function_patterns.items():
            match = pattern.search(filename)
            if match:
                # Score based on match position and length
                score = len(match.group()) / len(filename)
                if score > best_score:
                    best_score = score
                    best_match = func
        
        if best_match != ScreenFunction.UNKNOWN:
            metadata['function'] = best_match.value
            metadata['confidence'] += 0.4
        
        # Try to extract episode information
        episode_match = re.search(r'S?(\d{1,2})[Ex](\d{1,2})', filename, re.IGNORECASE)
        if episode_match:
            season = episode_match.group(1)
            episode = episode_match.group(2)
            metadata['episode'] = f"S{season}E{episode}"
            metadata['confidence'] += 0.3
        
        # Round confidence
        metadata['confidence'] = round(min(metadata['confidence'], 1.0), 2)
        
        return metadata
    
    def analyze_quadrant_distribution(self, img_path: Path) -> Optional[Dict[str, float]]:
        """
        Analyze content distribution across screen quadrants.
        
        Quadrants:
        - TL (Top-left): Status, alerts, primary controls
        - TR (Top-right): Secondary controls, information displays  
        - BL (Bottom-left): Data input, forms, navigation
        - BR (Bottom-right): Action buttons, confirmation areas
        """
        try:
            with Image.open(img_path) as img:
                # Convert to grayscale for content detection
                gray_img = img.convert('L')
                arr = np.array(gray_img)
                
                # Threshold to identify content areas
                # Assuming content is darker than background (LCARS typically dark)
                threshold = np.percentile(arr, 30)
                content_mask = arr < threshold
                
                if not np.any(content_mask):
                    return None
                
                height, width = arr.shape
                quadrant_pixels = {
                    'TL': 0, 'TR': 0, 'BL': 0, 'BR': 0
                }
                
                # Count content pixels in each quadrant
                for y in range(height):
                    for x in range(width):
                        if content_mask[y, x]:
                            if y < height // 2:
                                # Top half
                                if x < width // 2:
                                    quadrant_pixels['TL'] += 1
                                else:
                                    quadrant_pixels['TR'] += 1
                            else:
                                # Bottom half
                                if x < width // 2:
                                    quadrant_pixels['BL'] += 1
                                else:
                                    quadrant_pixels['BR'] += 1
                
                # Calculate percentages
                total_content = sum(quadrant_pixels.values())
                if total_content == 0:
                    return None
                
                distribution = {
                    quadrant: round(count / total_content * 100, 1)
                    for quadrant, count in quadrant_pixels.items()
                }
                
                return distribution
                
        except Exception as e:
            print(f"  ⚠️ Quadrant analysis failed for {img_path.name}: {e}")
            return None
    
    def analyze_complexity(self, img_path: Path) -> Optional[float]:
        """
        Calculate a complexity score for the screen.
        Higher scores indicate more complex/detailed interfaces.
        """
        try:
            with Image.open(img_path) as img:
                # Convert to grayscale
                gray_img = img.convert('L')
                arr = np.array(gray_img)
                
                # Edge detection using simple gradient
                # Horizontal gradient
                h_grad = np.abs(np.diff(arr, axis=1))
                # Vertical gradient
                v_grad = np.abs(np.diff(arr, axis=0))
                
                # Combine gradients
                if h_grad.size > 0 and v_grad.size > 0:
                    # Pad to same shape
                    h_grad_padded = np.pad(h_grad, ((0, 0), (0, 1)))
                    v_grad_padded = np.pad(v_grad, ((0, 1), (0, 0)))
                    total_grad = h_grad_padded + v_grad_padded
                else:
                    total_grad = np.zeros_like(arr)
                
                # Calculate complexity score
                # Based on gradient magnitude and variation
                if total_grad.size > 0:
                    avg_gradient = np.mean(total_grad)
                    std_gradient = np.std(total_grad)
                    
                    # Normalize by image size
                    height, width = arr.shape
                    size_factor = np.sqrt(height * width) / 100
                    
                    # Combined score
                    complexity = (avg_gradient * std_gradient) / size_factor
                    return round(float(complexity), 3)
                
                return 0.0
                
        except Exception as e:
            print(f"  ⚠️ Complexity analysis failed for {img_path.name}: {e}")
            return None
    
    def analyze_color_palette(self, img_path: Path, max_colors: int = 8) -> Optional[List[str]]:
        """
        Extract dominant colors from the screen.
        Returns list of hex color codes.
        """
        try:
            with Image.open(img_path) as img:
                # Convert to RGB
                rgb_img = img.convert('RGB')
                # Resize for faster processing
                small_img = rgb_img.resize((100, 100))
                
                # Get color frequencies
                colors = small_img.getcolors(maxcolors=256)
                if not colors:
                    return None
                
                # Sort by frequency and get top colors
                colors.sort(key=lambda x: x[0], reverse=True)
                palette = []
                
                for count, (r, g, b) in colors[:max_colors]:
                    hex_color = f"#{r:02x}{g:02x}{b:02x}"
                    palette.append(hex_color)
                
                return palette
                
        except Exception as e:
            print(f"  ⚠️ Color palette analysis failed for {img_path.name}: {e}")
            return None
    
    def detect_animation(self, img_path: Path) -> Optional[bool]:
        """
        Detect if image is likely from an animated sequence.
        Based on filename patterns and visual cues.
        """
        filename = img_path.name.lower()
        
        # Check filename patterns for animation
        animation_patterns = [
            r'animat', r'motion', r'moving', r'active',
            r'sequence', r'frame\d+', r'\d+of\d+'
        ]
        
        for pattern in animation_patterns:
            if re.search(pattern, filename):
                return True
        
        # Check for GIF extension
        if img_path.suffix.lower() == '.gif':
            return True
        
        # Could add visual analysis here for future enhancement
        return False
    
    def analyze_screen(self, img_path: Path) -> Optional[ScreenAnalysis]:
        """Perform comprehensive analysis of a single LCARS screen"""
        try:
            print(f"  Analyzing: {img_path.name}")
            
            # Extract metadata from filename
            metadata = self.analyze_screen_metadata(img_path.name)
            
            # Perform various analyses
            quadrant_dist = self.analyze_quadrant_distribution(img_path)
            complexity = self.analyze_complexity(img_path)
            color_palette = self.analyze_color_palette(img_path)
            animation_present = self.detect_animation(img_path)
            
            # Count elements (simplified - could be enhanced)
            element_count = None
            if quadrant_dist:
                # Estimate element count based on complexity and distribution
                element_count = max(1, int(complexity * 10 if complexity else 5))
            
            # Create analysis result
            analysis = ScreenAnalysis(
                filename=img_path.name,
                path=str(img_path),
                source=metadata['source'],
                episode=metadata['episode'],
                function=metadata['function'],
                quadrant_distribution=quadrant_dist,
                complexity_score=complexity,
                color_palette=color_palette,
                element_count=element_count,
                animation_present=animation_present,
                timestamp=datetime.now().isoformat()
            )
            
            return analysis
            
        except Exception as e:
            print(f"  ❌ Analysis failed for {img_path.name}: {e}")
            return None
    
    def analyze_batch(self, image_pattern: str = "*.png") -> Dict:
        """Analyze a batch of LCARS screens"""
        print("=" * 80)
        print("LCARS PATTERN ANALYSIS - BATCH PROCESSING")
        print(f"Source directory: {self.curated_dir}")
        print(f"Output directory: {self.output_base}")
        print("=" * 80)
        
        # Find all matching images
        image_files = list(self.curated_dir.rglob(image_pattern))
        print(f"Found {len(image_files)} image files")
        
        if not image_files:
            print("❌ No image files found")
            return {}
        
        # Analyze each screen
        results = []
        successful = 0
        failed = 0
        
        start_time = time.time()
        
        for i, img_path in enumerate(image_files):
            analysis = self.analyze_screen(img_path)
            
            if analysis:
                results.append(asdict(analysis))
                successful += 1
            else:
                failed += 1
            
            if (i + 1) % 10 == 0 or (i + 1) == len(image_files):
                print(f"\r  Processed {i+1}/{len(image_files)}: {successful} successful, {failed} failed", end="")
        
        elapsed = time.time() - start_time
        print(f"\n\n✅ Batch analysis complete")
        print(f"⏱️  Time: {elapsed:.2f}s")
        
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
                'elapsed_time': elapsed
            }
        }
    
    def generate_summary(self, results: List[Dict]) -> Dict:
        """Generate summary statistics from analysis results"""
        if not results:
            return {}
        
        summary = {
            'total_screens': len(results),
            'source_distribution': Counter(),
            'function_distribution': Counter(),
            'animation_percentage': 0,
            'average_complexity': 0,
            'common_quadrant_patterns': [],
            'timestamp': datetime.now().isoformat()
        }
        
        total_complexity = 0
        animated_count = 0
        
        for result in results:
            # Source distribution
            if result.get('source'):
                summary['source_distribution'][result['source']] += 1
            
            # Function distribution
            if result.get('function'):
                summary['function_distribution'][result['function']] += 1
            
            # Animation count
            if result.get('animation_present'):
                animated_count += 1
            
            # Complexity
            if result.get('complexity_score'):
                total_complexity += result['complexity_score']
        
        # Calculate percentages
        summary['animation_percentage'] = round(animated_count / len(results) * 100, 1)
        summary['average_complexity'] = round(total_complexity / len(results), 3)
        
        # Analyze quadrant patterns
        quadrant_patterns = Counter()
        for result in results:
            if result.get('quadrant_distribution'):
                # Create a pattern string based on dominant quadrants
                dist = result['quadrant_distribution']
                if dist:
                    dominant = max(dist.items(), key=lambda x: x[1])[0]
                    quadrant_patterns[dominant] += 1
        
        summary['common_quadrant_patterns'] = quadrant_patterns.most_common(5)
        
        return summary
    
    def save_results(self, results: List[Dict], summary: Dict) -> Dict:
        """Save analysis results"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = self.output_base / f"analysis_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = {}
        
        # Save detailed results
        detailed_path = output_dir / "detailed_analysis.json"
        with open(detailed_path, 'w') as f:
            json.dump({
                'metadata': {
                    'timestamp': timestamp,
                    'total_screens': len(results),
                    'analysis_date': datetime.now().isoformat()
                },
                'results': results,
                'summary': summary
            }, f, indent=2)
        output_files['detailed_json'] = detailed_path
        
        # Save summary
        summary_path = output_dir / "summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        output_files['summary_json'] = summary_path
        
        # Save readable report
        report_path = output_dir / "analysis_report.txt"
        with open(report_path, 'w') as f:
            f.write("LCARS PATTERN ANALYSIS REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Analysis date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total screens analyzed: {len(results)}\n\n")
            
            f.write("SOURCE DISTRIBUTION:\n")
            f.write("-" * 40 + "\n")
            for source, count in summary.get('source_distribution', {}).most_common():
                percentage = count / len(results) * 100
                f.write(f"{source:10s}: {count:4d} ({percentage:.1f}%)\n")
            
            f.write("\nFUNCTION DISTRIBUTION:\n")
            f.write("-" * 40 + "\n")
            for func, count in summary.get('function_distribution', {}).most_common():
                percentage = count / len(results) * 100
                f.write(f"{func:12s}: {count:4d} ({percentage:.1f}%)\n")
            
            f.write(f"\nANIMATION: {summary.get('animation_percentage', 0):.1f}% animated\n")
            f.write(f"AVERAGE COMPLEXITY: {summary.get('average_complexity', 0):.3f}\n")
        
        output_files['report'] = report_path
        
        print(f"\n📊 Results saved to: {output_dir}")
        
        return output_files

def main():
    """Main execution function"""
    import argparse
    import time
    
    parser = argparse.ArgumentParser(description="Consolidated LCARS pattern analysis tool")
    parser.add_argument("--curated-dir", help="Path to curated LCARS images directory")
    parser.add_argument("--output-dir", help="Output directory for analysis results")
    parser.add_argument("--pattern", default="*.png", help="Image file pattern (default: *.png)")
    parser.add_argument("--single", help="Analyze a single screen image")
    
    args = parser.parse_args()
    
    analyzer = LcarsPatternAnalyzer(
        curated_dir=Path(args.curated_dir) if args.curated_dir else None,
        output_base=Path(args.output_dir) if args.output_dir else None
    )
    
    if args.single:
        # Single screen analysis
        img_path = Path(args.single)
        analysis = analyzer.analyze_screen(img_path)
        if analysis:
            print("\n📊 Screen Analysis Results:")
            print(json.dumps(asdict(analysis), indent=2))
        else:
            print(f"❌ Could not analyze {img_path}")
    else:
        # Batch analysis
        analyzer.analyze_batch(args.pattern)

if __name__ == "__main__":
    # Need to import time for elapsed timing
    import time
    main()