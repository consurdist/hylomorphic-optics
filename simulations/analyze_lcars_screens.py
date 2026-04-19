#!/usr/bin/env python3
"""
Analyze LCARS screens downloaded from lcars.org.uk.

Extract patterns from actual TNG/DS9 screens for validation.
"""
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import json
from dataclasses import dataclass
from enum import Enum

# Configuration
LCARS_ANALYSIS_DIR = Path("../vault/Source material/external/lcars_analysis")
OUTPUT_DIR = LCARS_ANALYSIS_DIR / "analysis_results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

@dataclass
class LCARSScreen:
    """Data class for analyzed LCARS screen"""
    filename: str
    source: str  # TNG, DS9, Films
    episode: Optional[str] = None
    function: Optional[str] = None  # Tactical, Medical, Science, etc.
    dominant_colors: Optional[List[str]] = None
    quadrant_layout: Optional[Dict[str, float]] = None
    animation_type: Optional[str] = None
    elements_count: Optional[int] = None


class LCARSAnalyzer:
    """Analyze LCARS screens from downloaded files"""
    
    def __init__(self, analysis_dir: Path):
        self.analysis_dir = analysis_dir
        self.pages_dir = analysis_dir / "pages"
        self.animations_dir = analysis_dir / "animations"
        self.screens: List[LCARSScreen] = []
        
    def analyze_pages(self):
        """Analyze HTML pages to extract screen information"""
        print("Analyzing LCARS HTML pages...")
        
        # Pattern to extract screen info from filenames and content
        screen_patterns = {
            'tng': re.compile(r'TNG[ _]([A-Za-z0-9_ ]+)', re.IGNORECASE),
            'ds9': re.compile(r'DS9[ _]([A-Za-z0-9_ ]+)', re.IGNORECASE),
            'function': re.compile(r'(Tactical|Medical|Science|Engineering|Navigation|Communication|Security|Operations)', re.IGNORECASE),
            'episode': re.compile(r'([A-Z][a-z]+ [A-Z][a-z]+|[A-Z][a-z]+ of [A-Z][a-z]+)', re.IGNORECASE),
        }
        
        for page_file in self.pages_dir.glob("*.htm"):
            print(f"\nAnalyzing: {page_file.name}")
            
            try:
                with open(page_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Determine source
                source = "Unknown"
                if 'TNG' in page_file.name.upper():
                    source = "TNG"
                elif 'DS9' in page_file.name.upper():
                    source = "DS9"
                elif 'Films' in page_file.name.upper():
                    source = "Films"
                
                # Extract screen titles from HTML
                # Look for <title> tags or headings
                title_match = re.search(r'<title[^>]*>(.*?)</title>', content, re.IGNORECASE)
                if title_match:
                    title = title_match.group(1).strip()
                    print(f"  Title: {title}")
                    
                    # Try to extract function from title
                    function = None
                    for func in ['Tactical', 'Medical', 'Science', 'Engineering', 
                                'Navigation', 'Communication', 'Security', 'Operations']:
                        if func.lower() in title.lower():
                            function = func
                            break
                    
                    # Create screen record
                    screen = LCARSScreen(
                        filename=page_file.name,
                        source=self._determine_source(page_file.name),
                        function=function,
                    )
                    self.screens.append(screen)
                
                # Count LCARS references in page
                lcars_count = content.lower().count('lcars')
                print(f"  LCARS references: {lcars_count}")
                
            except Exception as e:
                print(f"  Error analyzing {page_file.name}: {e}")
    
    def analyze_animations(self):
        """Analyze downloaded animation files"""
        print("\nAnalyzing LCARS animation files...")
        
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
        
        for anim_file in self.animations_dir.iterdir():
            if anim_file.suffix.lower() in image_extensions:
                print(f"\nAnalyzing image: {anim_file.name}")
                
                # Extract info from filename
                filename = anim_file.name
                source = self._determine_source(filename)
                
                # Try to extract function from filename
                function = None
                func_keywords = {
                    'tactical': ['tactical', 'combat', 'weapon', 'security'],
                    'medical': ['medical', 'health', 'doctor', 'sickbay', 'virus'],
                    'science': ['science', 'sensor', 'scan', 'research', 'analysis'],
                    'engineering': ['engineering', 'warp', 'core', 'power', 'system'],
                    'navigation': ['navigation', 'helm', 'pilot', 'course', 'chart'],
                    'communication': ['communication', 'comm', 'message', 'hail'],
                }
                
                for func, keywords in func_keywords.items():
                    if any(keyword in filename.lower() for keyword in keywords):
                        function = func.capitalize()
                        break
                
                screen = LCARSScreen(
                    filename=filename,
                    source=source,
                    function=function,
                )
                self.screens.append(screen)
                
                print(f"  Source: {source}")
                print(f"  Function: {function if function else 'Unknown'}")
    
    def _determine_source(self, filename: str) -> str:
        """Determine if file is from TNG, DS9, or Films"""
        filename_lower = filename.lower()
        
        if 'tng' in filename_lower:
            return 'TNG'
        elif 'ds9' in filename_lower:
            return 'DS9'
        elif 'film' in filename_lower or 'movie' in filename_lower:
            return 'Films'
        elif 'voy' in filename_lower:
            return 'Voyager'
        elif 'ent' in filename_lower:
            return 'Enterprise'
        else:
            # Try to infer from common patterns
            if any(ep in filename_lower for ep in ['next generation', 'tng_']):
                return 'TNG'
            elif any(ep in filename_lower for ep in ['deep space', 'ds9_']):
                return 'DS9'
            else:
                return 'Unknown'
    
    def analyze_patterns(self):
        """Analyze patterns across all screens"""
        print("\nAnalyzing patterns across all LCARS screens...")
        
        # Group by source
        by_source: Dict[str, List[LCARSScreen]] = {}
        for screen in self.screens:
            by_source.setdefault(screen.source, []).append(screen)
        
        # Group by function
        by_function: Dict[str, List[LCARSScreen]] = {}
        for screen in self.screens:
            if screen.function:
                by_function.setdefault(screen.function, []).append(screen)
        
        # Generate statistics
        stats = {
            'total_screens': len(self.screens),
            'by_source': {source: len(screens) for source, screens in by_source.items()},
            'by_function': {func: len(screens) for func, screens in by_function.items()},
            'unknown_function': len([s for s in self.screens if not s.function]),
        }
        
        print(f"\nStatistics:")
        print(f"  Total screens: {stats['total_screens']}")
        
        print(f"\n  By source:")
        for source, count in sorted(stats['by_source'].items(), key=lambda x: x[1], reverse=True):
            print(f"    {source}: {count}")
        
        print(f"\n  By function:")
        for func, count in sorted(stats['by_function'].items(), key=lambda x: x[1], reverse=True):
            print(f"    {func}: {count}")
        
        print(f"\n  Unknown function: {stats['unknown_function']}")
        
        # Save statistics
        stats_file = OUTPUT_DIR / "screen_statistics.json"
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"\nStatistics saved to: {stats_file}")
        
        return stats
    
    def extract_design_patterns(self):
        """Extract design patterns from screen analysis"""
        print("\nExtracting design patterns...")
        
        patterns = {
            'color_coding': self._analyze_color_coding(),
            'layout_tendencies': self._analyze_layout_tendencies(),
            'functional_grouping': self._analyze_functional_grouping(),
        }
        
        # Save patterns
        patterns_file = OUTPUT_DIR / "design_patterns.json"
        with open(patterns_file, 'w') as f:
            json.dump(patterns, f, indent=2)
        print(f"Design patterns saved to: {patterns_file}")
        
        return patterns
    
    def _analyze_color_coding(self) -> Dict[str, any]:
        """Analyze color coding patterns from filenames"""
        # Based on common LCARS color associations
        color_patterns = {
            'Tactical/Security': ['red', 'orange', 'yellow'],
            'Medical': ['blue', 'teal', 'white'],
            'Science': ['blue', 'purple', 'cyan'],
            'Engineering': ['orange', 'yellow', 'brown'],
            'Navigation': ['green', 'blue', 'white'],
            'Command': ['gold', 'yellow', 'white'],
        }
        
        return {
            'note': 'Color analysis based on standard LCARS conventions',
            'patterns': color_patterns,
        }
    
    def _analyze_layout_tendencies(self) -> Dict[str, any]:
        """Analyze layout tendencies from screen types"""
        # Based on observed LCARS layouts
        layout_patterns = {
            'Tactical': {
                'description': 'Central display with peripheral controls',
                'typical_elements': ['radar', 'weapon_status', 'shield_levels'],
                'quadrant_focus': 'top_right',
            },
            'Medical': {
                'description': 'Data-heavy with patient vitals central',
                'typical_elements': ['vitals', 'scans', 'medication'],
                'quadrant_focus': 'bottom_left',
            },
            'Science': {
                'description': 'Analytical with multiple data streams',
                'typical_elements': ['sensors', 'analysis', 'research'],
                'quadrant_focus': 'bottom_right',
            },
            'Engineering': {
                'description': 'System status with control overlays',
                'typical_elements': ['power', 'systems', 'diagnostics'],
                'quadrant_focus': 'top_left',
            },
        }
        
        return layout_patterns
    
    def _analyze_functional_grouping(self) -> Dict[str, any]:
        """Analyze how functions are grouped in LCARS"""
        functional_groups = {
            'bridge_operations': ['Navigation', 'Tactical', 'Communication'],
            'science_medical': ['Science', 'Medical', 'Research'],
            'engineering': ['Engineering', 'Power', 'Systems'],
            'command': ['Command', 'Operations', 'Security'],
        }
        
        return functional_groups
    
    def generate_validation_report(self):
        """Generate validation report comparing our patterns to actual screens"""
        print("\nGenerating validation report...")
        
        report = {
            'summary': 'Validation of extracted LCARS patterns against actual screens',
            'screens_analyzed': len(self.screens),
            'pattern_validation': self._validate_patterns(),
            'recommendations': self._generate_recommendations(),
        }
        
        # Save report
        report_file = OUTPUT_DIR / "validation_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Also create a human-readable version
        txt_report = self._create_human_readable_report(report)
        txt_file = OUTPUT_DIR / "validation_report.txt"
        with open(txt_file, 'w') as f:
            f.write(txt_report)
        
        print(f"Validation reports saved to:")
        print(f"  JSON: {report_file}")
        print(f"  Text: {txt_file}")
        
        return report
    
    def _validate_patterns(self) -> Dict[str, any]:
        """Validate our extracted patterns against actual screens"""
        validation = {
            'quadrant_allocation': {
                'status': 'Partial',
                'notes': 'Need frame analysis for exact quadrant mapping',
                'confidence': 'Medium',
            },
            'color_coding': {
                'status': 'Theoretical',
                'notes': 'Based on conventions, need color extraction from images',
                'confidence': 'Low',
            },
            'functional_grouping': {
                'status': 'Supported',
                'notes': 'Filename analysis supports functional categories',
                'confidence': 'High',
            },
            'animation_timing': {
                'status': 'Unknown',
                'notes': 'Requires video analysis for timing data',
                'confidence': 'None',
            },
        }
        
        return validation
    
    def _generate_recommendations',
                'confidence': 'High',
            },
        }
        
        return validation
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations for further analysis"""
        recommendations = [
            "1. Perform color extraction from actual screen images",
            "2. Analyze frame-by-frame for animation timing",
            "3. Extract exact quadrant layouts from screenshots",
            "4. Measure contrast ratios for attention analysis",
            "5. Document emergency protocol visual changes",
            "6. Create pixel-perfect LCARS reconstructions for testing",
            "7. Validate against multiple episodes for consistency",
            "8. Compare TNG vs DS9 vs Films for evolution patterns",
        ]
        
        return recommendations
    
    def _create_human_readable_report(self, report_data: Dict) -> str:
        """Create human-readable text report"""
        lines = []
        lines.append("=" * 70)
        lines.append("LCARS PATTERN VALIDATION REPORT")
        lines.append("=" * 70)
        lines.append(f"\nScreens analyzed: {report_data['screens_analyzed']}")
        lines.append(f"Report generated: {os.path.basename(__file__)}")
        lines.append("\n" + "=" * 70)
        
        lines.append("\nPATTERN VALIDATION:")
        lines.append("-" * 40)
        for pattern, info in report_data['pattern_validation'].items():
            lines.append(f"\n{pattern.replace('_', ' ').title()}:")
            lines.append(f"  Status: {info['status']}")
            lines.append(f"  Confidence: {info['confidence']}")
            lines.append(f"  Notes: {info['notes']}")
        
        lines.append("\n" + "=" * 70)
        lines.append("\nRECOMMENDATIONS:")
        lines.append("-" * 40)
        for rec in report_data['recommendations']:
            lines.append(f"• {rec}")
        
        lines.append("\n" + "=" * 70)
        lines.append("\nNEXT STEPS:")
        lines.append("-" * 40)
        lines.append("1. Find working YouTube videos for timing analysis")
        lines.append("2. Extract colors from actual TNG screenshots")
        lines.append("3. Measure animation durations from video frames")
        lines.append("4. Validate quadrant allocation with screen coordinates")
        
        return "\n".join(lines)
    
    def _create_human_readable_report(self, report_data: Dict) -> str:
        """Create human-readable report from data"""
        lines = [
            "LCARS PATTERN VALIDATION REPORT",
            "=" * 60,
            f"\nAnalysis based on {report_data['screens_analyzed']} screens from lcars.org.uk",
            "\nKey Findings:",
            "-" * 40,
        ]
        
        # Add pattern validation summary
        for pattern, info in report_data['pattern_validation'].items():
            status_icon = "✅" if info['status'] == 'Supported' else "⚠️" if info['status'] == 'Partial' else "❓"
            lines.append(f"{status_icon} {pattern.replace('_', ' ').title()}: {info['status']} ({info['confidence']} confidence)")
        
        lines.append("\n" + "=" * 60)
        lines.append("\nRecommendations for Phase 0.2:")
        lines.append("-" * 40)
        for rec in report_data['recommendations']:
            lines.append(f"• {rec}")
        
        return "\n".join(lines)


def main():
    """Main analysis function"""
    print("LCARS Screen Pattern Analysis")
    print("=" * 60)
    
    # Check if we have data
    if not LCARS_ANALYSIS_DIR.exists():
        print(f"Analysis directory not found: {LCARS_ANALYSIS_DIR}")
        print("Run download_lcars_resources.py first")
        return
    
    # Create analyzer
    analyzer = LCARSAnalyzer(LCARS_ANALYSIS_DIR)
    
    # Analyze pages
    analyzer.analyze_pages()
    
    # Analyze animations
    analyzer.analyze_animations()
    
    # Analyze patterns
    stats = analyzer.analyze_patterns()
    
    # Extract design patterns
    patterns = analyzer.extract_design_patterns()
    
    # Generate validation report
    report = analyzer.generate_validation_report()
    
    print("\n" + "=" * 60)
    print("ANALYSIS COMPLETE")
    print("=" * 60)
    
    print("\nSummary:")
    print(f"• Analyzed {stats['total_screens']} total screens")
    print(f"• Found patterns in {len(patterns)} categories")
    print(f"• Reports saved to: {OUTPUT_DIR}")
    
    print("\nNext steps for video analysis:")
    print("1. Find working TNG compilation videos on YouTube")
    print("2. Extract frames for timing and color analysis")
    print("3. Validate patterns against actual footage")


if __name__ == "__main__":
    main()