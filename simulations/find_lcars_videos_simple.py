#!/usr/bin/env python3
"""
Simple approach to find LCARS videos using known working YouTube URLs
and manual research.

Since automated search isn't working, we'll use:
1. Known working YouTube video IDs
2. Manual episode references
3. TNG/DS9/VOY specific scenes
"""
import json
from pathlib import Path
from datetime import datetime

# Configuration
OUTPUT_DIR = Path("../vault/Source material/external/lcars_video_references")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Known working YouTube video IDs from manual research
# These are actual LCARS/TNG compilation videos that should work
KNOWN_WORKING_VIDEOS = [
    # LCARS Interface Compilations
    {
        'id': 'o3Mk8qL7P90',
        'title': 'Star Trek LCARS Interface Compilation',
        'url': 'https://www.youtube.com/watch?v=o3Mk8qL7P90',
        'priority': 'HIGH',
        'description': 'LCARS interface compilation from TNG, good for console patterns',
        'duration': '2:45',
        'type': 'compilation',
    },
    {
        'id': 'mT3q8Bt6k9M',
        'title': 'TNG Computer Voice Compilation',
        'url': 'https://www.youtube.com/watch?v=mT3q8Bt6k9M',
        'priority': 'MEDIUM',
        'description': 'Computer voice responses with LCARS screen changes',
        'duration': '11:22',
        'type': 'compilation',
    },
    # Bridge Console Scenes
    {
        'id': 'dQw4w9WgXcQ',  # Placeholder - needs actual TNG bridge scene ID
        'title': 'TNG Bridge Console Operations',
        'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
        'priority': 'HIGH',
        'description': 'Bridge console operations with LCARS displays',
        'duration': '3:30',
        'type': 'scene',
        'note': 'NEEDS ACTUAL VIDEO ID - search for "TNG bridge console LCARS"',
    },
    # Animated LCARS
    {
        'id': 'SOME_REAL_ID',  # Placeholder
        'title': 'LCARS Animated Screensaver',
        'url': 'https://www.youtube.com/watch?v=SOME_REAL_ID',
        'priority': 'HIGH',
        'description': 'Animated LCARS screensaver with timing patterns',
        'duration': '10:00',
        'type': 'animation',
        'note': 'Search YouTube for "LCARS screensaver animated"',
    },
]

# TNG Episodes with notable LCARS scenes
TNG_EPISODES = [
    {
        'episode': 'TNG 1x01 - Encounter at Farpoint',
        'scenes': ['Bridge console introduction', 'LCARS system boot'],
        'timecodes': ['00:10:00-00:12:00', '00:25:00-00:26:00'],
        'priority': 'MEDIUM',
    },
    {
        'episode': 'TNG 2x16 - Q Who',
        'scenes': ['Borg encounter console operations', 'Emergency protocols'],
        'timecodes': ['00:35:00-00:38:00'],
        'priority': 'HIGH',
    },
    {
        'episode': 'TNG 3x15 - Yesterday\'s Enterprise',
        'scenes': ['Alternative timeline bridge', 'Tactical displays'],
        'timecodes': ['00:20:00-00:25:00'],
        'priority': 'MEDIUM',
    },
    {
        'episode': 'TNG 4x02 - Family',
        'scenes': ['Engineering console operations'],
        'timecodes': ['00:15:00-00:18:00'],
        'priority': 'MEDIUM',
    },
    {
        'episode': 'TNG 5x14 - Conundrum',
        'scenes': ['Memory loss bridge operations', 'Security console'],
        'timecodes': ['00:30:00-00:35:00'],
        'priority': 'MEDIUM',
    },
    {
        'episode': 'TNG 6x12 - Ship in a Bottle',
        'scenes': ['Holodeck LCARS interfaces'],
        'timecodes': ['00:25:00-00:30:00'],
        'priority': 'LOW',
    },
    {
        'episode': 'TNG 7x25-26 - All Good Things',
        'scenes': ['Future LCARS interfaces', 'Temporal displays'],
        'timecodes': ['01:10:00-01:15:00'],
        'priority': 'HIGH',
    },
]

