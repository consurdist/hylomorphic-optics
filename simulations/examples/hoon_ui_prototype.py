"""
Phase 0.4 Prototype: Hoon UI Generator

Uses structural analysis + API surface detection to generate UI layouts
from Hoon source code. No hand-coding — purely imperative from code structure.

Approach:
1. Parse Hoon file → extract arms with semantic classification
2. Compute arm significance from structural features
3. Map to LCARS-inspired quadrant layout
4. Render as image

Date: 2026-04-30
"""

import os
import re
import sys
import json
import math
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

# Pillow for rendering
from PIL import Image, ImageDraw, ImageFont


# === Semantic Classification ===

@dataclass
class ArmProfile:
    """Semantic profile for a Hoon arm."""
    name: str
    line_num: int = 0
    body_lines: int = 0
    
    # Semantic classification
    category: str = "unknown"  # lifecycle, data, action, navigation, subscription, rendering, utility
    ui_role: str = "none"      # display, input, navigation, live, background
    
    # Structural features
    significance: float = 0.0  # structural importance (0-1)
    complexity: float = 0.0    # body complexity
    
    # API surface signals
    is_poke_handler: bool = False
    is_peek_handler: bool = False
    is_watch_handler: bool = False
    has_json_output: bool = False
    has_html_output: bool = False
    handles_mark: Optional[str] = None
    peek_path: Optional[str] = None


# Standard Gall agent lifecycle arms and their significance
STANDARD_ARMS = {
    'on-init':   ('lifecycle', 0.9),
    'on-load':   ('lifecycle', 0.7),
    'on-save':   ('lifecycle', 0.5),
    'on-poke':   ('action', 1.0),
    'on-watch':  ('subscription', 0.8),
    'on-leave':  ('subscription', 0.3),
    'on-peek':   ('data', 0.9),
    'on-agent':  ('subscription', 0.7),
    'on-arvo':   ('lifecycle', 0.4),
    'on-fail':   ('lifecycle', 0.3),
}

# Pattern-based classification for custom arms
CATEGORY_PATTERNS = [
    # Data access
    (r'^get-', 'data', 'display'),
    (r'^fetch-', 'data', 'display'),
    (r'^query-', 'data', 'display'),
    (r'^read-', 'data', 'display'),
    (r'^scry', 'data', 'display'),
    
    # Actions
    (r'^do-', 'action', 'input'),
    (r'^put-', 'action', 'input'),
    (r'^set-', 'action', 'input'),
    (r'^make-', 'action', 'input'),
    (r'^send-', 'action', 'input'),
    (r'^handle-', 'action', 'input'),
    (r'^run-', 'action', 'input'),
    
    # Navigation
    (r'^search-', 'navigation', 'navigation'),
    (r'^find-', 'navigation', 'navigation'),
    (r'^list-', 'navigation', 'navigation'),
    
    # Rendering / UI cards
    (r'-card$', 'rendering', 'display'),
    (r'-patch$', 'rendering', 'display'),
    (r'^ug-', 'rendering', 'display'),
    
    # State management
    (r'^on-naive', 'data', 'background'),
    (r'^is-', 'data', 'background'),
    (r'^probable-', 'data', 'background'),
    
    # Subscriptions
    (r'-event$', 'subscription', 'live'),
    (r'-diff$', 'subscription', 'live'),
]


def classify_arm(name: str) -> Tuple[str, str, float]:
    """
    Classify a Hoon arm semantically.
    Returns (category, ui_role, base_significance).
    """
    # Check standard arms first
    if name in STANDARD_ARMS:
        cat, sig = STANDARD_ARMS[name]
        role = {
            'lifecycle': 'background',
            'action': 'input',
            'subscription': 'live',
            'data': 'display',
        }.get(cat, 'background')
        return cat, role, sig
    
    # Pattern matching for custom arms
    for pattern, category, role in CATEGORY_PATTERNS:
        if re.match(pattern, name):
            # Significance by category
            sig = {
                'data': 0.7,
                'action': 0.8,
                'navigation': 0.6,
                'rendering': 0.9,
                'subscription': 0.5,
            }.get(category, 0.3)
            return category, role, sig
    
    # Default: utility arm
    return 'utility', 'background', 0.2


