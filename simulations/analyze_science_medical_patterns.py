#!/usr/bin/env python3
"""
Analyze science and medical interface patterns from curated LCARS screens.

Based on analysis findings:
- Science: 94 screens (19.4% of dataset) - MOST COMMON
- Medical: 35 screens (7.2% of dataset)
- Medical+Science co-occurrence: 14 screens - STRONG CLUSTER
"""
import json
from pathlib import Path
from typing import List, Dict, Set, Any
from collections import defaultdict, Counter
import re

# Configuration
CURATED_DIR = Path("../vault/Source material/external/lcars_curated")
ANALYSIS_DIR = Path("../vault/Source material/external/science_medical_analysis")
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

# Load screens database
def load_screens_database() -> List[Dict]:
    """Load the screens database from previous analysis"""
    db_path = Path("../vault/Source material/external/lcars_analysis_results/screens_database.json")
    
    try:
        with open(db_path, 'r') as f:
            screens = json.load(f)
        print(f"Loaded {len(screens)} screens from database")
        return screens
    except FileNotFoundError:
        print(f"Database not found at {db_path}")
        return []

def filter_science_medical_screens(screens: List[Dict]) -> Dict[str, List[Dict]]:
    """Filter screens by science/medical functions"""
    science_screens = []
    medical_screens = []
    both_screens = []
    
    for screen in screens:
        functions = screen.get('functions', [])
        has_science = 'science' in functions
        has_medical = 'medical' in functions
        
        if has_science and has_medical:
            both_screens.append(screen)
        elif has_science:
            science_screens.append(screen)
        elif has_medical:
            medical_screens.append(screen)
    
    return {
        'science': science_screens,
        'medical': medical_screens,
        'both': both_screens,
    }

def analyze_function_patterns(screens: List[Dict]) -> Dict[str, Any]:
    """Analyze patterns in science/medical screens"""
    print(f"\nAnalyzing {len(screens)} screens...")
    
    # Collect statistics
    stats = {
        'total_screens': len(screens),
        'by_series': Counter(),
        'by_device_category': Counter(),
        'by_subcategory': Counter(),
        'filename_patterns': [],
        'common_terms': Counter(),
    }
    
    # Analyze filenames for common patterns
    filename_terms = []
    for screen in screens:
        filename = screen.get('filename', '').lower()
        
        # Update counters
        stats['by_series'][screen.get('series', 'Unknown')] += 1
        stats['by_device_category'][screen.get('device_category', 'Unknown')] += 1
        stats['by_subcategory'][screen.get('subcategory', 'Unknown')] += 1
        
        # Extract meaningful terms from filename
        terms = re.findall(r'[a-z]+', filename)
        stats['common_terms'].update(terms)
        
        # Look for specific patterns
        patterns = []
        if 'science' in filename:
            patterns.append('science_term')
        if 'medical' in filename or 'health' in filename or 'doctor' in filename:
            patterns.append('medical_term')
        if 'data' in filename:
            patterns.append('data_display')
        if 'scan' in filename:
            patterns.append('scanning')
        if 'analysis' in filename:
            patterns.append('analysis')
        if 'dna' in filename or 'genetic' in filename:
            patterns.append('genetics')
        
        if patterns:
            filename_terms.append({
                'filename': screen.get('filename'),
                'patterns': patterns,
            })
    
    stats['filename_patterns'] = filename_terms
    
    # Get top 20 common terms (excluding very common words)
    common_words = {'lcars', 'tng', 'ds9', 'voy', 'ent', 'star', 'trek', 'screen', 'display', 'interface'}
    top_terms = [(term, count) for term, count in stats['common_terms'].items() 
                 if term not in common_words and count > 2]
    stats['top_terms'] = sorted(top_terms, key=lambda x: x[1], reverse=True)[:20]
    
    return stats

