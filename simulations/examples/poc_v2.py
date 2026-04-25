#!/usr/bin/env python3
"""Phase 0.3 C v2: Enhanced Interface Generation with Semantic Understanding

Takes a Hoon file, classifies arms by semantic role, infers visual forms
from marks and scry paths, and generates a layout with actual visual
elements (not just text labels).

Usage:
    python3 poc_v2.py <hoon_file> [--output layout.png]
"""

import sys
import os
import re
import json
import math
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional

sys.path.insert(0, str(Path(__file__).parent))
from hoon_ast_parser import HoonParser


# ─── Semantic Classification ─────────────────────────────────────────────────

VISUAL_FORMS = {
    'feed':       {'icon': '≡', 'color': '#FF9900', 'shape': 'list'},
    'editor':     {'icon': '✎', 'color': '#0099FF', 'shape': 'rect'},
    'board':      {'icon': '▦', 'color': '#FF3333', 'shape': 'grid'},
    'card':       {'icon': '◫', 'color': '#8A2BE2', 'shape': 'card'},
    'chart':      {'icon': '◰', 'color': '#00FFFF', 'shape': 'chart'},
    'map':        {'icon': '⊕', 'color': '#00FF00', 'shape': 'map'},
    'button':     {'icon': '▣', 'color': '#FFD700', 'shape': 'pill'},
    'input':      {'icon': '▭', 'color': '#FFD700', 'shape': 'field'},
    'nav':        {'icon': '☰', 'color': '#999999', 'shape': 'sidebar'},
    'status':     {'icon': '◉', 'color': '#00FF00', 'shape': 'indicator'},
    'list':       {'icon': '▤', 'color': '#FF9900', 'shape': 'list'},
    'graph':      {'icon': '◳', 'color': '#00FFFF', 'shape': 'chart'},
    'unknown':    {'icon': '▪', 'color': '#666666', 'shape': 'rect'},
}


@dataclass
class SemanticArm:
    """An arm with semantic classification."""
    name: str
    structural_role: str  # standard_agent, gate, type, utility
    semantic_role: str    # input_handler, data_query, subscription, display, utility
    visual_form: str      # feed, editor, board, card, chart, etc.
    data_type: str        # text, json, list, board, image, etc.
    significance: float
    quadrant: str
    x: float = 0
    y: float = 0
    w: float = 0
    h: float = 0


def classify_arm_semantics(arm_name: str, arm_index: int, total_arms: int,
                           file_code: str) -> Tuple[str, str, str]:
    """Classify an arm by its semantic role and infer visual form.
    
    Returns (semantic_role, visual_form, data_type)
    """
    # Standard agent arms — classify by lifecycle role
    lifecycle_roles = {
        'on-init':    ('utility', 'status', 'json'),
        'on-save':    ('utility', 'status', 'json'),
        'on-load':    ('utility', 'status', 'json'),
        'on-poke':    ('input_handler', 'input', 'text'),
        'on-watch':   ('subscription', 'feed', 'json'),
        'on-leave':   ('utility', 'status', 'json'),
        'on-peek':    ('data_query', 'card', 'json'),
        'on-agent':   ('display', 'feed', 'json'),
        'on-arvo':    ('utility', 'status', 'json'),
        'on-fail':    ('utility', 'status', 'text'),
    }
    
    if arm_name in lifecycle_roles:
        return lifecycle_roles[arm_name]
    
    # Heuristic classification based on name patterns
    name_lower = arm_name.lower()
    
    # Input handlers
    if any(w in name_lower for w in ['poke', 'input', 'submit', 'send', 'post', 'create', 'write', 'edit', 'update', 'save', 'draft', 'publish']):
        return ('input_handler', 'editor', 'text')
    
    # Data queries
    if any(w in name_lower for w in ['get', 'fetch', 'query', 'find', 'search', 'lookup', 'list', 'retrieve']):
        if 'list' in name_lower or 'all' in name_lower:
            return ('data_query', 'list', 'json')
        return ('data_query', 'card', 'json')
    
    # Display/rendering
    if any(w in name_lower for w in ['render', 'display', 'show', 'view', 'draw', 'paint', 'format', 'print']):
        return ('display', 'card', 'text')
    
    # Subscriptions/feeds
    if any(w in name_lower for w in ['watch', 'subscribe', 'listen', 'stream', 'feed', 'update', 'notify', 'event']):
        return ('subscription', 'feed', 'json')
    
    # Game/board logic
    if any(w in name_lower for w in ['move', 'board', 'play', 'turn', 'game', 'piece', 'check', 'mate', 'valid']):
        return ('input_handler', 'board', 'json')
    
    # Map/visualization
    if any(w in name_lower for w in ['map', 'chart', 'plot', 'graph', 'starmap', 'navigate', 'coordinate']):
        return ('display', 'map', 'json')
    
    # State management
    if any(w in name_lower for w in ['state', 'migrate', 'upgrade', 'transition', 'convert']):
        return ('utility', 'status', 'json')
    
    # Parsing
    if any(w in name_lower for w in ['parse', 'decode', 'encode', 'convert', 'marshal']):
        return ('utility', 'card', 'json')
    
    # Default: utility
    return ('utility', 'card', 'json')