def detect_api_surface(source: str, arm_name: str) -> Dict:
    """Detect API surface signals for a specific arm."""
    signals = {}
    
    # Find arm body
    pattern = rf'\+\+{re.escape(arm_name)}\s*\n((?:[^\+].*\n)*)'
    match = re.search(pattern, source)
    if not match:
        return signals
    
    body = match.group(1)
    
    # Poke handler
    if arm_name == 'on-poke':
        marks = re.findall(r'%(\w[\w-]+)', body)
        if marks:
            signals['poke_marks'] = marks
    
    # Peek handler  
    if arm_name == 'on-peek':
        paths = re.findall(r'[%/]([xgyz])\s+', body)
        if paths:
            signals['peek_paths'] = paths
    
    # JSON output
    if 'enjs:format' in body or 'pairs:enjs' in body or 'application/json' in body:
        signals['json_output'] = True
    
    # HTML output
    if 'manx' in body or 'give-simple-payload' in body:
        signals['html_output'] = True
    
    # Card generation
    if '%give' in body or '%pass' in body or '%slip' in body:
        signals['generates_cards'] = True
    
    return signals


def analyze_hoon_file(filepath: str) -> List[ArmProfile]:
    """Analyze a Hoon file and produce arm profiles."""
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        source = f.read()
    
    lines = source.split('\n')
    arms = []
    
    # Find all arm definitions
    arm_pattern = re.compile(r'^\+\+\s+(\S+)')
    current_arm = None
    arm_start = 0
    
    for i, line in enumerate(lines):
        match = arm_pattern.match(line)
        if match:
            # Save previous arm
            if current_arm:
                body_lines = i - arm_start - 1
                current_arm.body_lines = body_lines
                current_arm.complexity = min(body_lines / 20.0, 1.0)
                
                # Detect API surface
                api = detect_api_surface(source, current_arm.name)
                current_arm.is_poke_handler = current_arm.name == 'on-poke' or bool(api.get('poke_marks'))
                current_arm.is_peek_handler = current_arm.name == 'on-peek' or bool(api.get('peek_paths'))
                current_arm.is_watch_handler = current_arm.name == 'on-watch'
                current_arm.has_json_output = api.get('json_output', False)
                current_arm.has_html_output = api.get('html_output', False)
                if api.get('poke_marks'):
                    current_arm.handles_mark = api['poke_marks'][0]
                if api.get('peek_paths'):
                    current_arm.peek_path = api['peek_paths'][0]
            
            # Start new arm
            name = match.group(1)
            cat, role, sig = classify_arm(name)
            current_arm = ArmProfile(
                name=name,
                line_num=i + 1,
                category=cat,
                ui_role=role,
                significance=sig,
            )
            arm_start = i
            arms.append(current_arm)
    
    # Last arm
    if current_arm:
        current_arm.body_lines = len(lines) - arm_start - 1
        current_arm.complexity = min(current_arm.body_lines / 20.0, 1.0)
    
    return arms


# === Layout Engine ===

@dataclass
class LayoutElement:
    """A UI element in the generated layout."""
    arm: ArmProfile
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0
    color: Tuple[int, int, int] = (0, 0, 0)
    label: str = ""


# LCARS-inspired color palette
COLORS = {
    'lifecycle':    (255, 153, 0),    # Orange
    'data':         (153, 102, 255),  # Purple
    'action':       (255, 51, 51),    # Red
    'navigation':   (51, 204, 255),   # Cyan
    'subscription': (255, 204, 0),    # Gold
    'rendering':    (0, 204, 153),    # Teal
    'utility':      (153, 153, 153),  # Gray
    'background':   (51, 51, 51),     # Dark gray
}

# UI role → quadrant mapping
# Q0: top-left (navigation)
# Q1: top-right (primary display)
# Q2: bottom-left (input/actions)
# Q3: bottom-right (secondary/live)
QUADRANT_MAP = {
    'navigation': 0,
    'display': 1,
    'input': 2,
    'live': 3,
    'background': -1,  # floats to smallest available
}


def assign_quadrants(arms: List[ArmProfile]) -> Dict[int, List[ArmProfile]]:
    """Assign arms to quadrants based on UI role."""
    quadrants = {0: [], 1: [], 2: [], 3: []}
    
    # Sort by significance (highest first)
    sorted_arms = sorted(arms, key=lambda a: a.significance, reverse=True)
    
    for arm in sorted_arms:
        q = QUADRANT_MAP.get(arm.ui_role, -1)
        if q == -1:
            # Assign to smallest quadrant
            q = min(quadrants.keys(), key=lambda k: len(quadrants[k]))
        quadrants[q].append(arm)
    
    return quadrants