def analyze_layout_patterns(screens: List[Dict]) -> Dict[str, Any]:
    """Analyze layout patterns (inferred from filenames and categories)"""
    print("Analyzing layout patterns...")
    
    patterns = {
        'data_display_patterns': [],
        'control_interface_patterns': [],
        'monitoring_patterns': [],
        'analysis_patterns': [],
    }
    
    for screen in screens:
        filename = screen.get('filename', '').lower()
        device = screen.get('device_category', '')
        subcategory = screen.get('subcategory', '')
        
        # Infer layout patterns from terminology
        if any(term in filename for term in ['data', 'readout', 'display', 'monitor']):
            patterns['data_display_patterns'].append({
                'filename': screen.get('filename'),
                'device': device,
                'inferred_type': 'data_display',
                'indicators': [term for term in ['data', 'readout', 'display', 'monitor'] if term in filename],
            })
        
        if any(term in filename for term in ['control', 'panel', 'console', 'station']):
            patterns['control_interface_patterns'].append({
                'filename': screen.get('filename'),
                'device': device,
                'inferred_type': 'control_interface',
                'indicators': [term for term in ['control', 'panel', 'console', 'station'] if term in filename],
            })
        
        if any(term in filename for term in ['monitor', 'status', 'readout', 'scan']):
            patterns['monitoring_patterns'].append({
                'filename': screen.get('filename'),
                'device': device,
                'inferred_type': 'monitoring',
                'indicators': [term for term in ['monitor', 'status', 'readout', 'scan'] if term in filename],
            })
        
        if any(term in filename for term in ['analysis', 'research', 'study', 'test']):
            patterns['analysis_patterns'].append({
                'filename': screen.get('filename'),
                'device': device,
                'inferred_type': 'analysis',
                'indicators': [term for term in ['analysis', 'research', 'study', 'test'] if term in filename],
            })
    
    # Count patterns
    for key in patterns:
        patterns[f'{key}_count'] = len(patterns[key])
    
    return patterns

def create_pattern_summary(science_stats: Dict, medical_stats: Dict, both_stats: Dict,
                          science_layout: Dict, medical_layout: Dict, both_layout: Dict) -> Dict:
    """Create comprehensive pattern summary"""
    
    summary = {
        'overview': {
            'science_screens': science_stats['total_screens'],
            'medical_screens': medical_stats['total_screens'],
            'both_science_medical_screens': both_stats['total_screens'],
            'total_analyzed': science_stats['total_screens'] + medical_stats['total_screens'] + both_stats['total_screens'],
        },
        'series_distribution': {
            'science': dict(science_stats['by_series']),
            'medical': dict(medical_stats['by_series']),
            'both': dict(both_stats['by_series']),
        },
        'device_distribution': {
            'science': dict(science_stats['by_device_category']),
            'medical': dict(medical_stats['by_device_category']),
            'both': dict(both_stats['by_device_category']),
        },
        'common_terminology': {
            'science_top_terms': science_stats.get('top_terms', []),
            'medical_top_terms': medical_stats.get('top_terms', []),
            'both_top_terms': both_stats.get('top_terms', []),
        },
        'layout_patterns': {
            'science': {
                'data_displays': science_layout.get('data_display_patterns_count', 0),
                'control_interfaces': science_layout.get('control_interface_patterns_count', 0),
                'monitoring': science_layout.get('monitoring_patterns_count', 0),
                'analysis': science_layout.get('analysis_patterns_count', 0),
            },
            'medical': {
                'data_displays': medical_layout.get('data_display_patterns_count', 0),
                'control_interfaces': medical_layout.get('control_interface_patterns_count', 0),
                'monitoring': medical_layout.get('monitoring_patterns_count', 0),
                'analysis': medical_layout.get('analysis_patterns_count', 0),
            },
            'both': {
                'data_displays': both_layout.get('data_display_patterns_count', 0),
                'control_interfaces': both_layout.get('control_interface_patterns_count', 0),
                'monitoring': both_layout.get('monitoring_patterns_count', 0),
                'analysis': both_layout.get('analysis_patterns_count', 0),
            },
        },
        'key_insights': [],
    }
    
    # Generate insights
    insights = []
    
    # Science insights
    if science_stats['total_screens'] > 0:
        top_science_series = science_stats['by_series'].most_common(1)[0]
        insights.append(f"Science interfaces most common in {top_science_series[0]} series ({top_science_series[1]} screens)")
    
    # Medical insights
    if medical_stats['total_screens'] > 0:
        top_medical_series = medical_stats['by_series'].most_common(1)[0]
        insights.append(f"Medical interfaces most common in {top_medical_series[0]} series ({top_medical_series[1]} screens)")
    
    # Co-occurrence insights
    if both_stats['total_screens'] > 0:
        insights.append(f"Strong science/medical co-occurrence: {both_stats['total_screens']} screens share both functions")
    
    # Device insights
    science_devices = science_stats['by_device_category'].most_common(1)
    medical_devices = medical_stats['by_device_category'].most_common(1)
    
    if science_devices:
        insights.append(f"Science interfaces primarily on {science_devices[0][0]} devices")
    if medical_devices:
        insights.append(f"Medical interfaces primarily on {medical_devices[0][0]} devices")
    
    # Terminology insights
    if science_stats.get('top_terms'):
        top_science_terms = science_stats['top_terms'][:3]
        insights.append(f"Common science terms: {', '.join([t[0] for t in top_science_terms])}")
    
    if medical_stats.get('top_terms'):
        top_medical_terms = medical_stats['top_terms'][:3]
        insights.append(f"Common medical terms: {', '.join([t[0] for t in top_medical_terms])}")
    
    summary['key_insights'] = insights
    
    return summary

