#!/usr/bin/env python3
"""
LCARS Pattern Implementation for Hylomorphic Optics

Implements patterns extracted from Star Trek LCARS analysis.
Integrates with digital optics simulation framework.
"""
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

# ============================================================================
# Core Design Patterns
# ============================================================================

class Department(Enum):
    """LCARS departmental color coding"""
    COMMAND = "command"
    OPERATIONS = "operations" 
    SCIENCE = "science"
    MEDICAL = "medical"
    ENGINEERING = "engineering"
    SECURITY = "security"
    NEUTRAL = "neutral"


class AlertLevel(Enum):
    """Alert level classification"""
    NORMAL = "normal"
    CAUTION = "caution"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


# LCARS Color System
LCARS_COLORS = {
    Department.COMMAND: {'primary': '#FF9900', 'secondary': '#CC6600'},
    Department.OPERATIONS: {'primary': '#FFCC00', 'secondary': '#CC9900'},
    Department.SCIENCE: {'primary': '#0099FF', 'secondary': '#0066CC'},
    Department.MEDICAL: {'primary': '#FF3333', 'secondary': '#CC0000'},
    Department.ENGINEERING: {'primary': '#FF6600', 'secondary': '#CC3300'},
    Department.SECURITY: {'primary': '#CC3333', 'secondary': '#990000'},
    Department.NEUTRAL: {'primary': '#999999', 'secondary': '#666666'},
}

ALERT_COLORS = {
    AlertLevel.NORMAL: '#00CC00',
    AlertLevel.CAUTION: '#FFFF00',
    AlertLevel.WARNING: '#FF6600',
    AlertLevel.CRITICAL: '#FF0000',
    AlertLevel.EMERGENCY: '#FF0066',
}


# ============================================================================
# Layout Patterns
# ============================================================================

@dataclass
class LCARSElement:
    """Base class for LCARS interface elements"""
    element_id: str
    department: Department
    importance: str  # 'critical', 'high', 'medium', 'low', 'minimal'
    frequency: str   # 'constant', 'frequent', 'regular', 'occasional', 'rare'
    position: Tuple[float, float]  # (x, y) normalized 0-1
    size: Tuple[float, float]      # (width, height) normalized
    content: Any = None
    animation_type: Optional[str] = None
    alert_level: AlertLevel = AlertLevel.NORMAL
    shared_across_contexts: bool = False