def compute_layout(arms: List[ArmProfile], canvas_w: int, canvas_h: int,
                    margin: int = 40, gap: int = 8) -> List[LayoutElement]:
    """Compute spatial layout for arms in LCARS quadrant style."""
    
    quadrants = assign_quadrants(arms)
    elements = []
    
    # Quadrant bounds
    mid_x = canvas_w // 2
    mid_y = canvas_h // 2
    
    q_bounds = {
        0: (margin, margin, mid_x - gap, mid_y - gap),           # top-left
        1: (mid_x + gap, margin, canvas_w - margin, mid_y - gap), # top-right
        2: (margin, mid_y + gap, mid_x - gap, canvas_h - margin), # bottom-left
        3: (mid_x + gap, mid_y + gap, canvas_w - margin, canvas_h - margin), # bottom-right
    }
    
    for q_idx, q_arms in quadrants.items():
        if not q_arms:
            continue
        
        x0, y0, x1, y1 = q_bounds[q_idx]
        q_w = x1 - x0
        q_h = y1 - y0
        
        # Layout arms within quadrant
        # Sort by significance (largest first)
        sorted_q = sorted(q_arms, key=lambda a: a.significance, reverse=True)
        
        # Use a grid layout proportional to significance
        n = len(sorted_q)
        if n == 0:
            continue
        
        # Calculate rows and columns
        if n <= 2:
            rows, cols = 1, n
        elif n <= 4:
            rows, cols = 2, 2
        elif n <= 6:
            rows, cols = 2, 3
        elif n <= 9:
            rows, cols = 3, 3
        else:
            cols = math.ceil(math.sqrt(n))
            rows = math.ceil(n / cols)
        
        cell_w = (q_w - gap * (cols - 1)) // cols
        cell_h = (q_h - gap * (rows - 1)) // rows
        
        for i, arm in enumerate(sorted_q):
            row = i // cols
            col = i % cols
            
            # Size proportional to significance
            base_w = cell_w
            base_h = cell_h
            scale = 0.5 + arm.significance * 0.5  # 50-100% of cell
            w = int(base_w * scale)
            h = int(base_h * scale)
            
            # Position centered in cell
            cx = x0 + col * (cell_w + gap) + cell_w // 2
            cy = y0 + row * (cell_h + gap) + cell_h // 2
            ex = cx - w // 2
            ey = cy - h // 2
            
            color = COLORS.get(arm.category, COLORS['utility'])
            
            elements.append(LayoutElement(
                arm=arm,
                x=max(x0, ex),
                y=max(y0, ey),
                width=min(w, x1 - max(x0, ex)),
                height=min(h, y1 - max(y0, ey)),
                color=color,
                label=arm.name,
            ))
    
    return elements


# === Rendering ===