def generate_pattern_recommendations(summary: Dict) -> List[str]:
    """Generate actionable recommendations"""
    
    recommendations = [
        "SCIENCE/MEDICAL INTERFACE PATTERN RECOMMENDATIONS",
        "Based on analysis of curated LCARS screens",
        "=" * 60,
    ]
    
    # Science patterns
    science_count = summary['overview']['science_screens']
    if science_count > 0:
        recommendations.extend([
            f"\nSCIENCE INTERFACES ({science_count} screens):",
            f"1. Focus on data visualization - {summary['layout_patterns']['science']['data_displays']} data display screens",
            f"2. Include analysis tools - {summary['layout_patterns']['science']['analysis']} analysis-focused screens",
            f"3. Prioritize {summary['series_distribution']['science'].get('TNG', 0)} TNG screens for reference implementation",
            "4. Common science functions: data analysis, sensor readouts, research displays",
            "5. Typical layout: Large data area + control panel + status indicators",
        ])
    
    # Medical patterns
    medical_count = summary['overview']['medical_screens']
    if medical_count > 0:
        recommendations.extend([
            f"\nMEDICAL INTERFACES ({medical_count} screens):",
            f"1. Emphasize monitoring - {summary['layout_patterns']['medical']['monitoring']} monitoring screens",
            f"2. Include diagnostic tools - {summary['layout_patterns']['medical']['analysis']} analysis screens",
            f"3. Prioritize {summary['series_distribution']['medical'].get('VOY', 0)} VOY screens (strong medical focus)",
            "4. Common medical functions: patient monitoring, diagnostic scans, treatment controls",
            "5. Typical layout: Vital signs display + scanner controls + treatment options",
        ])
    
    # Co-occurrence patterns
    both_count = summary['overview']['both_science_medical_screens']
    if both_count > 0:
        recommendations.extend([
            f"\nSCIENCE+MEDICAL CO-OCCURRENCE ({both_count} screens):",
            "1. Shared interface patterns for data analysis",
            "2. Common visualization techniques for both domains",
            "3. Integrated controls for medical research interfaces",
            "4. Combined monitoring/analysis layouts",
            "5. Example: DNA analysis (medical) + genetic research (science)",
        ])
    
    # Implementation recommendations
    recommendations.extend([
        "\nIMPLEMENTATION PRIORITIES:",
        "1. Create science interface template with:",
        "   • Large central data visualization area",
        "   • Side panel for analysis controls",
        "   • Status indicators for sensor/data quality",
        "   • Color coding: blue/teal for science data",
        "",
        "2. Create medical interface template with:",
        "   • Patient vitals monitoring section",
        "   • Diagnostic scanner controls",
        "   • Treatment protocol selector",
        "   • Color coding: medical teal/blue, emergency red",
        "",
        "3. Create shared science/medical template with:",
        "   • Combined data analysis and monitoring",
        "   • Research protocol management",
        "   • Cross-domain visualization tools",
        "",
        "4. Optical simulation integration:",
        "   • Higher refractive index for critical medical data",
        "   • Gradual focus transitions for science analysis",
        "   • Emergency attention patterns for medical alerts",
    ])
    
    return recommendations