class LCARSQuadrant:
    """LCARS four-quadrant layout system"""
    
    class Quadrant(Enum):
        TOP_LEFT = "top_left"
        TOP_RIGHT = "top_right"
        BOTTOM_LEFT = "bottom_left"
        BOTTOM_RIGHT = "bottom_right"
    
    QUADRANT_BOUNDS = {
        Quadrant.TOP_LEFT: (0.0, 0.0, 0.5, 0.5),
        Quadrant.TOP_RIGHT: (0.5, 0.0, 1.0, 0.5),
        Quadrant.BOTTOM_LEFT: (0.0, 0.5, 0.5, 1.0),
        Quadrant.BOTTOM_RIGHT: (0.5, 0.5, 1.0, 1.0),
    }
    
    QUADRANT_PRIORITY = {
        Quadrant.TOP_LEFT: 1,
        Quadrant.TOP_RIGHT: 2,
        Quadrant.BOTTOM_LEFT: 3,
        Quadrant.BOTTOM_RIGHT: 4,
    }
    
    @classmethod
    def allocate_element(cls, element: LCARSElement) -> Quadrant:
        """
        Allocate element to appropriate quadrant based on properties.
        
        Decision factors:
        1. Frequency of use (high = top quadrants)
        2. Urgency/importance (high = top-left)
        3. Department (group with same department)
        """
        
        # Convert string importance to numeric for comparison
        importance_score = {
            'critical': 4,
            'high': 3,
            'medium': 2,
            'low': 1,
            'minimal': 0,
        }.get(element.importance, 2)
        
        frequency_score = {
            'constant': 4,
            'frequent': 3,
            'regular': 2,
            'occasional': 1,
            'rare': 0,
        }.get(element.frequency, 2)
        
        # Combined priority score
        priority_score = (importance_score * 2) + frequency_score
        
        # Department-based quadrant preference
        department_quadrant = {
            Department.COMMAND: cls.Quadrant.TOP_LEFT,
            Department.OPERATIONS: cls.Quadrant.TOP_LEFT,
            Department.SECURITY: cls.Quadrant.TOP_RIGHT,
            Department.SCIENCE: cls.Quadrant.BOTTOM_LEFT,
            Department.MEDICAL: cls.Quadrant.BOTTOM_LEFT,
            Department.ENGINEERING: cls.Quadrant.BOTTOM_RIGHT,
        }.get(element.department, cls.Quadrant.BOTTOM_RIGHT)
        
        # Adjust based on priority
        if priority_score >= 8:  # Very high priority
            return cls.Quadrant.TOP_LEFT
        elif priority_score >= 6:
            return cls.Quadrant.TOP_RIGHT
        elif priority_score >= 4:
            # Use department preference for medium priority
            return department_quadrant
        else:
            return cls.Quadrant.BOTTOM_RIGHT
    
    @classmethod
    def calculate_element_size(cls, element: LCARSElement, 
                              context_size: float = 1000.0) -> Tuple[float, float]:
        """
        Calculate element size based on importance and frequency.
        
        Args:
            element: The LCARS element
            context_size: Reference size for scaling (pixels)
            
        Returns:
            (width, height) in normalized units (0-1)
        """
        
        # Base size based on importance
        importance_base = {
            'critical': 0.3,
            'high': 0.2,
            'medium': 0.15,
            'low': 0.1,
            'minimal': 0.05,
        }.get(element.importance, 0.15)
        
        # Frequency adjustment
        frequency_multiplier = {
            'constant': 1.3,
            'frequent': 1.2,
            'regular': 1.0,
            'occasional': 0.8,
            'rare': 0.7,
        }.get(element.frequency, 1.0)
        
        # Alert level adjustment
        alert_multiplier = {
            AlertLevel.EMERGENCY: 1.5,
            AlertLevel.CRITICAL: 1.3,
            AlertLevel.WARNING: 1.1,
            AlertLevel.CAUTION: 1.05,
            AlertLevel.NORMAL: 1.0,
        }.get(element.alert_level, 1.0)
        
        # Department adjustment (command/ops larger)
        department_multiplier = {
            Department.COMMAND: 1.2,
            Department.OPERATIONS: 1.1,
            Department.SECURITY: 1.1,
            Department.ENGINEERING: 1.0,
            Department.SCIENCE: 0.9,
            Department.MEDICAL: 0.9,
            Department.NEUTRAL: 0.8,
        }.get(element.department, 1.0)
        
        # Calculate base size
        base_size = importance_base * frequency_multiplier * alert_multiplier * department_multiplier
        
        # Normalize by context
        normalized_size = min(0.4, max(0.02, base_size * (1000.0 / context_size)))
        
        # Return (width, height) - LCARS tends toward rectangular shapes
        width = normalized_size
        height = normalized_size * 0.7  # Slightly wider than tall
        
        return (width, height)


# ============================================================================
# Animation Patterns
# ============================================================================

class AnimationTiming:
    """LCARS animation timing patterns"""
    
    TIMING = {
        'startup': {
            'total_duration': 3.0,
            'stagger_delay': 0.1,
            'easing': 'ease_out_quad',
        },
        'normal_transition': {
            'fade_duration': 0.5,
            'slide_duration': 0.7,
            'easing': 'ease_in_out_quad',
        },
        'data_refresh': {
            'flash_duration': 0.2,
            'update_delay': 0.1,
            'easing': 'linear',
        },
        'alert': {
            'immediate_appearance': 0.1,
            'pulse_duration': 1.0,
            'pulse_intensity': 0.7,
            'easing': 'ease_out_sine',
        },
    }
    
    @classmethod
    def get_animation_duration(cls, animation_type: str, 
                              element: Optional[LCARSElement] = None) -> float:
        """Get duration for specific animation type"""
        timing = cls.TIMING.get(animation_type, cls.TIMING['normal_transition'])
        
        if element and element.alert_level in [AlertLevel.CRITICAL, AlertLevel.EMERGENCY]:
            # Emergency animations are faster
            return timing.get('total_duration', 0.5) * 0.5
        
        return timing.get('total_duration', timing.get('fade_duration', 0.5))
    
    @classmethod
    def calculate_stagger_sequence(cls, elements: List[LCARSElement], 
                                  animation_type: str = 'startup') -> List[float]:
        """Calculate staggered start times for sequence of elements"""
        base_delay = cls.TIMING.get(animation_type, {}).get('stagger_delay', 0.1)
        
        # Sort by quadrant priority
        sorted_elements = sorted(elements, 
                               key=lambda e: LCARSQuadrant.QUADRANT_PRIORITY.get(
                                   LCARSQuadrant.allocate_element(e), 4))
        
        # Generate staggered times
        times = []
        current_time = 0.0
        
        for element in sorted_elements:
            times.append(current_time)
            # Elements in same quadrant get same time
            current_time += base_delay
            
        return times


