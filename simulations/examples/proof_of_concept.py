#!/usr/bin/env python3
"""Phase 0.3 C: Interface Generation Proof of Concept

Takes a Hoon file, extracts structural features, computes optical
parameters, and generates a visual layout using the validated
LCARS quadrant system.

Usage:
    python3 proof_of_concept.py <hoon_file> [--output layout.png]
"""

import sys
import os
import json
import math
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional

# Add parent for imports
sys.path.insert(0, str(Path(__file__).parent))
from hoon_ast_parser import HoonParser


@dataclass
class LayoutElement:
    """A single element in the generated interface layout."""
    name: str
    x: float  # 0-100 position
    y: float  # 0-100 position
    width: float
    height: float
    color: str  # hex color
    role: str  # 'standard_agent', 'gate', 'type', 'utility'
    significance: float  # 0-1
    quadrant: str  # 'tl', 'tr', 'bl', 'br'


@dataclass
class InterfaceLayout:
    """Complete layout specification for a Hoon file."""
    source_file: str
    elements: List[LayoutElement] = field(default_factory=list)
    background_color: str = '#000000'
    border_color: str = '#FF9900'
    title: str = ''
    optical_params: Dict = field(default_factory=dict)
    structural_features: Dict = field(default_factory=dict)


class InterfaceGenerator:
    """Generate interface layouts from Hoon structural features.
    
    Uses the validated LCARS quadrant system and optical parameters
    to position elements according to the Hylomorphic Optics framework.
    """
    
    # LCARS color system (from Pattern Library, empirically validated)
    ROLE_COLORS = {
        'standard_agent': '#FF9900',  # Orange — operations/lifecycle
        'gate': '#0099FF',            # Blue — science/functions
        'type': '#FF3333',            # Red — medical/definitions
        'utility': '#999999',         # Gray — neutral/utility
        'import': '#FFCC00',          # Gold — command/imports
        'http': '#CC3333',            # Dark red — security/network
    }
    
    # Standard Gall agent arms (empirically validated, 156 files)
    STANDARD_ARMS = {
        'on-init', 'on-save', 'on-load', 'on-poke', 'on-watch',
        'on-leave', 'on-peek', 'on-agent', 'on-arvo', 'on-fail',
    }
    
    def __init__(self):
        self.parser = HoonParser()
    
    def classify_arm(self, arm_name: str, position: int, total_arms: int) -> Tuple[str, float]:
        """Classify an arm and compute its significance.
        
        Returns (role, significance) where significance is 0-1.
        """
        if arm_name in self.STANDARD_ARMS:
            # Standard agent arms: lifecycle significance
            lifecycle_order = [
                'on-init', 'on-save', 'on-load', 'on-poke', 'on-watch',
                'on-leave', 'on-peek', 'on-agent', 'on-arvo', 'on-fail',
            ]
            if arm_name in lifecycle_order:
                idx = lifecycle_order.index(arm_name)
                sig = 1.0 - (idx / len(lifecycle_order)) * 0.3
            else:
                sig = 0.7
            return 'standard_agent', sig
        
        # Non-standard arms
        if arm_name.startswith('on-'):
            # Custom lifecycle hook
            return 'standard_agent', 0.6
        
        if arm_name in ('this', 'def'):
            # Core references
            return 'utility', 0.3
        
        # Position-based significance (first arm = most important)
        pos_sig = 1.0 - (position / max(total_arms, 1)) * 0.5
        
        # Gate or type?
        if arm_name.startswith('$'):
            return 'type', pos_sig * 0.8
        elif arm_name.startswith('+'):
            return 'utility', pos_sig * 0.6
        else:
            return 'gate', pos_sig
    
    def assign_quadrant(self, role: str, significance: float, position: int,
                       total_arms: int, quadrant_loads: Dict[str, int]) -> str:
        """Assign arm to quadrant using validated LCARS allocation.
        
        From Phase 0.2 validation:
        - Quadrant variance is 0.003 (balanced)
        - Function determines layout preference
        - Load-balancing across quadrants
        """
        # Critical/standard agent arms → top quadrants
        if role == 'standard_agent' and significance > 0.8:
            candidates = ['tl', 'tr']
        elif role == 'standard_agent':
            candidates = ['tl', 'tr', 'bl']
        elif role == 'gate':
            candidates = ['tl', 'tr', 'bl', 'br']
        elif role == 'type':
            candidates = ['bl', 'br']
        else:
            candidates = ['tl', 'tr', 'bl', 'br']
        
        # Load-balance: pick least-loaded quadrant
        return min(candidates, key=lambda q: quadrant_loads.get(q, 0))
    
    def generate_layout(self, hoon_file: str) -> InterfaceLayout:
        """Generate an interface layout from a Hoon file."""
        # Parse
        ast = self.parser.parse_file(hoon_file)
        features = self.parser.compute_significance_vector(ast)
        optical = self.parser.map_to_optical_parameters(features)
        
        layout = InterfaceLayout(
            source_file=hoon_file,
            title=f'Interface: {Path(hoon_file).stem}',
            optical_params=optical,
            structural_features=features,
        )
        
        arms = ast.arms
        if not arms:
            return layout
        
        total_arms = len(arms)
        quadrant_loads = {'tl': 0, 'tr': 0, 'bl': 0, 'br': 0}
        
        # Assign each arm to a quadrant and compute position
        for i, arm in enumerate(arms):
            role, significance = self.classify_arm(arm.name, i, total_arms)
            quadrant = self.assign_quadrant(role, significance, i, total_arms, quadrant_loads)
            quadrant_loads[quadrant] += 1
            
            # Compute position within quadrant
            load = quadrant_loads[quadrant]
            quad_positions = {
                'tl': (0, 0, 50, 50),
                'tr': (50, 0, 100, 50),
                'bl': (0, 50, 50, 100),
                'br': (50, 50, 100, 100),
            }
            qx1, qy1, qx2, qy2 = quad_positions[quadrant]
            
            # Stack elements within quadrant (top to bottom, significance-sorted)
            element_height = min(6, (qy2 - qy1) / max(quadrant_loads[quadrant], 1))
            y_pos = qy1 + 2 + (load - 1) * element_height
            
            # Width based on significance
            element_width = (qx2 - qx1 - 4) * (0.5 + significance * 0.5)
            
            element = LayoutElement(
                name=arm.name,
                x=qx1 + 2,
                y=y_pos,
                width=element_width,
                height=element_height - 1,
                color=self.ROLE_COLORS.get(role, '#999999'),
                role=role,
                significance=significance,
                quadrant=quadrant,
            )
            layout.elements.append(element)
        
        return layout
    
    def render_layout(self, layout: InterfaceLayout, output_path: str):
        """Render the layout to a PNG image."""
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        
        fig, ax = plt.subplots(1, 1, figsize=(12, 8), facecolor='#000000')
        ax.set_facecolor('#000000')
        
        # Draw quadrant boundaries (LCARS style)
        for x in [0, 50, 100]:
            ax.axvline(x=x, color='#FF9900', linewidth=0.5, alpha=0.3)
        for y in [0, 50, 100]:
            ax.axhline(y=y, color='#FF9900', linewidth=0.5, alpha=0.3)
        
        # Quadrant labels
        quad_labels = {
            'tl': (25, 2, 'PRIMARY'),
            'tr': (75, 2, 'SECONDARY'),
            'bl': (25, 52, 'REFERENCE'),
            'br': (75, 52, 'ANALYSIS'),
        }
        for qx, qy, label in quad_labels.values():
            ax.text(qx, qy, label, color='#FF9900', fontsize=7, alpha=0.5,
                   ha='center', va='top', fontfamily='monospace')
        
        # Draw elements
        for elem in layout.elements:
            # LCARS-style panel: rounded rectangle with label
            rect = patches.FancyBboxPatch(
                (elem.x, 100 - elem.y - elem.height),
                elem.width, elem.height,
                boxstyle='round,pad=0.3',
                facecolor=elem.color,
                alpha=0.7 + elem.significance * 0.3,
                edgecolor='white',
                linewidth=0.5,
            )
            ax.add_patch(rect)
            
            # Label
            ax.text(
                elem.x + 1, 100 - elem.y - elem.height / 2,
                elem.name,
                color='white',
                fontsize=max(6, min(10, int(elem.significance * 12))),
                fontweight='bold' if elem.significance > 0.7 else 'normal',
                fontfamily='monospace',
                va='center',
            )
        
        # Title
        ax.text(50, -3, layout.title, color='#FF9900', fontsize=14,
               ha='center', va='top', fontfamily='monospace', fontweight='bold')
        
        # Optical parameters
        opt = layout.optical_params
        info_text = (f'n={opt.get("refractive_index", 0):.3f}  '
                    f'complexity={opt.get("structural_complexity", 0):.3f}  '
                    f'arms={len(layout.elements)}')
        ax.text(50, 103, info_text, color='#999999', fontsize=9,
               ha='center', va='bottom', fontfamily='monospace')
        
        ax.set_xlim(-2, 102)
        ax.set_ylim(-5, 106)
        ax.set_aspect('equal')
        ax.axis('off')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, facecolor='#000000',
                   bbox_inches='tight', pad_inches=0.5)
        plt.close()
        
        print(f'Layout saved to {output_path}')


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Phase 0.3 Proof of Concept')
    parser.add_argument('hoon_file', help='Hoon source file to render')
    parser.add_argument('--output', '-o', default='layout.png', help='Output PNG file')
    args = parser.parse_args()
    
    gen = InterfaceGenerator()
    layout = gen.generate_layout(args.hoon_file)
    gen.render_layout(layout, args.output)
    
    print(f'\nSource: {layout.source_file}')
    print(f'Elements: {len(layout.elements)}')
    print(f'Optical: n={layout.optical_params.get("refractive_index", 0):.3f}, '
          f'complexity={layout.optical_params.get("structural_complexity", 0):.3f}')
    print()
    print('Element map:')
    for elem in layout.elements:
        print(f'  [{elem.quadrant}] {elem.name:<25} role={elem.role:<15} '
              f'sig={elem.significance:.2f} color={elem.color}')


if __name__ == '__main__':
    main()