def render_layout(elements: List[LayoutElement], app_name: str,
                   canvas_w: int = 800, canvas_h: int = 600) -> Image.Image:
    """Render the layout as an LCARS-inspired image."""
    
    # Create canvas
    bg_color = (0, 0, 0)
    img = Image.new('RGB', (canvas_w, canvas_h), bg_color)
    draw = ImageDraw.Draw(img)
    
    # LCARS frame
    frame_color = (255, 153, 0)  # Orange
    frame_w = 8
    
    # Top frame
    draw.rectangle([0, 0, canvas_w, frame_w], fill=frame_color)
    # Bottom frame
    draw.rectangle([0, canvas_h - frame_w, canvas_w, canvas_h], fill=frame_color)
    # Left frame
    draw.rectangle([0, 0, frame_w, canvas_h], fill=frame_color)
    # Right frame
    draw.rectangle([canvas_w - frame_w, 0, canvas_w, canvas_h], fill=frame_color)
    
    # Quadrant dividers
    mid_x = canvas_w // 2
    mid_y = canvas_h // 2
    div_color = (100, 100, 100)
    draw.line([(mid_x, frame_w), (mid_x, canvas_h - frame_w)], fill=div_color, width=2)
    draw.line([(frame_w, mid_y), (canvas_w - frame_w, mid_y)], fill=div_color, width=2)
    
    # Quadrant labels
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except:
        font = ImageFont.load_default()
        font_title = font
    
    q_labels = {0: 'NAV', 1: 'DISPLAY', 2: 'INPUT', 3: 'LIVE/SUB'}
    for q_idx, label in q_labels.items():
        qx = mid_x // 2 if q_idx in [0, 2] else mid_x + mid_x // 2
        qy = 20 if q_idx in [0, 1] else mid_y + 15
        draw.text((qx, qy), label, fill=(200, 200, 200), font=font, anchor="mt")
    
    # App title
    draw.text((mid_x, canvas_h - 25), f"%{app_name}", fill=frame_color, font=font_title, anchor="mb")
    
    # Draw elements
    for elem in elements:
        if elem.width < 4 or elem.height < 4:
            continue
        
        # Element background
        x0, y0 = elem.x, elem.y
        x1, y1 = elem.x + elem.width, elem.y + elem.height
        
        # Semi-transparent effect via darker color
        bg = tuple(max(0, c - 100) for c in elem.color)
        draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
        
        # Label
        if elem.width > 30 and elem.height > 20:
            # Truncate label
            label = elem.label
            if len(label) > elem.width // 7:
                label = label[:elem.width // 7 - 1] + ".."
            
            try:
                text_bbox = draw.textbbox((0, 0), label, font=font)
                tw = text_bbox[2] - text_bbox[0]
                th = text_bbox[3] - text_bbox[1]
                
                tx = x0 + (elem.width - tw) // 2
                ty = y0 + (elem.height - th) // 2
                
                if ty >= y0 + 2 and ty + th <= y1 - 2:
                    draw.text((tx, ty), label, fill=(255, 255, 255), font=font)
            except:
                pass
        
        # Significance indicator (dot in corner)
        if elem.arm.significance > 0.7:
            dot_r = 4
            draw.ellipse([x1 - dot_r*2 - 2, y0 + 2, x1 - 2, y0 + dot_r*2 + 2],
                        fill=(255, 255, 255))
    
    return img


# === Main Pipeline ===

def generate_ui_from_hoon(filepath: str, app_name: str = None,
                           output_dir: str = None) -> Dict:
    """
    Generate a UI layout from a Hoon source file.
    
    Returns dict with layout data and saves rendered image.
    """
    if app_name is None:
        app_name = os.path.splitext(os.path.basename(filepath))[0]
    
    # 1. Analyze
    arms = analyze_hoon_file(filepath)
    if not arms:
        return {'error': f'No arms found in {filepath}'}
    
    # 2. Classify and compute significance
    total_arms = len(arms)
    standard_count = sum(1 for a in arms if a.name in STANDARD_ARMS)
    
    # Boost significance for arms with API surface signals
    for arm in arms:
        if arm.is_poke_handler:
            arm.significance = min(arm.significance + 0.2, 1.0)
            arm.ui_role = 'input'
        if arm.is_peek_handler:
            arm.significance = min(arm.significance + 0.1, 1.0)
            arm.ui_role = 'display'
        if arm.is_watch_handler:
            arm.significance = min(arm.significance + 0.1, 1.0)
            arm.ui_role = 'live'
        if arm.has_json_output:
            arm.ui_role = 'display'
        if arm.has_html_output:
            arm.ui_role = 'display'
    
    # 3. Compute layout
    canvas_w, canvas_h = 800, 600
    elements = compute_layout(arms, canvas_w, canvas_h)
    
    # 4. Render
    img = render_layout(elements, app_name, canvas_w, canvas_h)
    
    # 5. Save
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        img_path = os.path.join(output_dir, f'{app_name}_layout_{timestamp}.png')
        img.save(img_path)
        
        # Save metadata
        meta = {
            'app_name': app_name,
            'source_file': filepath,
            'timestamp': timestamp,
            'total_arms': total_arms,
            'standard_arms': standard_count,
            'custom_arms': total_arms - standard_count,
            'arm_profiles': [
                {
                    'name': a.name,
                    'category': a.category,
                    'ui_role': a.ui_role,
                    'significance': round(a.significance, 3),
                    'is_poke': a.is_poke_handler,
                    'is_peek': a.is_peek_handler,
                    'is_watch': a.is_watch_handler,
                }
                for a in sorted(arms, key=lambda x: x.significance, reverse=True)
            ],
            'quadrant_distribution': {
                q: [a.name for a in arms if QUADRANT_MAP.get(a.ui_role, -1) == q]
                for q in range(4)
            },
        }
        meta_path = os.path.join(output_dir, f'{app_name}_meta_{timestamp}.json')
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        
        return {
            'image_path': img_path,
            'meta_path': meta_path,
            'total_arms': total_arms,
            'categories': {a.category: sum(1 for x in arms if x.category == a.category) for a in arms},
        }
    
    return {'total_arms': total_arms}


if __name__ == '__main__':
    print("Hoon UI Generator — loaded.")
    print("Usage: generate_ui_from_hoon(filepath, app_name, output_dir)")
