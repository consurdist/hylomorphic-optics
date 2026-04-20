"""
LCARS Analysis Module

This module contains tools for analyzing LCARS interface patterns,
colors, and design elements for the Digital Optics research project.

Modules:
- color_analysis.py: Color extraction and analysis
- pattern_analysis.py: Screen pattern and layout analysis  
- lcars_animation_analyzer.py: Animation sequence analysis
- lcars_patterns.py: Pattern library and recognition
- lcars_optical_integration.py: Integration with digital optics framework
"""

__version__ = "0.2.0"
__author__ = "Hylomorphic Optics Research Team"

from .color_analysis import LcarsColorAnalyzer
from .pattern_analysis import LcarsPatternAnalyzer, ScreenAnalysis

__all__ = [
    'LcarsColorAnalyzer',
    'LcarsPatternAnalyzer', 
    'ScreenAnalysis'
]