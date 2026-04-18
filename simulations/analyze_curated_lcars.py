#!/usr/bin/env python3
"""
Analyze curated LCARS screens from lcars_curated directory.

Organized by device type:
- consoles/ (bridge consoles, operations panels)
- others/ (tricorders, handheld devices, medical equipment)
- etc.
"""
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set
import json
from dataclasses import dataclass, asdict
from datetime import datetime
import statistics
from collections import defaultdict

# Configuration
CURATED_DIR = Path("../vault/Source material/external/lcars_curated")
OUTPUT_DIR = Path("../vault/Source material/external/lcars_analysis_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Device categories based on directory structure
DEVICE_CATEGORIES = {
    'consoles': ['bridge', 'operations', 'tactical', 'helm', 'engineering', 'science'],
    'others': ['tricorder', 'medical', 'handheld', 'scanner', 'padd'],
    'screens': ['display', 'monitor', 'panel', 'terminal'],
}

# Function categories based on filename analysis
FUNCTION_KEYWORDS = {
    'tactical': ['tactical', 'combat', 'weapon', 'security', 'shield', 'photon'],
    'medical': ['medical', 'health', 'doctor', 'sickbay', 'virus', 'dna', 'radiation'],
    'science': ['science', 'sensor', 'scan', 'research', 'analysis', 'dna', 'botanical'],
    'engineering': ['engineering', 'warp', 'core', 'power', 'system', 'circuit', 'relay'],
    'navigation': ['navigation', 'helm', 'pilot', 'course', 'chart', 'conn'],
    'communication': ['communication', 'comm', 'message', 'hail', 'ops'],
    'operations': ['operations', 'ops', 'control', 'panel', 'console'],
}

@dataclass
class LCARSScreenAnalysis:
    """Analysis results for a single LCARS screen"""
    filename: str
    filepath: str
    device_category: str
    subcategory: str
    series: str  # TNG, DS9, VOY, ENT, Films
    functions: List[str]
    resolution: Optional[Tuple[int, int]] = None
    file_size_kb: Optional[float] = None
    color_dominant: Optional[List[str]] = None
    quadrant_usage: Optional[Dict[str, float]] = None
    complexity_score: Optional[float] = None
    has_animation: bool = False
    
    def to_dict(self):
        return asdict(self)


class LCARSCuratedAnalyzer:
    """Analyze curated LCARS screens with device-type organization"""
    
    def __init__(self, curated_dir: Path):
        self.curated_dir = curated_dir
        self.screens: List[LCARSScreenAnalysis] = []
        self.stats: Dict = defaultdict(int)
        
    def discover_screens(self) -> List[Path]:
        """Discover all LCARS screens in curated directory"""
        screens = []
        
        # Supported image formats
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp'}
        
        for ext in image_extensions:
            screens.extend(self.curated_dir.rglob(f"*{ext}"))
            screens.extend(self.curated_dir.rglob(f"*{ext.upper()}"))
        
        print(f"Discovered {len(screens)} LCARS screens")
        return screens
    
    def analyze_filename(self, filename: str) -> Dict[str, str]:
        """Extract information from filename"""
        info = {
            'series': 'Unknown',
            'functions': [],
            'device_type': 'Unknown',
        }
        
        filename_lower = filename.lower()
        
        # Determine series
        if 'tng' in filename_lower or 'next generation' in filename_lower:
            info['series'] = 'TNG'
        elif 'ds9' in filename_lower or 'deep space' in filename_lower:
            info['series'] = 'DS9'
        elif 'voy' in filename_lower or 'voyager' in filename_lower:
            info['series'] = 'VOY'
        elif 'ent' in filename_lower or 'enterprise' in filename_lower:
            info['series'] = 'ENT'
        elif 'nemesis' in filename_lower or 'film' in filename_lower:
            info['series'] = 'Films'
        
        # Determine functions
        for func, keywords in FUNCTION_KEYWORDS.items():
            if any(keyword in filename_lower for keyword in keywords):
                info['functions'].append(func)
        
        # Determine device type from path
        # This will be refined by the directory structure
        
        return info
    
    def determine_device_category(self, filepath: Path) -> Tuple[str, str]:
        """Determine device category from path structure"""
        # Get relative path from curated directory
        rel_path = filepath.relative_to(self.curated_dir)
        path_parts = list(rel_path.parts)
        
        # Remove filename
        if path_parts:
            path_parts = path_parts[:-1]
        
        # Determine category from directory structure
        for part in path_parts:
            part_lower = part.lower()
            
            # Check for device categories
            if 'console' in part_lower or 'panel' in part_lower:
                return 'consoles', part
            elif 'tricorder' in part_lower or 'handheld' in part_lower:
                return 'others', part
            elif 'medical' in part_lower:
                return 'others', 'medical'
            elif 'ops' in part_lower or 'operations' in part_lower:
                return 'consoles', 'operations'
            elif 'helm' in part_lower:
                return 'consoles', 'helm'
            elif 'engineering' in part_lower:
                return 'consoles', 'engineering'
            elif 'science' in part_lower:
                return 'consoles', 'science'
            elif 'tactical' in part_lower:
                return 'consoles', 'tactical'
        
        # Default based on containing directory
        if path_parts:
            return path_parts[0], path_parts[-1] if len(path_parts) > 1 else path_parts[0]
        
        return 'uncategorized', 'unknown'
    
    def analyze_screens(self):
        """Analyze all discovered screens"""
        screens = self.discover_screens()
        
        print(f"\nAnalyzing {len(screens)} LCARS screens...")
        print("=" * 60)
        
        for i, screen_path in enumerate(screens, 1):
            print(f"\n[{i}/{len(screens)}] Analyzing: {screen_path.name}")
            
            try:
                # Extract info from filename
                filename_info = self.analyze_filename(screen_path.name)
                
                # Determine device category from path
                device_category, subcategory = self.determine_device_category(screen_path)
                
                # Check for animation
                has_animation = screen_path.suffix.lower() == '.gif'
                
                # Create analysis object
                analysis = LCARSScreenAnalysis(
                    filename=screen_path.name,
                    filepath=str(screen_path.relative_to(self.curated_dir)),
                    device_category=device_category,
                    subcategory=subcategory,
                    series=filename_info['series'],
                    functions=filename_info['functions'],
                    has_animation=has_animation,
                    file_size_kb=screen_path.stat().st_size / 1024,
                )
                
                self.screens.append(analysis)
                
                # Update statistics
                self.stats['total_screens'] += 1
                self.stats[f'series_{analysis.series}'] += 1
                self.stats[f'category_{analysis.device_category}'] += 1
                self.stats[f'subcategory_{analysis.subcategory}'] += 1
                if analysis.has_animation:
                    self.stats['animated_screens'] += 1
                
                print(f"  Series: {analysis.series}")
                print(f"  Device: {analysis.device_category} > {analysis.subcategory}")
                print(f"  Functions: {', '.join(analysis.functions) if analysis.functions else 'Unknown'}")
                print(f"  Animation: {'Yes' if analysis.has_animation else 'No'}")
                print(f"  Size: {analysis.file_size_kb:.1f} KB")
                
            except Exception as e:
                print(f"  Error analyzing {screen_path.name}: {e}")
        
        print(f"\n{'='*60}")
        print(f"Analysis complete: {len(self.screens)} screens analyzed")
    
    def generate_statistics(self):
        """Generate comprehensive statistics"""
        print("\nGenerating statistics...")
        
        stats = {
            'total_screens': len(self.screens),
            'by_series': defaultdict(int),
            'by_device_category': defaultdict(int),
            'by_subcategory': defaultdict(int),
            'by_function': defaultdict(int),
            'animation_stats': {
                'total_animated': 0,
                'animated_percentage': 0,
            },
            'file_size_stats': {
                'total_size_kb': 0,
                'average_size_kb': 0,
                'size_distribution': defaultdict(int),
            },
        }
        
        # Collect data
        for screen in self.screens:
            stats['by_series'][screen.series] += 1
            stats['by_device_category'][screen.device_category] += 1
            stats['by_subcategory'][screen.subcategory] += 1
            
            for func in screen.functions:
                stats['by_function'][func] += 1
            
            if screen.has_animation:
                stats['animation_stats']['total_animated'] += 1
            
            if screen.file_size_kb:
                stats['file_size_stats']['total_size_kb'] += screen.file_size_kb
                
                # Categorize by size
                if screen.file_size_kb < 100:
                    stats['file_size_stats']['size_distribution']['<100KB'] += 1
                elif screen.file_size_kb < 500:
                    stats['file_size_stats']['size_distribution']['100-500KB'] += 1
                elif screen.file_size_kb < 1000:
                    stats['file_size_stats']['size_distribution']['500KB-1MB'] += 1
                else:
                    stats['file_size_stats']['size_distribution']['>1MB'] += 1
        
        # Calculate percentages
        if stats['total_screens'] > 0:
            stats['animation_stats']['animated_percentage'] = (
                stats['animation_stats']['total_animated'] / stats['total_screens'] * 100
            )
            stats['file_size_stats']['average_size_kb'] = (
                stats['file_size_stats']['total_size_kb'] / stats['total_screens']
            )
        
        # Convert defaultdicts to regular dicts for JSON serialization
        for key in ['by_series', 'by_device_category', 'by_subcategory', 'by_function', 'size_distribution']:
            if key in stats:
                stats[key] = dict(stats[key])
        
        # Save statistics
        stats_file = OUTPUT_DIR / "curated_screen_statistics.json"
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"Statistics saved to: {stats_file}")
        
        # Print summary
        self._print_statistics_summary(stats)
        
        return stats
    
    def _print_statistics_summary(self, stats: Dict):
        """Print human-readable statistics summary"""
        print(f"\n{'='*60}")
        print("CURATED LCARS SCREENS - STATISTICS SUMMARY")
        print(f"{'='*60}")
        
        print(f"\nTotal screens analyzed: {stats['total_screens']}")
        
        print(f"\nBy Series:")
        for series, count in sorted(stats['by_series'].items(), key=lambda x: x[1], reverse=True):
            percentage = count / stats['total_screens'] * 100
            print(f"  {series}: {count} ({percentage:.1f}%)")
        
        print(f"\nBy Device Category:")
        for category, count in sorted(stats['by_device_category'].items(), key=lambda x: x[1], reverse=True):
            percentage = count / stats['total_screens'] * 100
            print(f"  {category}: {count} ({percentage:.1f}%)")
        
        print(f"\nTop Functions:")
        for func, count in sorted(stats['by_function'].items(), key=lambda x: x[1], reverse=True)[:10]:
            percentage = count / stats['total_screens'] * 100
            print(f"  {func}: {count} ({percentage:.1f}%)")
        
        print(f"\nAnimation:")
        print(f"  Animated screens: {stats['animation_stats']['total_animated']}")
        print(f"  Percentage: {stats['animation_stats']['animated_percentage']:.1f}%")
        
        print(f"\nFile Sizes:")
        print(f"  Total size: {stats['file_size_stats']['total_size_kb']/1024:.1f} MB")
        print(f"  Average size: {stats['file_size_stats']['average_size_kb']:.1f} KB")
        
        for size_range, count in stats['file_size_stats']['size_distribution'].items():
            percentage = count / stats['total_screens'] * 100
            print(f"  {size_range}: {count} ({percentage:.1f}%)")
    
    def generate_pattern_analysis(self):
        """Generate pattern analysis from curated screens"""
        print(f"\n{'='*60}")
        print("PATTERN ANALYSIS")
        print(f"{'='*60}")
        
        patterns = {
            'device_function_mapping': self._analyze_device_function_mapping(),
            'series_evolution': self._analyze_series_evolution(),
            'functional_clusters': self._analyze_functional_clusters(),
            'animation_usage': self._analyze_animation_usage(),
        }
        
        # Save patterns
        patterns_file = OUTPUT_DIR / "curated_patterns.json"
        with open(patterns_file, 'w') as f:
            json.dump(patterns, f, indent=2)
        
        print(f"Pattern analysis saved to: {patterns_file}")
        
        # Print pattern insights
        self._print_pattern_insights(patterns)
        
        return patterns
    
    def _analyze_device_function_mapping(self) -> Dict[str, List[str]]:
        """Analyze which functions are associated with which devices"""
        mapping = defaultdict(set)
        
        for screen in self.screens:
            for func in screen.functions:
                mapping[screen.device_category].add(func)
        
        # Convert sets to lists for JSON serialization
        return {device: list(funcs) for device, funcs in mapping.items()}
    
    def _analyze_series_evolution(self) -> Dict[str, Dict[str, int]]:
        """Analyze how LCARS evolved across series"""
        evolution = defaultdict(lambda: defaultdict(int))
        
        for screen in self.screens:
            for func in screen.functions:
                evolution[screen.series][func] += 1
            evolution[screen.series]['total'] += 1
        
        return dict(evolution)
    
    def _analyze_functional_clusters(self) -> Dict[str, List[str]]:
        """Analyze which functions frequently appear together"""
        clusters = defaultdict(int)
        
        for screen in self.screens:
            if len(screen.functions) >= 2:
                # Sort functions to create consistent cluster key
                cluster_key = ','.join(sorted(screen.functions))
                clusters[cluster_key] += 1
        
        # Get top clusters
        top_clusters = sorted(clusters.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'top_clusters': [
                {'functions': key.split(','), 'count': count}
                for key, count in top_clusters
            ],
            'single_function_screens': sum(1 for s in self.screens if len(s.functions) == 1),
            'multi_function_screens': sum(1 for s in self.screens if len(s.functions) >= 2),
        }
    
    def _analyze_animation_usage(self) -> Dict[str, any]:
        """Analyze where animation is used"""
        animated_by_device = defaultdict(int)
        animated_by_function = defaultdict(int)
        
        for screen in self.screens:
            if screen.has_animation:
                animated_by_device[screen.device_category] += 1
                for func in screen.functions:
                    animated_by_function[func] += 1
        
        return {
            'animated_by_device': dict(animated_by_device),
            'animated_by_function': dict(animated_by_function),
            'total_animated': sum(animated_by_device.values()),
        }
    
    def _print_pattern_insights(self, patterns: Dict):
        """Print insights from pattern analysis"""
        print("\nPattern Insights:")
        print("-" * 40)
        
        # Device-Function Mapping
        print("\n1. Device-Function Mapping:")
        for device, functions in patterns['device_function_mapping'].items():
            print(f"   {device}: {', '.join(functions)}")
        
        # Series Evolution
        print("\n2. Series Evolution:")
        for series, func_counts in patterns['series_evolution'].items():
            if series != 'Unknown':
                total = func_counts.get('total', 0)
                if total > 0:
                    top_funcs = sorted(
                        [(f, c) for f, c in func_counts.items() if f != 'total'],
                        key=lambda x: x[1],
                        reverse=True
                    )[:3]
                    func_str = ', '.join([f"{f}({c})" for f, c in top_funcs])
                    print(f"   {series}: {total} screens, top: {func_str}")
        
        # Functional Clusters
        print("\n3. Functional Clusters:")
        clusters = patterns['functional_clusters']['top_clusters']
        for cluster in clusters[:5]:
            print(f"   {', '.join(cluster['functions'])}: {cluster['count']} screens")
        
        print(f"   Single-function screens: {patterns['functional_clusters']['single_function_screens']}")
        print(f"   Multi-function screens: {patterns['functional_clusters']['multi_function_screens']}")
        
        # Animation Usage
        print("\n4. Animation Usage:")
        anim_stats = patterns['animation_usage']
        print(f"   Total animated: {anim_stats['total_animated']}")
        
        print("   By device category:")
        for device, count in anim_stats['animated_by_device'].items():
            print(f"     {device}: {count}")
    
    def generate_recommendations(self):
        """Generate recommendations based on analysis"""
        print(f"\n{'='*60}")
        print("RECOMMENDATIONS FOR PHASE 0.2")
        print(f"{'='*60}")
        
        recommendations = [
            "1. Focus on console analysis - most screens are bridge/operations consoles",
            "2. Prioritize TNG screens - they form the largest dataset",
            "3. Analyze animated GIFs for timing patterns - we have animated examples",
            "4. Create device-specific pattern libraries for consoles vs handhelds",
            "5. Validate quadrant allocation separately for different device types",
            "6. Extract color schemes from high-quality console screenshots",
            "7. Document functional co-occurrence patterns (e.g., tactical+security)",
            "8. Compare TNG vs DS9 vs VOY for interface evolution",
            "9. Create reference library of console layouts by function",
            "10. Use animated screens for emergency protocol analysis",
        ]
        
        # Save recommendations
        rec_file = OUTPUT_DIR / "analysis_recommendations.txt"
        with open(rec_file, 'w') as f:
            f.write("\n".join(recommendations))
        
        print("\nTop Recommendations:")
        for i, rec in enumerate(recommendations[:5], 1):
            print(f"  {rec}")
        
        print(f"\nFull recommendations saved to: {rec_file}")
        
        return recommendations
    
    def export_analysis_data(self):
        """Export analysis data for use in other scripts"""
        print(f"\n{'='*60}")
        print("EXPORTING ANALYSIS DATA")
        print(f"{'='*60}")
        
        # Export screen database
        screen_data = [screen.to_dict() for screen in self.screens]
        
        screen_db_file = OUTPUT_DIR / "screens_database.json"
        with open(screen_db_file, 'w') as f:
            json.dump(screen_data, f, indent=2)
        
        print(f"Screens database exported: {screen_db_file}")
        print(f"  Contains {len(screen_data)} screens")
        
        # Create sample sets for different analyses
        sample_sets = {
            'console_screens': [s for s in screen_data if s['device_category'] == 'consoles'],
            'animated_screens': [s for s in screen_data if s['has_animation']],
            'tng_screens': [s for s in screen_data if s['series'] == 'TNG'],
            'medical_screens': [s for s in screen_data if 'medical' in s['functions']],
            'tactical_screens': [s for s in screen_data if 'tactical' in s['functions']],
        }
        
        for set_name, screens in sample_sets.items():
            if screens:
                sample_file = OUTPUT_DIR / f"sample_{set_name}.json"
                with open(sample_file, 'w') as f:
                    json.dump(screens, f, indent=2)
                print(f"  Sample set '{set_name}': {len(screens)} screens")
        
        return screen_data
    
    def run_complete_analysis(self):
        """Run complete analysis pipeline"""
        print("LCARS Curated Analysis Pipeline")
        print("=" * 60)
        print(f"Curated directory: {self.curated_dir}")
        print(f"Output directory: {OUTPUT_DIR}")
        print("=" * 60)
        
        # 1. Analyze screens
        self.analyze_screens()
        
        # 2. Generate statistics
        stats = self.generate_statistics()
        
        # 3. Pattern analysis
        patterns = self.generate_pattern_analysis()
        
        # 4. Recommendations
        recommendations = self.generate_recommendations()
        
        # 5. Export data
        screen_data = self.export_analysis_data()
        
        print(f"\n{'='*60}")
        print("ANALYSIS COMPLETE")
        print(f"{'='*60}")
        
        print(f"\nSummary:")
        print(f"  • Analyzed {len(self.screens)} curated LCARS screens")
        print(f"  • Generated {len(patterns)} pattern categories")
        print(f"  • Created {len(recommendations)} recommendations")
        print(f"  • All data saved to: {OUTPUT_DIR}")
        
        return {
            'screens': self.screens,
            'statistics': stats,
            'patterns': patterns,
            'recommendations': recommendations,
            'screen_data': screen_data,
        }


def main():
    """Main function"""
    analyzer = LCARSCuratedAnalyzer(CURATED_DIR)
    results = analyzer.run_complete_analysis()
    
    print(f"\n{'='*60}")
    print("NEXT STEPS FOR PHASE 0.2")
    print(f"{'='*60}")
    
    print("\nImmediate actions:")
    print("1. Review the analysis results in the output directory")
    print("2. Use the screens database for pattern validation")
    print("3. Focus on console screens for quadrant allocation analysis")
    print("4. Analyze animated GIFs for timing patterns")
    
    print("\nLong-term:")
    print("1. Integrate findings with LCARS Pattern Library")
    print("2. Update optical simulation with empirical data")
    print("3. Validate emergency protocols against animated sequences")
    print("4. Create device-specific interface guidelines")


if __name__ == "__main__":
    main()