# ============================================================================
# State Management
# ============================================================================

class LCARSStateManager:
    """Manage transitions between normal and emergency modes"""
    
    def __init__(self):
        self.current_mode = AlertLevel.NORMAL
        self.alert_level = 0  # 0-10 scale
        self.previous_layout = None
        
    def set_alert_level(self, level: int) -> Dict[str, Any]:
        """
        Set alert level and return transition parameters.
        
        Args:
            level: 0-10 alert level
            
        Returns:
            Dictionary of transition parameters for rendering
        """
        self.alert_level = max(0, min(10, level))
        
        if level >= 8:
            return self._enter_emergency_mode()
        elif level >= 5:
            return self._enter_alert_mode(AlertLevel.WARNING)
        elif level >= 3:
            return self._enter_alert_mode(AlertLevel.CAUTION)
        else:
            return self._enter_normal_mode()
    
    def _enter_normal_mode(self) -> Dict[str, Any]:
        """Return normal mode appearance parameters"""
        self.current_mode = AlertLevel.NORMAL
        
        return {
            'mode': 'normal',
            'color_scheme': 'departmental',
            'animation_speed': 1.0,
            'layout_priority': 'functional',
            'contrast_level': 'medium',
            'attention_focus': 'distributed',
        }
    
    def _enter_alert_mode(self, alert_type: AlertLevel) -> Dict[str, Any]:
        """Return alert mode appearance parameters"""
        self.current_mode = alert_type
        
        speed_multiplier = {
            AlertLevel.CAUTION: 1.2,
            AlertLevel.WARNING: 1.5,
            AlertLevel.CRITICAL: 2.0,
        }.get(alert_type, 1.0)
        
        return {
            'mode': 'alert',
            'alert_type': alert_type.value,
            'color_scheme': 'alert_enhanced',
            'animation_speed': speed_multiplier,
            'layout_priority': 'alert_focused',
            'contrast_level': 'high',
            'attention_focus': 'critical_elements',
        }
    
    def _enter_emergency_mode(self) -> Dict[str, Any]:
        """Return emergency mode appearance parameters"""
        self.current_mode = AlertLevel.EMERGENCY
        
        return {
            'mode': 'emergency',
            'color_scheme': 'emergency_override',
            'animation_speed': 2.5,
            'layout_priority': 'emergency_dominant',
            'contrast_level': 'extreme',
            'attention_focus': 'emergency_controls',
            'significance_reversal': True,  # Emergency overrides normal hierarchy
        }
    
    def apply_mode_to_element(self, element: LCARSElement, 
                             mode_params: Dict[str, Any]) -> LCARSElement:
        """Apply mode parameters to an element"""
        
        # Create a copy to modify
        modified = LCARSElement(
            element_id=element.element_id,
            department=element.department,
            importance=element.importance,
            frequency=element.frequency,
            position=element.position,
            size=element.size,
            content=element.content,
            content=element.content,
            animation_type=element.animation_type,
            alert_level=element.alert_level,
            shared_across_contexts=element.shared_across_contexts,
        )
        
        # Apply mode-specific modifications
        if mode_params.get('mode') == 'emergency':
            # Emergency overrides department colors
            if element.importance in ['critical', 'high']:
                modified.department = Department.SECURITY
                modified.alert_level = AlertLevel.EMERGENCY
            elif mode_params.get('significance_reversal', False):
                # Less important elements become less prominent
                if modified.importance == 'medium':
                    modified.importance = 'low'
        
        elif mode_params.get('mode') == 'alert':
            # Enhance alert level based on element importance
            if element.importance in ['critical', 'high']:
                modified.alert_level = AlertLevel(mode_params.get('alert_type', 'warning'))
        
        return modified