def infer_app_type(arms: List[dict], file_code: str) -> str:
    """Infer what kind of application this is from its arms."""
    code_lower = file_code.lower()
    arm_names = ' '.join(a['name'] for a in arms).lower()
    
    if 'chess' in code_lower or 'move' in arm_names or 'board' in arm_names:
        return 'chess'
    if 'blog' in code_lower or 'draft' in arm_names or 'publish' in arm_names or 'post' in arm_names:
        return 'blog'
    if 'rumor' in code_lower or 'gossip' in code_lower or 'feed' in arm_names:
        return 'social'
    if 'astrolabe' in code_lower or 'starmap' in code_lower or 'star' in arm_names:
        return 'identity'
    if 'mcp' in code_lower or 'tool' in arm_names or 'server' in arm_names:
        return 'tool_dispatch'
    
    return 'generic'


class EnhancedInterfaceGenerator:
    """Generate semantically-aware interface layouts from Hoon files."""
    
    STANDARD_ARMS = {
        'on-init', 'on-save', 'on-load', 'on-poke', 'on-watch',
        'on-leave', 'on-peek', 'on-agent', 'on-arvo', 'on-fail',
    }
    
    def __init__(self):
        self.parser = HoonParser()
    
    def classify_structural_role(self, arm_name: str) -> Tuple[str, float]:
        if arm_name in self.STANDARD_ARMS:
            return 'standard_agent', 0.8
        if arm_name.startswith('on-'):
            return 'standard_agent', 0.6
        if arm_name in ('this', 'def'):
            return 'utility', 0.3
        if arm_name.startswith('$'):
            return 'type', 0.7
        return 'gate', 0.5
    
    def assign_quadrant(self, semantic_role: str, significance: float,
                       quadrant_loads: Dict[str, int]) -> str:
        if semantic_role in ('input_handler', 'display') and significance > 0.7:
            candidates = ['tl', 'tr']
        elif semantic_role == 'subscription':
            candidates = ['tr', 'br']
        elif semantic_role == 'data_query':
            candidates = ['tl', 'bl']
        elif semantic_role == 'input_handler':
            candidates = ['bl', 'br']
        else:
            candidates = ['tl', 'tr', 'bl', 'br']
        return min(candidates, key=lambda q: quadrant_loads.get(q, 0))
    
    def generate_layout(self, hoon_file: str) -> Dict:
        ast = self.parser.parse_file(hoon_file)
        features = self.parser.compute_significance_vector(ast)
        optical = self.parser.map_to_optical_parameters(features)
        
        with open(hoon_file) as f:
            file_code = f.read()
        
        arms = ast.arms
        if not arms:
            return {'error': 'no arms'}
        
        total_arms = len(arms)
        quadrant_loads = {'tl': 0, 'tr': 0, 'bl': 0, 'br': 0}
        
        # Classify each arm semantically
        classified_arms = []
        for i, arm in enumerate(arms):
            struct_role, significance = self.classify_structural_role(arm.name)
            sem_role, visual_form, data_type = classify_arm_semantics(
                arm.name, i, total_arms, file_code
            )
            quadrant = self.assign_quadrant(sem_role, significance, quadrant_loads)
            quadrant_loads[quadrant] += 1
            
            classified_arms.append(SemanticArm(
                name=arm.name,
                structural_role=struct_role,
                semantic_role=sem_role,
                visual_form=visual_form,
                data_type=data_type,
                significance=significance,
                quadrant=quadrant,
            ))
        
        app_type = infer_app_type(
            [{'name': a.name} for a in classified_arms],
            file_code
        )
        
        return {
            'file': hoon_file,
            'app_type': app_type,
            'arms': classified_arms,
            'optical': optical,
            'features': features,
            'quadrant_loads': quadrant_loads,
        }
    
    def render_layout(self, layout: Dict, output_path: str):
        """Render a semantically-aware layout."""
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
        
        # Make patches available to helper methods
        global patches
        patches = mpatches
        
        arms = layout['arms']
        app_type = layout['app_type']
        optical = layout['optical']
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 10), facecolor='#000000')
        ax.set_facecolor('#000000')
        
        # ─── App-specific rendering ─────────────────────────
        
        if app_type == 'chess':
            self._render_chess(ax, arms, optical)
        elif app_type == 'blog':
            self._render_blog(ax, arms, optical)
        elif app_type == 'social':
            self._render_social(ax, arms, optical)
        elif app_type == 'identity':
            self._render_identity(ax, arms, optical)
        elif app_type == 'tool_dispatch':
            self._render_tool_dispatch(ax, arms, optical)
        else:
            self._render_generic(ax, arms, optical)
        
        # Title bar
        fname = Path(layout['file']).stem
        ax.text(50, -2, f'%{fname}', color='#FF9900', fontsize=16,
               ha='center', va='top', fontfamily='monospace', fontweight='bold')
        ax.text(50, 102, f'n={optical["refractive_index"]:.3f} | {len(arms)} arms | {app_type}',
               color='#666666', fontsize=8, ha='center', va='bottom', fontfamily='monospace')
        
        ax.set_xlim(-5, 105)
        ax.set_ylim(-5, 105)
        ax.set_aspect('equal')
        ax.axis('off')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, facecolor='#000000', bbox_inches='tight', pad_inches=0.3)
        plt.close()
        print(f'Layout saved to {output_path}')
    
    def _render_chess(self, ax, arms, optical):
        """Render chess app — board + move list + player info."""
        # Chess board (left side)
        board_rect = patches.FancyBboxPatch((5, 10), 55, 80, boxstyle='round,pad=1',
            facecolor='#1a1a2e', edgecolor='#FF9900', linewidth=2)
        ax.add_patch(board_rect)
        
        # Grid lines
        for i in range(9):
            ax.plot([8 + i*6.25, 8 + i*6.25], [15, 85], color='#333333', linewidth=0.5)
            ax.plot([8, 58], [15 + i*8.75, 15 + i*8.75], color='#333333', linewidth=0.5)
        
        ax.text(32, 8, 'GAME BOARD', color='#FF9900', fontsize=9, ha='center',
               fontfamily='monospace', fontweight='bold')
        
        # Move list (right side)
        self._draw_panel(ax, 65, 10, 30, 40, 'MOVES', '#0099FF')
        move_arms = [a for a in arms if 'move' in a.name or 'check' in a.name or 'valid' in a.name]
        for i, arm in enumerate(move_arms[:8]):
            ax.text(67, 18 + i*4, f'{arm.name}', color='white', fontsize=7, fontfamily='monospace')
        
        # Player info (right bottom)
        self._draw_panel(ax, 65, 55, 30, 35, 'PLAYERS', '#FF3333')
        
        # Status bar
        input_arms = [a for a in arms if a.semantic_role == 'input_handler']
        for i, arm in enumerate(input_arms[:3]):
            self._draw_button(ax, 67 + i*9.5, 92, 8, 4, arm.name[:8], '#FFD700')
    
    def _render_blog(self, ax, arms, optical):
        """Render blog app — sidebar + editor + post list."""
        # Sidebar (left)
        self._draw_panel(ax, 3, 5, 18, 90, 'BLOG', '#FF9900')
        nav_items = ['Published', 'Drafts', 'Themes', 'Settings']
        for i, item in enumerate(nav_items):
            color = '#FF9900' if i == 0 else '#666666'
            ax.text(5, 18 + i*7, f'● {item}', color=color, fontsize=9, fontfamily='monospace')
        
        # Editor area (center)
        self._draw_panel(ax, 24, 5, 50, 70, 'EDITOR', '#0099FF')
        ax.text(26, 15, 'Title', color='#333333', fontsize=10, fontfamily='monospace',
               bbox=dict(boxstyle='round', facecolor='#333333', pad=0.3))
        for i in range(12):
            ax.plot([26, 70], [22 + i*4.5, 22 + i*4.5], color='#333333', linewidth=0.3)
        
        # Action buttons
        edit_arms = [a for a in arms if a.semantic_role == 'input_handler']
        for i, arm in enumerate(edit_arms[:3]):
            self._draw_button(ax, 24 + i*17, 78, 14, 5, arm.name[:12], '#0099FF')
        
        # Post list (right)
        self._draw_panel(ax, 77, 5, 20, 90, 'POSTS', '#8A2BE2')
        query_arms = [a for a in arms if a.semantic_role == 'data_query']
        for i, arm in enumerate(query_arms[:10]):
            ax.text(79, 15 + i*8, f'{arm.name[:15]}', color='white', fontsize=7, fontfamily='monospace')
    
    def _render_social(self, ax, arms, optical):
        """Render social/gossip app — input + feed."""
        # Input area (top)
        self._draw_panel(ax, 5, 5, 90, 15, 'POST', '#FF9900')
        ax.text(8, 12, 'i heard the strangest thing...', color='#666666', fontsize=9,
               fontfamily='monospace', fontstyle='italic')
        self._draw_button(ax, 80, 8, 12, 6, 'SEND', '#FFD700')
        
        # Feed (main area)
        self._draw_panel(ax, 5, 23, 90, 72, 'FEED', '#0099FF')
        
        # Sample posts
        posts = [
            ('~zod', 'has anyone tried the new groups update?', '2m'),
            ('~bus', 'the chess app is broken again lol', '5m'),
            ('~nec', 'i heard rumors about a new desk', '12m'),
            ('~doz-gal', 'landscape is so slow today', '18m'),
            ('~binz', 'anyone selling a planet?', '25m'),
        ]
        for i, (user, text, time) in enumerate(posts):
            y = 30 + i*12
            ax.text(8, y, user, color='#FF9900', fontsize=8, fontfamily='monospace', fontweight='bold')
            ax.text(8, y+4, text[:60], color='white', fontsize=8, fontfamily='monospace')
            ax.text(85, y, time, color='#666666', fontsize=7, fontfamily='monospace')
        
        # Status
        sub_arms = [a for a in arms if a.semantic_role == 'subscription']
        ax.text(50, 97, f'Live feed | {len(sub_arms)} subscriptions', color='#666666',
               fontsize=7, ha='center', fontfamily='monospace')
    
    def _render_identity(self, ax, arms, optical):
        """Render identity/ship management — starmap + point details."""
        # Starmap (left)
        self._draw_panel(ax, 5, 5, 55, 90, 'STAR CHART', '#00FF00')
        
        # Grid with dots
        for i in range(10):
            for j in range(10):
                x = 10 + i*5
                y = 15 + j*7
                size = 2 if (i+j) % 3 == 0 else 1
                ax.plot(x, y, 'o', color='#00FF00', markersize=size, alpha=0.3)
        
        # Highlighted points
        ax.plot(25, 40, 'o', color='#FFD700', markersize=8)
        ax.plot(40, 30, 'o', color='#FF9900', markersize=6)
        ax.plot(15, 60, 'o', color='#0099FF', markersize=5)
        
        # Point details (right)
        self._draw_panel(ax, 65, 5, 30, 45, 'POINT DETAILS', '#8A2BE2')
        ax.text(68, 18, '~zod', color='#FFD700', fontsize=14, fontfamily='monospace', fontweight='bold')
        ax.text(68, 25, 'Galaxy', color='#666666', fontsize=8, fontfamily='monospace')
        ax.text(68, 32, 'Spawned: 256 stars', color='white', fontsize=8, fontfamily='monospace')
        ax.text(68, 38, 'Network: active', color='#00FF00', fontsize=8, fontfamily='monospace')
        
        # Search (right bottom)
        self._draw_panel(ax, 65, 55, 30, 40, 'SEARCH', '#FF9900')
        ax.text(68, 65, '🔍 Search ships...', color='#666666', fontsize=8, fontfamily='monospace')
        
        query_arms = [a for a in arms if a.semantic_role == 'data_query']
        for i, arm in enumerate(query_arms[:5]):
            ax.text(68, 73 + i*4, arm.name[:20], color='white', fontsize=7, fontfamily='monospace')
    
    def _render_tool_dispatch(self, ax, arms, optical):
        """Render tool dispatch server — registry + request/response."""
        # Tool registry (left)
        self._draw_panel(ax, 5, 5, 45, 90, 'TOOL REGISTRY', '#0099FF')
        
        tool_arms = [a for a in arms if a.name not in self.STANDARD_ARMS and not a.name.startswith('on-')]
        for i, arm in enumerate(tool_arms[:12]):
            y = 15 + i*6
            form = VISUAL_FORMS.get(arm.visual_form, VISUAL_FORMS['unknown'])
            ax.text(8, y, f'{form["icon"]} {arm.name[:25]}', color=form['color'],
                   fontsize=8, fontfamily='monospace')
        
        # Request/Response (right)
        self._draw_panel(ax, 55, 5, 40, 45, 'REQUEST', '#FFD700')
        ax.text(58, 18, 'Method: tools/call', color='white', fontsize=8, fontfamily='monospace')
        ax.text(58, 25, 'Tool: get-file', color='#0099FF', fontsize=8, fontfamily='monospace')
        ax.text(58, 32, 'Args: {desk, path}', color='#666666', fontsize=8, fontfamily='monospace')
        
        self._draw_panel(ax, 55, 55, 40, 40, 'RESPONSE', '#00FF00')
        ax.text(58, 68, 'Status: success', color='#00FF00', fontsize=8, fontfamily='monospace')
        ax.text(58, 75, 'Content: (file data)', color='white', fontsize=8, fontfamily='monospace')
        
        # Status
        self._draw_panel(ax, 55, 97, 40, 3, '', '#666666')
        std_arms = [a for a in arms if a.structural_role == 'standard_agent']
        ax.text(58, 99, f'{len(std_arms)} lifecycle | {len(tool_arms)} tools | active',
               color='#666666', fontsize=7, fontfamily='monospace')
    
    def _render_generic(self, ax, arms, optical):
        """Render generic app — quadrant layout with visual forms."""
        quad_bounds = {
            'tl': (3, 3, 48, 48),
            'tr': (52, 3, 97, 48),
            'bl': (3, 52, 48, 97),
            'br': (52, 52, 97, 97),
        }
        quad_labels = {'tl': 'PRIMARY', 'tr': 'SECONDARY', 'bl': 'REFERENCE', 'br': 'ANALYSIS'}
        
        for q, (x1, y1, x2, y2) in quad_bounds.items():
            ax.add_patch(patches.FancyBboxPatch((x1, y1), x2-x1, y2-y1,
                boxstyle='round,pad=0.5', facecolor='#111111', edgecolor='#FF9900',
                linewidth=0.5, alpha=0.5))
            ax.text((x1+x2)/2, y1+2, quad_labels[q], color='#FF9900', fontsize=7,
                   ha='center', fontfamily='monospace', alpha=0.5)
        
        quadrant_arms = {'tl': [], 'tr': [], 'bl': [], 'br': []}
        for arm in arms:
            quadrant_arms[arm.quadrant].append(arm)
        
        for q, qarms in quadrant_arms.items():
            x1, y1, x2, y2 = quad_bounds[q]
            for i, arm in enumerate(qarms[:8]):
                form = VISUAL_FORMS.get(arm.visual_form, VISUAL_FORMS['unknown'])
                y = y1 + 8 + i * 5
                if y > y2 - 3:
                    break
                ax.text(x1 + 3, y, f'{form["icon"]} {arm.name[:20]}',
                       color=form['color'], fontsize=7, fontfamily='monospace')
    
    def _draw_panel(self, ax, x, y, w, h, title, color):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h,
            boxstyle='round,pad=0.5', facecolor='#111111', edgecolor=color,
            linewidth=1, alpha=0.8))
        if title:
            ax.text(x + w/2, y + 2, title, color=color, fontsize=8,
                   ha='center', fontfamily='monospace', fontweight='bold')
    
    def _draw_button(self, ax, x, y, w, h, text, color):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h,
            boxstyle='round,pad=0.3', facecolor=color, alpha=0.8))
        ax.text(x + w/2, y + h/2, text, color='#000000', fontsize=7,
               ha='center', va='center', fontfamily='monospace', fontweight='bold')


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Phase 0.3 C v2: Enhanced POC')
    parser.add_argument('hoon_file', help='Hoon source file')
    parser.add_argument('--output', '-o', default='layout_v2.png', help='Output PNG')
    args = parser.parse_args()
    
    gen = EnhancedInterfaceGenerator()
    layout = gen.generate_layout(args.hoon_file)
    gen.render_layout(layout, args.output)
    
    print(f'\nSource: {layout["file"]}')
    print(f'App type: {layout["app_type"]}')
    print(f'Arms: {len(layout["arms"])}')
    
    # Show semantic classification
    roles = {}
    forms = {}
    for arm in layout['arms']:
        roles[arm.semantic_role] = roles.get(arm.semantic_role, 0) + 1
        forms[arm.visual_form] = forms.get(arm.visual_form, 0) + 1
    
    print(f'\nSemantic roles: {roles}')
    print(f'Visual forms: {forms}')


if __name__ == '__main__':
    main()