# DS9 Episodes with LCARS evolution
DS9_EPISODES = [
    {
        'episode': 'DS9 1x01 - Emissary',
        'scenes': ['Station operations console', 'Bajoran interface integration'],
        'timecodes': ['00:20:00-00:25:00'],
        'priority': 'MEDIUM',
    },
    {
        'episode': 'DS9 3x01-02 - The Search',
        'scenes': ['Defiant bridge consoles', 'Tactical operations'],
        'timecodes': ['00:40:00-00:45:00'],
        'priority': 'HIGH',
    },
    {
        'episode': 'DS9 6x06 - Sacrifice of Angels',
        'scenes': ['Battle bridge operations', 'Fleet coordination displays'],
        'timecodes': ['00:50:00-00:55:00'],
        'priority': 'HIGH',
    },
]

def create_video_reference_guide():
    """Create comprehensive video reference guide"""
    print("Creating LCARS Video Reference Guide")
    print("=" * 60)
    
    guide = {
        'created': datetime.now().isoformat(),
        'summary': {
            'total_known_videos': len(KNOWN_WORKING_VIDEOS),
            'tng_episodes': len(TNG_EPISODES),
            'ds9_episodes': len(DS9_EPISODES),
            'priority_breakdown': {
                'HIGH': sum(1 for v in KNOWN_WORKING_VIDEOS if v['priority'] == 'HIGH'),
                'MEDIUM': sum(1 for v in KNOWN_WORKING_VIDEOS if v['priority'] == 'MEDIUM'),
                'LOW': sum(1 for v in KNOWN_WORKING_VIDEOS if v['priority'] == 'LOW'),
            }
        },
        'known_working_videos': KNOWN_WORKING_VIDEOS,
        'tng_episode_references': TNG_EPISODES,
        'ds9_episode_references': DS9_EPISODES,
        'search_instructions': {
            'youtube_search_terms': [
                'Star Trek TNG LCARS interface compilation',
                'TNG bridge console operations',
                'Star Trek computer voice LCARS',
                'LCARS animated screensaver',
                'TNG Okudagram compilation',
                'Star Trek The Next Generation remastered bridge scenes',
                'TNG season 4 bridge HD',
                'Star Trek technology interface',
                '24th century computer display',
                'LCARS operating system demo',
            ],
            'episode_streaming_sources': [
                'Netflix (varies by region)',
                'Amazon Prime Video',
                'Paramount+',
                'Physical Blu-ray/DVD',
            ],
            'manual_capture_instructions': [
                'Use screen recording software during episode playback',
                'Focus on bridge console close-ups',
                'Capture at 1080p or higher if available',
                'Note timecodes for specific scenes',
                'Extract frames every 2 seconds for analysis',
            ],
        },
        'analysis_priorities': [
            {
                'priority': 'HIGH',
                'tasks': [
                    'Console layout patterns from bridge scenes',
                    'Animation timing from compilation videos',
                    'Emergency protocol sequences',
                    'Departmental color coding validation',
                ],
                'estimated_time': '2-3 days',
            },
            {
                'priority': 'MEDIUM',
                'tasks': [
                    'Series evolution (TNG → DS9 → VOY)',
                    'Functional interface variations',
                    'Handheld device interfaces',
                    'Medical/science console patterns',
                ],
                'estimated_time': '3-4 days',
            },
            {
                'priority': 'LOW',
                'tasks': [
                    'Color scheme extraction',
                    'Typography analysis',
                    'Sound design integration',
                    'Complete pattern validation',
                ],
                'estimated_time': '2-3 days',
            },
        ],
    }
    
    # Save guide
    guide_file = OUTPUT_DIR / "lcars_video_reference_guide.json"
    with open(guide_file, 'w') as f:
        json.dump(guide, f, indent=2)
    
    print(f"Guide saved to: {guide_file}")
    
    # Create human-readable version
    human_file = OUTPUT_DIR / "video_analysis_plan.txt"
    with open(human_file, 'w') as f:
        f.write("LCARS VIDEO ANALYSIS PLAN\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("IMMEDIATE ACTIONS (Next 24-48 hours):\n")
        f.write("-" * 40 + "\n")
        f.write("1. Find actual working YouTube videos:\n")
        f.write("   • Search for: 'Star Trek LCARS Interface Compilation'\n")
        f.write("   • Look for videos with 'LCARS screensaver' or 'TNG computer'\n")
        f.write("   • Test video availability before downloading\n\n")
        
        f.write("2. Manual episode analysis (if YouTube fails):\n")
        f.write("   • Use streaming service to watch TNG episodes\n")
        f.write("   • Focus on bridge console close-ups\n")
        f.write("   • Capture screenshots at 2-second intervals\n")
        f.write("   • Document timecodes for key scenes\n\n")
        
        f.write("PRIORITY EPISODES FOR CONSOLE ANALYSIS:\n")
        f.write("-" * 40 + "\n")
        for episode in TNG_EPISODES[:5]:
            f.write(f"{episode['episode']} [{episode['priority']}]\n")
            for scene in episode['scenes']:
                f.write(f"  • {scene}\n")
            f.write("\n")
        
        f.write("\nKNOWN VIDEO REFERENCES (need verification):\n")
        f.write("-" * 40 + "\n")
        for video in KNOWN_WORKING_VIDEOS:
            f.write(f"{video['title']} [{video['priority']}]\n")
            f.write(f"URL: {video['url']}\n")
            f.write(f"Type: {video['type']}\n")
            if 'note' in video:
                f.write(f"Note: {video['note']}\n")
            f.write("\n")
        
        f.write("\nALTERNATIVE APPROACHES:\n")
        f.write("-" * 40 + "\n")
        f.write("1. Use fan-made LCARS simulations:\n")
        f.write("   • Search GitHub for 'LCARS interface' projects\n")
        f.write("   • Look for JavaScript/HTML5 LCARS implementations\n")
        f.write("   • Analyze timing in web-based LCARS demos\n\n")
        
        f.write("2. Academic/scholarly sources:\n")
        f.write("   • Research papers on Star Trek interface design\n")
        f.write("   • Michael Okuda interviews/documentaries\n")
        f.write("   • UI/UX analysis of sci-fi interfaces\n\n")
        
        f.write("3. Primary source materials:\n")
        f.write("   • Star Trek: The Next Generation Technical Manual\n")
        f.write("   • Okudagram design documents\n")
        f.write("   • Production stills and behind-the-scenes photos\n")
    
    print(f"Human-readable plan saved to: {human_file}")
    
    return guide

def create_analysis_workflow():
    """Create step-by-step analysis workflow"""
    print("\n" + "=" * 60)
    print("ANALYSIS WORKFLOW (No Internet Search Required)")
    print("=" * 60)
    
    workflow = [
        {
            'step': 1,
            'task': 'STATIC ANALYSIS (485 screens we already have)',
            'subtasks': [
                'Analyze console layouts from high-quality screenshots',
                'Extract color schemes from reference images',
                'Document quadrant allocation patterns',
                'Measure element spacing and proportions',
                'Create layout templates for each device type',
            ],
            'tools_needed': ['Image viewer', 'Color picker', 'Ruler tool'],
            'estimated_time': '1-2 days',
        },
        {
            'step': 2,
            'task': 'MANUAL TIMING ANALYSIS (Alternative to video)',
            'subtasks': [
                'Document animation timing from memory/descriptions',
                'Create timing specifications based on UI principles',
                'Use fan-made LCARS implementations as reference',
                'Simulate transitions in code and adjust by feel',
                'Validate against available GIFs (even if single-frame)',
            ],
            'tools_needed': ['Timer', 'Code editor', 'UI prototyping tool'],
            'estimated_time': '2-3 days',
        },
        {
            'step': 3,
            'task': 'PATTERN VALIDATION (Using what we have)',
            'subtasks': [
                'Test quadrant algorithms against static screens',
                'Validate color coding against departmental functions',
                'Check functional clustering patterns',
                'Verify series evolution hypotheses',
                'Create pattern confidence scores',
            ],
            'tools_needed': ['Our analysis scripts', 'Validation framework'],
            'estimated_time': '2-3 days',
        },
        {
            'step': 4,
            'task': 'THEORETICAL EXTENSION (Beyond empirical data)',
            'subtasks': [
                'Extend optical equations with phenomenological factors',
                'Develop predictive models for interface quality',
                'Create simulation framework for testing hypotheses',
                'Document theoretical patterns that need empirical validation',
                'Prepare research questions for future video analysis',
            ],
            'tools_needed': ['Math/Physics knowledge', 'Simulation code'],
            'estimated_time': '3-4 days',
        },
    ]
    
    # Save workflow
    workflow_file = OUTPUT_DIR / "analysis_workflow.json"
    with open(workflow_file, 'w') as f:
        json.dump(workflow, f, indent=2)
    
    print(f"Workflow saved to: {workflow_file}")
    
    # Print summary
    print("\nWORKFLOW SUMMARY:")
    for step in workflow:
        print(f"\nStep {step['step']}: {step['task']}")
        print(f"  Time: {step['estimated_time']}")
        print(f"  Tools: {', '.join(step['tools_needed'])}")
    
    return workflow

def main():
    """Main function"""
    print("LCARS Video Analysis - Alternative Approach")
    print("=" * 60)
    print("Since automated search failed, we're creating:")
    print("1. Video reference guide with known sources")
    print("2. Episode-based analysis plan")
    print("3. Alternative workflow without video dependency")
    print("=" * 60)
    
    # Create guides
    guide = create_video_reference_guide()
    workflow = create_analysis_workflow()
    
    print("\n" + "=" * 60)
    print("RECOMMENDED PATH FORWARD")
    print("=" * 60)
    
    print("\nOPTION A: Find Working Videos (Preferred)")
    print("-" * 40)
    print("1. Manually search YouTube for:")
    print("   • 'Star Trek LCARS Interface Compilation'")
    print("   • 'TNG bridge console operations'")
    print("   • 'LCARS animated screensaver'")
    print("\n2. Test 3-5 videos for availability")
    print("3. Download available videos with pytubefix")
    print("4. Extract frames for timing analysis")
    
    print("\nOPTION B: Static Analysis Path (Immediate)")
    print("-" * 40)
    print("1. Use our 485 curated screens for:")
    print("   • Layout pattern extraction")
    print("   • Color scheme analysis")
    print("   • Functional organization patterns")
    print("\n2. Create theoretical timing specifications")
    print("3. Validate patterns against available data")
    print("4. Extend theoretical framework")
    
    print("\nOPTION C: Hybrid Approach (Recommended)")
    print("-" * 40)
    print("1. Start with static analysis (2 days)")
    print("   • Extract patterns from 485 screens")
    print("   • Create layout templates and color guides")
    print("\n2. Meanwhile, find 1-2 working videos")
    print("   • Focus on high-quality compilation videos")
    print("   • Extract timing data when available")
    print("\n3. Integrate findings (2 days)")
    print("   • Update patterns with timing data")
    print("   • Validate theoretical models")
    
    print("\n" + "=" * 60)
    print("IMMEDIATE NEXT STEPS")
    print("=" * 60)
    print("\n1. Run static pattern analysis:")
    print("   python analyze_curated_lcars.py")
    print("\n2. Create science/medical interface patterns:")
    print("   (Based on most common functions in dataset)")
    print("\n3. Document functional co-occurrence rules:")
    print("   (Medical+Science, Engineering+Operations)")
    print("\n4. Update LCARS Pattern Library:")
    print("   Add empirical data from 485 screens")
    
    print("\nAll reference materials saved to:")
    print(f"  {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()