# ============================================================================
# Optical Integration
# ============================================================================

class PrimordialAttentionCalculator:
    """Calculate primordial attention factors for optical equations"""
    
    @staticmethod
    def calculate_primordial_factor(element: LCARSElement, 
                                   context: Dict[str, Any] = None) -> float:
        """
        Calculate P_primordial (0-1) for optical equations.
        
        Factors considered:
        1. Extreme contrast usage
        2. Motion/animation presence
        3. Anthropomorphic patterns (circular with center)
        4. Emergency/alert status
        """
        if context is None:
            context = {}
        
        factors = {
            'contrast': 0.0,
            'motion': 0.0,
            'anthropomorphic': 0.0,
            'emergency': 0.0,
        }
        
        # Contrast factor (emergency colors have higher contrast)
        if element.alert_level in [AlertLevel.EMERGENCY, AlertLevel.CRITICAL]:
            factors['contrast'] = 0.9
        elif element.alert_level == AlertLevel.WARNING:
            factors['contrast'] = 0.7
        elif element.department in [Department.COMMAND, Department.SECURITY]:
            factors['contrast'] = 0.5
        else:
            factors['contrast'] = 0.3
        
        # Motion factor
        if element.animation_type:
            factors['motion'] = 0.6
        elif element.alert_level != AlertLevel.NORMAL:
            factors['motion'] = 0.4  # Alert elements imply potential motion
        
        # Anthropomorphic factor (circular elements)
        # LCARS uses many circular/radial displays
        if element.content and hasattr(element.content, 'shape'):
            if element.content.shape == 'circle':
                factors['anthropomorphic'] = 0.4
            elif element.content.shape == 'radial':
                factors['anthropomorphic'] = 0.3
        
        # Emergency factor
        if element.alert_level == AlertLevel.EMERGENCY:
            factors['emergency'] = 0.8
        elif element.alert_level == AlertLevel.CRITICAL:
            factors['emergency'] = 0.6
        elif element.alert_level == AlertLevel.WARNING:
            factors['emergency'] = 0.4
        
        # Weighted sum
        weights = {
            'contrast': 0.3,
            'motion': 0.25,
            'anthropomorphic': 0.2,
            'emergency': 0.25,  # Emergency can override other factors
        }
        
        # Calculate weighted total
        total = sum(factors[key] * weights[key] for key in factors)
        max_possible = sum(weights.values())
        
        primordial_factor = total / max_possible
        
        # Ensure within bounds
        return max(0.0, min(1.0, primordial_factor))


class AppearanceIntensityCalculator:
    """Calculate Badiouian appearance intensity for elements"""
    
    @staticmethod
    def calculate_intensity(element: LCARSElement,
                           context_relevance: str = 'background',
                           user_attention: str = 'normal',
                           temporal_factors: Dict[str, float] = None) -> float:
        """
        Calculate appearance intensity (Id) 0-1.
        
        Based on:
        1. Functional importance
        2. Context relevance
        3. User attention state
        4. Temporal factors (recency, urgency)
        """
        if temporal_factors is None:
            temporal_factors = {'recency': 0.0, 'urgency': 0.0}
        
        # Base functional importance
        functional_score = {
            'critical': 0.9,
            'high': 0.7,
            'medium': 0.5,
            'low': 0.3,
            'minimal': 0.1,
        }.get(element.importance, 0.5)
        
        # Context relevance multiplier
        context_multiplier = {
            'active_task': 1.3,
            'related_task': 1.1,
            'background': 1.0,
            'inactive': 0.7,
            'hidden': 0.3,
        }.get(context_relevance, 1.0)
        
        # User attention state multiplier
        attention_multiplier = {
            'focused': 1.2,
            'normal': 1.0,
            'distracted': 0.8,
            'emergency_focused': 1.4,
        }.get(user_attention, 1.0)
        
        # Temporal factors
        recency = temporal_factors.get('recency', 0.0)  # 0-1, 1 = recent use
        urgency = temporal_factors.get('urgency', 0.0)  # 0-1, 1 = urgent need
        
        temporal_multiplier = 1.0 + (0.2 * recency) + (0.3 * urgency)
        
        # Alert level boost
        alert_boost = {
            AlertLevel.EMERGENCY: 0.4,
            AlertLevel.CRITICAL: 0.3,
            AlertLevel.WARNING: 0.2,
            AlertLevel.CAUTION: 0.1,
            AlertLevel.NORMAL: 0.0,
        }.get(element.alert_level, 0.0)
        
        # Calculate final intensity
        intensity = (functional_score * 
                    context_multiplier * 
                    attention_multiplier * 
                    temporal_multiplier + 
                    alert_boost)
        
        # Clamp to reasonable range
        return max(0.1, min(1.0, intensity))