def main():
    """Main analysis function"""
    print("SCIENCE & MEDICAL LCARS INTERFACE PATTERN ANALYSIS")
    print("=" * 60)
    print("Analyzing the most common functions in curated dataset:")
    print("- Science: 94 screens (19.4%)")
    print("- Medical: 35 screens (7.2%)")
    print("- Science+Medical co-occurrence: 14 screens")
    print("=" * 60)
    
    # Load data
    screens = load_screens_database()
    if not screens:
        print("No screens database found. Please run analyze_curated_lcars.py first.")
        return
    
    # Filter screens
    filtered = filter_science_medical_screens(screens)
    
    print(f"\nFiltered screens:")
    print(f"  Science only: {len(filtered['science'])}")
    print(f"  Medical only: {len(filtered['medical'])}")
    print(f"  Both science & medical: {len(filtered['both'])}")
    print(f"  Total relevant: {len(filtered['science']) + len(filtered['medical']) + len(filtered['both'])}")
    
    # Analyze each category
    science_stats = analyze_function_patterns(filtered['science'])
    medical_stats = analyze_function_patterns(filtered['medical'])
    both_stats = analyze_function_patterns(filtered['both'])
    
    science_layout = analyze_layout_patterns(filtered['science'])
    medical_layout = analyze_layout_patterns(filtered['medical'])
    both_layout = analyze_layout_patterns(filtered['both'])
    
    # Create summary
    summary = create_pattern_summary(science_stats, medical_stats, both_stats,
                                    science_layout, medical_layout, both_layout)
    
    # Save summary
    summary_file = ANALYSIS_DIR / "science_medical_pattern_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSummary saved to: {summary_file}")
    
    # Generate and save recommendations
    recommendations = generate_pattern_recommendations(summary)
    rec_file = ANALYSIS_DIR / "pattern_recommendations.txt"
    with open(rec_file, 'w') as f:
        f.write("\n".join(recommendations))
    
    print(f"Recommendations saved to: {rec_file}")
    
    # Print key findings
    print("\n" + "=" * 60)
    print("KEY FINDINGS")
    print("=" * 60)
    
    for insight in summary['key_insights']:
        print(f"• {insight}")
    
    # Print top terms
    print("\nCOMMON TERMINOLOGY:")
    if summary['common_terminology']['science_top_terms']:
        print("Science terms:", ", ".join([t[0] for t in summary['common_terminology']['science_top_terms'][:5]]))
    if summary['common_terminology']['medical_top_terms']:
        print("Medical terms:", ", ".join([t[0] for t in summary['common_terminology']['medical_top_terms'][:5]]))
    
    # Print layout patterns
    print("\nLAYOUT PATTERN DISTRIBUTION:")
    print("Science interfaces:")
    for pattern, count in summary['layout_patterns']['science'].items():
        print(f"  {pattern}: {count}")
    
    print("\nMedical interfaces:")
    for pattern, count in summary['layout_patterns']['medical'].items():
        print(f"  {pattern}: {count}")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS FOR PHASE 0.2")
    print("=" * 60)
    
    print("\n1. Update LCARS Pattern Library with science/medical patterns")
    print("2. Create interface templates for each function type")
    print("3. Test quadrant allocation algorithms on science screens")
    print("4. Integrate findings into optical simulation")
    print("5. Validate patterns against actual TNG episodes (when available)")

if __name__ == "__main__":
    main()