# ============================================================================
# Example Usage and Testing
# ============================================================================

def create_example_layout() -> List[LCARSElement]:
    """Create an example LCARS layout for testing"""
    
    elements = [
        # Critical command elements (top-left)
        LCARSElement(
            element_id="helm_control",
            department=Department.COMMAND,
            importance="critical",
            frequency="constant",
            position=(0.1, 0.1),
            size=(0.2, 0.15),
            content="Helm Control",
            animation_type="pulse",
        ),
        
        # Tactical display (top-right)
        LCARSElement(
            element_id="tactical_display",
            department=Department.SECURITY,
            importance="high",
            frequency="constant",
            position=(0.7, 0.1),
            size=(0.25, 0.2),
            content="Tactical",
            animation_type="data_flow",
        ),
        
        # Science station (bottom-left)
        LCARSElement(
            element_id="science_scans",
            department=Department.SCIENCE,
            importance="medium",
            frequency="frequent",
            position=(0.1, 0.6),
            size=(0.18, 0.12),
            content="Sensor Data",
        ),
        
        # Engineering status (bottom-right)
        LCARSElement(
            element_id="warp_status",
            department=Department.ENGINEERING,
            importance="medium",
            frequency="regular",
            position=(0.65, 0.65),
            size=(0.15, 0.1),
            content="Warp Core",
        ),
        
        # Medical alert (could move in emergency)
        LCARSElement(
            element_id="medical_alert",
            department=Department.MEDICAL,
            importance="low",
            frequency="occasional",
            position=(0.8, 0.8),
            size=(0.1, 0.08),
            content="Crew Health",
            alert_level=AlertLevel.NORMAL,
        ),
    ]
    
    return elements


def test_lcars_patterns():
    """Test LCARS pattern implementations"""
    print("Testing LCARS Pattern Implementation")
    print("=" * 60)
    
    # Create example layout
    elements = create_example_layout()
    print(f"Created {len(elements)} example elements")
    
    # Test quadrant allocation
    print("\nQuadrant Allocation:")
    for element in elements:
        quadrant = LCARSQuadrant.allocate_element(element)
        print(f"  {element.element_id:20} -> {quadrant.value}")
    
    # Test size calculation
    print("\nElement Size Calculation:")
    for element in elements:
        size = LCARSQuadrant.calculate_element_size(element)
        print(f"  {element.element_id:20} -> {size[0]:.3f} x {size[1]:.3f}")
    
    # Test primordial attention
    print("\nPrimordial Attention Factors:")
    calculator = PrimordialAttentionCalculator()
    for element in elements:
        factor = calculator.calculate_primordial_factor(element)
        print(f"  {element.element_id:20} -> {factor:.3f}")
    
    # Test appearance intensity
    print("\nAppearance Intensity:")
    intensity_calc = AppearanceIntensityCalculator()
    for element in elements:
        intensity = intensity_calc.calculate_intensity(
            element, 
            context_relevance='active_task',
            user_attention='normal'
        )
        print(f"  {element.element_id:20} -> {intensity:.3f}")
    
    # Test state management
    print("\nState Management:")
    manager = LCARSStateManager()
    
    for alert_level in [0, 3, 5, 8]:
        params = manager.set_alert_level(alert_level)
        print(f"  Alert level {alert_level}: {params['mode']} mode")
    
    print("\n" + "=" * 60)
    print("✅ LCARS Pattern Tests Complete")


if __name__ == "__main__":
    test_lcars_patterns()