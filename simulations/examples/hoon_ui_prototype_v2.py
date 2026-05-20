"""
Phase 0.4 Prototype v2: Hoon UI Generator

Enhanced pipeline with mark-aware rendering and scry-path understanding.
All signals from code structure, not markup.

v1 pipeline:
  source → arms → classify → quadrant → size → render(rectangles)

v2 pipeline:
  source → arms → classify → detect_marks → detect_scry_paths → detect_libraries
         → map_to_visual_forms → quadrant → size → render(forms)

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

from PIL import Image, ImageDraw, ImageFont

# Import our analyzers
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from hoon_ui_prototype import (
    ArmProfile, STANDARD_ARMS, classify_arm, analyze_hoon_file,
    compute_layout, LayoutElement, COLORS as V1_COLORS, QUADRANT_MAP
)
from mark_analyzer import (
    analyze_marks_in_directory, build_poke_ui_map,
    detect_poke_marks, detect_peek_paths, MarkProfile
)
from scry_path_analyzer import (
    detect_scry_endpoints, detect_library_signals,
    get_primary_display_hint, ScryEndpoint
)


# === Visual Form Types ===

VISUAL_FORMS = {
    'input': {
        'shape': 'rounded_rect',
        'style': 'bordered',
        'has_placeholder': True,
        'icon': 'T',
    },
    'feed': {
        'shape': 'rect',
        'style': 'stacked',
        'has_lines': True,
        'icon': '=',
    },
    'form': {
        'shape': 'rect',
        'style': 'labeled_fields',
        'has_fields': True,
        'icon': '#',
    },
    'table': {
        'shape': 'rect',
        'style': 'grid',
        'has_headers': True,
        'icon': '+',
    },
    'buttons': {
        'shape': 'row',
        'style': 'button_row',
        'has_labels': True,
        'icon': '>',
    },
    'card': {
        'shape': 'rect',
        'style': 'boxed',
        'has_title': True,
        'icon': '[]',
    },
    'board': {
        'shape': 'square',
        'style': 'grid',
        'has_cells': True,
        'icon': '#',
    },
    'chart': {
        'shape': 'circle',
        'style': 'plot',
        'has_points': True,
        'icon': '*',
    },
    'toggle': {
        'shape': 'pill',
        'style': 'switch',
        'icon': 'O',
    },
    'nav': {
        'shape': 'bar',
        'style': 'tabs',
        'has_labels': True,
        'icon': '-',
    },
}

# Enhanced colors per visual form
FORM_COLORS = {
    'input':   (80, 180, 255),   # Blue
    'feed':    (153, 102, 255),   # Purple
    'form':    (0, 204, 153),     # Teal
    'table':   (255, 204, 0),     # Gold
    'buttons': (255, 51, 51),     # Red
    'card':    (255, 153, 0),     # Orange
    'board':   (100, 200, 100),   # Green
    'chart':   (200, 100, 255),   # Violet
    'toggle':  (255, 255, 100),   # Yellow
    'nav':     (51, 204, 255),    # Cyan
}


@dataclass
class V2ArmProfile:
    """Enhanced arm profile with v2 semantic data."""
    base: ArmProfile
    
    # From mark analysis
    poke_visual_form: Optional[str] = None
    poke_mark: Optional[str] = None
    poke_confidence: float = 0.0
    
    # From scry analysis
    peek_display_hint: Optional[str] = None
    peek_path: Optional[str] = None
    peek_confidence: float = 0.0
    
    # From library detection
    library_signals: Dict[str, str] = field(default_factory=dict)
    
    # Final resolved visual form
    visual_form: str = 'card'
    form_confidence: float = 0.0


def resolve_visual_form(arm: V2ArmProfile) -> str:
    """
    Resolve the final visual form from all available signals.
    Priority: mark (on-poke) > scry (on-peek) > library > category.
    """
    # Mark-based form — ONLY for on-poke
    if arm.base.name == 'on-poke' and arm.poke_visual_form and arm.poke_confidence > 0.4:
        arm.form_confidence = arm.poke_confidence
        return arm.poke_visual_form
    
    # Scry-based form — for on-peek
    if arm.base.name == 'on-peek' and arm.peek_display_hint and arm.peek_confidence > 0.3:
        arm.form_confidence = arm.peek_confidence
        return arm.peek_display_hint
    
    # Library-based form — only for on-poke/peek/watch with no mark/scry signal
    if arm.base.name in ('on-poke', 'on-watch') and not arm.poke_visual_form:
        if 'rudder' in arm.library_signals or 'eyre' in arm.library_signals:
            arm.form_confidence = 0.6
            return 'form'
        if 'gossip' in arm.library_signals or 'gossip-sub' in arm.library_signals:
            arm.form_confidence = 0.6
            return 'feed'
    
    # Subscription → feed
    if arm.base.category == 'subscription':
        arm.form_confidence = 0.4
        return 'feed'
    
    # Category-based form
    category_form = {
        'navigation': 'nav',
        'data': 'card',
        'action': 'buttons',
        'subscription': 'feed',
        'lifecycle': 'card',
        'rendering': 'card',
        'utility': 'card',
    }
    
    form = category_form.get(arm.base.category, 'card')
    arm.form_confidence = 0.3
    return form


def analyze_hoon_file_v2(filepath: str, mark_profiles: Dict[str, MarkProfile] = None) -> List[V2ArmProfile]:
    """
    Enhanced analysis with v2 semantic detection.
    """
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        source = f.read()
    
    # v1 analysis
    v1_arms = analyze_hoon_file(filepath)
    
    # Get marks from the file's directory
    if mark_profiles is None:
        desk_dir = os.path.dirname(os.path.dirname(filepath))
        mark_profiles = analyze_marks_in_directory(desk_dir)
    
    # Build poke UI map
    poke_ui_map = build_poke_ui_map(source, mark_profiles)
    poke_map_by_mark = {pm['mark']: pm for pm in poke_ui_map}
    
    # Detect scry endpoints
    scry_endpoints = detect_scry_endpoints(source)
    primary_scry_hint, primary_scry_conf = get_primary_display_hint(scry_endpoints)
    
    # Detect library signals (file-level for import check, per-arm for usage)
    lib_signals = detect_library_signals(source)
    
    # Enhance each arm
    v2_arms = []
    for arm in v1_arms:
        v2 = V2ArmProfile(base=arm)
        
        # Per-arm library detection
        arm_libs = detect_library_signals(source, arm.name)
        if arm_libs:
            v2.library_signals = arm_libs
        else:
            # Fall back to only default-agent for arms with no specific library usage
            if 'default-agent' in lib_signals:
                v2.library_signals = {'default-agent': 'boilerplate'}
        
        # Poke enrichment
        if arm.name == 'on-poke' and poke_ui_map:
            best = max(poke_ui_map, key=lambda x: x['confidence'])
            v2.poke_visual_form = best['visual_form']
            v2.poke_mark = best['mark']
            v2.poke_confidence = best['confidence']
        
        # Peek enrichment
        if arm.name == 'on-peek' and scry_endpoints:
            v2.peek_display_hint = primary_scry_hint
            v2.peek_path = scry_endpoints[0].path if scry_endpoints else None
            v2.peek_confidence = primary_scry_conf
        
        # Watch enrichment via library signals
        if arm.name == 'on-watch' and 'gossip-sub' in lib_signals:
            v2.peek_display_hint = 'feed'
            v2.peek_confidence = 0.7
        
        # Resolve final form
        v2.visual_form = resolve_visual_form(v2)
        
        v2_arms.append(v2)
    
    return v2_arms


# === V2 Layout Engine ===

@dataclass
class V2LayoutElement:
    """Layout element with visual form."""
    arm: V2ArmProfile
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0
    color: Tuple[int, int, int] = (0, 0, 0)
    label: str = ""
    visual_form: str = "card"
    form_icon: str = "[]"


def compute_layout_v2(arms: List[V2ArmProfile], canvas_w: int, canvas_h: int,
                       margin: int = 40, gap: int = 8) -> List[V2LayoutElement]:
    """Compute layout with visual form awareness."""
    
    elements = []
    
    # Quadrant bounds
    mid_x = canvas_w // 2
    mid_y = canvas_h // 2
    
    q_bounds = {
        0: (margin, margin, mid_x - gap, mid_y - gap),
        1: (mid_x + gap, margin, canvas_w - margin, mid_y - gap),
        2: (margin, mid_y + gap, mid_x - gap, canvas_h - margin),
        3: (mid_x + gap, mid_y + gap, canvas_w - margin, canvas_h - margin),
    }
    
    # Assign to quadrants
    quadrants = {0: [], 1: [], 2: [], 3: []}
    sorted_arms = sorted(arms, key=lambda a: a.base.significance, reverse=True)
    
    for arm in sorted_arms:
        q = QUADRANT_MAP.get(arm.base.ui_role, -1)
        if q == -1:
            q = min(quadrants.keys(), key=lambda k: len(quadrants[k]))
        quadrants[q].append(arm)
    
    for q_idx, q_arms in quadrants.items():
        if not q_arms:
            continue
        
        x0, y0, x1, y1 = q_bounds[q_idx]
        q_w = x1 - x0
        q_h = y1 - y0
        
        sorted_q = sorted(q_arms, key=lambda a: a.base.significance, reverse=True)
        n = len(sorted_q)
        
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
            
            scale = 0.5 + arm.base.significance * 0.5
            w = int(cell_w * scale)
            h = int(cell_h * scale)
            
            cx = x0 + col * (cell_w + gap) + cell_w // 2
            cy = y0 + row * (cell_h + gap) + cell_h // 2
            ex = cx - w // 2
            ey = cy - h // 2
            
            color = FORM_COLORS.get(arm.visual_form, (153, 153, 153))
            form_info = VISUAL_FORMS.get(arm.visual_form, VISUAL_FORMS['card'])
            
            # Better label: show mark or path if available
            label = arm.base.name
            if arm.poke_mark and arm.base.name == 'on-poke':
                label = f"poke:{arm.poke_mark}"
            elif arm.peek_path and arm.base.name == 'on-peek':
                label = f"peek:{arm.peek_path}"
            elif arm.visual_form != 'card':
                label = f"{arm.base.name}"
            
            elements.append(V2LayoutElement(
                arm=arm,
                x=max(x0, ex),
                y=max(y0, ey),
                width=min(w, x1 - max(x0, ex)),
                height=min(h, y1 - max(y0, ey)),
                color=color,
                label=label,
                visual_form=arm.visual_form,
                form_icon=form_info.get('icon', '[]'),
            ))
    
    return elements


# === V2 Rendering ===

def render_layout_v2(elements: List[V2LayoutElement], app_name: str,
                      canvas_w: int = 800, canvas_h: int = 600) -> Image.Image:
    """Render with visual form differentiation."""
    
    bg_color = (0, 0, 0)
    img = Image.new('RGB', (canvas_w, canvas_h), bg_color)
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 8)
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except:
        font = ImageFont.load_default()
        font_sm = font
        font_title = font
    
    # LCARS frame
    frame_color = (255, 153, 0)
    frame_w = 6
    draw.rectangle([0, 0, canvas_w, frame_w], fill=frame_color)
    draw.rectangle([0, canvas_h - frame_w, canvas_w, canvas_h], fill=frame_color)
    draw.rectangle([0, 0, frame_w, canvas_h], fill=frame_color)
    draw.rectangle([canvas_w - frame_w, 0, canvas_w, canvas_h], fill=frame_color)
    
    # Quadrant dividers
    mid_x = canvas_w // 2
    mid_y = canvas_h // 2
    div_color = (60, 60, 60)
    draw.line([(mid_x, frame_w), (mid_x, canvas_h - frame_w)], fill=div_color, width=1)
    draw.line([(frame_w, mid_y), (canvas_w - frame_w, mid_y)], fill=div_color, width=1)
    
    # Quadrant labels
    q_labels = {0: 'NAV', 1: 'DISPLAY', 2: 'INPUT', 3: 'LIVE'}
    for q_idx, qlabel in q_labels.items():
        qx = mid_x // 2 if q_idx in [0, 2] else mid_x + mid_x // 2
        qy = 16 if q_idx in [0, 1] else mid_y + 12
        draw.text((qx, qy), qlabel, fill=(120, 120, 120), font=font_sm, anchor="mt")
    
    # Title
    draw.text((mid_x, canvas_h - 20), f"%{app_name}", fill=frame_color, font=font_title, anchor="mb")
    
    # Draw elements with form-specific rendering
    for elem in elements:
        if elem.width < 6 or elem.height < 6:
            continue
        
        x0, y0 = elem.x, elem.y
        x1, y1 = elem.x + elem.width, elem.y + elem.height
        form = elem.visual_form
        
        # Background
        bg = tuple(max(0, c - 80) for c in elem.color)
        
        if form == 'input':
            # Rounded rect with placeholder line
            draw.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=bg, outline=elem.color, width=1)
            # Placeholder line
            ly = (y0 + y1) // 2
            lx0, lx1 = x0 + 6, x1 - 6
            if lx1 > lx0 + 10:
                draw.line([(lx0, ly), (lx1, ly)], fill=(180, 180, 180), width=1)
                # Cursor
                draw.line([(lx1 - 3, ly - 4), (lx1 - 3, ly + 4)], fill=(255, 255, 255), width=1)
        
        elif form == 'feed':
            # Stacked lines
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            line_y = y0 + 6
            for li in range(min(5, (y1 - y0) // 8)):
                lw = int((x1 - x0 - 8) * (0.6 + 0.4 * ((li * 7 + 3) % 5) / 5))
                if lw > 10 and line_y + 2 < y1 - 4:
                    draw.line([(x0 + 4, line_y), (x0 + 4 + lw, line_y)], fill=(150, 150, 150), width=1)
                    line_y += 7
        
        elif form == 'form':
            # Labeled field rows
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            fy = y0 + 5
            for fi in range(min(4, (y1 - y0) // 12)):
                if fy + 8 < y1 - 3:
                    # Label
                    draw.line([(x0 + 4, fy), (x0 + 20, fy)], fill=elem.color, width=2)
                    # Input
                    draw.rectangle([x0 + 24, fy - 2, x1 - 4, fy + 4], fill=(40, 40, 40), outline=(100, 100, 100))
                    fy += 12
        
        elif form == 'table':
            # Grid
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            rows = min(4, (y1 - y0) // 10)
            cols = 3
            if rows > 0 and cols > 0:
                cw = (x1 - x0 - 4) // cols
                ch = (y1 - y0 - 4) // rows
                for r in range(rows):
                    for c in range(cols):
                        cx = x0 + 2 + c * cw
                        cy = y0 + 2 + r * ch
                        if cx + cw - 1 < x1 and cy + ch - 1 < y1:
                            draw.rectangle([cx, cy, cx + cw - 1, cy + ch - 1],
                                         outline=(80, 80, 80))
        
        elif form == 'buttons':
            # Row of buttons
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            n_buttons = 3
            bw = (x1 - x0 - 8) // n_buttons
            for bi in range(n_buttons):
                bx = x0 + 4 + bi * (bw + 2)
                by = y0 + (y1 - y0) // 3
                if bx + bw < x1 - 2:
                    draw.rounded_rectangle([bx, by, bx + bw, by + (y1 - y0) // 3],
                                          radius=3, fill=elem.color, outline=bg)
        
        elif form == 'board':
            # Chess board: 8x8 grid with alternating colors
            draw.rectangle([x0, y0, x1, y1], fill=(20, 20, 20), outline=elem.color, width=1)
            
            # Calculate cell size for 8x8 grid
            margin = 3
            avail_w = x1 - x0 - margin * 2
            avail_h = y1 - y0 - margin * 2
            cell_size = min(avail_w, avail_h) // 8
            
            if cell_size >= 3:
                board_size = cell_size * 8
                bx0 = x0 + (x1 - x0 - board_size) // 2
                by0 = y0 + (y1 - y0 - board_size) // 2
                
                # Default starting position (from chess sur definition)
                default_pieces = {
                    ('a', 1): ('white', 'rook'), ('b', 1): ('white', 'knight'),
                    ('c', 1): ('white', 'bishop'), ('d', 1): ('white', 'queen'),
                    ('e', 1): ('white', 'king'), ('f', 1): ('white', 'bishop'),
                    ('g', 1): ('white', 'knight'), ('h', 1): ('white', 'rook'),
                    ('a', 2): ('white', 'pawn'), ('b', 2): ('white', 'pawn'),
                    ('c', 2): ('white', 'pawn'), ('d', 2): ('white', 'pawn'),
                    ('e', 2): ('white', 'pawn'), ('f', 2): ('white', 'pawn'),
                    ('g', 2): ('white', 'pawn'), ('h', 2): ('white', 'pawn'),
                    ('a', 7): ('black', 'pawn'), ('b', 7): ('black', 'pawn'),
                    ('c', 7): ('black', 'pawn'), ('d', 7): ('black', 'pawn'),
                    ('e', 7): ('black', 'pawn'), ('f', 7): ('black', 'pawn'),
                    ('g', 7): ('black', 'pawn'), ('h', 7): ('black', 'pawn'),
                    ('a', 8): ('black', 'rook'), ('b', 8): ('black', 'knight'),
                    ('c', 8): ('black', 'bishop'), ('d', 8): ('black', 'queen'),
                    ('e', 8): ('black', 'king'), ('f', 8): ('black', 'bishop'),
                    ('g', 8): ('black', 'knight'), ('h', 8): ('black', 'rook'),
                }
                
                piece_symbols = {
                    'king': 'K', 'queen': 'Q', 'rook': 'R',
                    'bishop': 'B', 'knight': 'N', 'pawn': 'P',
                }
                
                files = 'abcdefgh'
                
                for row in range(8):
                    for col in range(8):
                        cx = bx0 + col * cell_size
                        cy = by0 + row * cell_size
                        
                        # Alternating colors
                        is_light = (row + col) % 2 == 0
                        cell_color = (240, 217, 181) if is_light else (181, 136, 99)
                        draw.rectangle([cx, cy, cx + cell_size - 1, cy + cell_size - 1],
                                      fill=cell_color)
                        
                        # Draw piece if present
                        file_letter = files[col]
                        rank = 8 - row
                        piece = default_pieces.get((file_letter, rank))
                        if piece and cell_size >= 6:
                            side, ptype = piece
                            symbol = piece_symbols.get(ptype, '?')
                            piece_color = (40, 40, 40) if side == 'white' else (10, 10, 10)
                            
                            try:
                                piece_font = ImageFont.truetype(
                                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                                    max(cell_size - 2, 6))
                                tx = cx + cell_size // 2
                                ty = cy + cell_size // 2
                                draw.text((tx, ty), symbol, fill=piece_color,
                                         font=piece_font, anchor="mm")
                            except:
                                pass
        
        elif form == 'chart':
            # Circle with points
            r = min(x1 - x0, y1 - y0) // 2 - 4
            if r > 5:
                cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=elem.color, width=1)
                # Dots
                import random
                random.seed(hash(elem.label))
                for _ in range(min(8, r)):
                    dx = random.randint(-r + 3, r - 3)
                    dy = random.randint(-r + 3, r - 3)
                    if dx*dx + dy*dy < (r-3)*(r-3):
                        draw.ellipse([cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1],
                                   fill=elem.color)
        
        elif form == 'nav':
            # Tab bar
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            n_tabs = 3
            tw = (x1 - x0) // n_tabs
            for ti in range(n_tabs):
                tx = x0 + ti * tw
                if ti == 0:
                    draw.rectangle([tx, y0, tx + tw - 1, y1], fill=elem.color)
                else:
                    draw.rectangle([tx, y0, tx + tw - 1, y1], outline=(100, 100, 100))
        
        elif form == 'toggle':
            # Pill switch
            pill_h = min(20, (y1 - y0) // 2)
            py = (y0 + y1) // 2 - pill_h // 2
            draw.rounded_rectangle([x0 + 4, py, x1 - 4, py + pill_h],
                                   radius=pill_h // 2, fill=bg, outline=elem.color, width=1)
            # Knob
            kr = pill_h // 2 - 2
            draw.ellipse([x0 + 6, py + 2, x0 + 6 + kr * 2, py + 2 + kr * 2],
                        fill=elem.color)
        
        else:  # card (default)
            draw.rectangle([x0, y0, x1, y1], fill=bg, outline=elem.color, width=1)
            # Header line
            if y1 - y0 > 15:
                draw.line([(x0 + 3, y0 + 12), (x1 - 3, y0 + 12)], fill=elem.color, width=1)
        
        # Label
        if elem.width > 25 and elem.height > 18:
            label = elem.label
            max_chars = elem.width // 6
            if len(label) > max_chars:
                label = label[:max_chars - 1] + ".."
            
            try:
                # Position label
                if form in ['input', 'card', 'form']:
                    ty = y0 + 3
                else:
                    ty = y0 + (elem.height - 8) // 2
                
                draw.text((x0 + 4, ty), label, fill=(255, 255, 255), font=font_sm)
            except:
                pass
        
        # Confidence dot
        if elem.arm.form_confidence > 0.6:
            draw.ellipse([x1 - 8, y0 + 2, x1 - 2, y0 + 8], fill=(255, 255, 255))
    
    return img


# === Main Pipeline ===

def generate_ui_v2(filepath: str, app_name: str = None,
                    output_dir: str = None) -> Dict:
    """
    Generate a UI layout from Hoon source using v2 pipeline.
    """
    if app_name is None:
        app_name = os.path.splitext(os.path.basename(filepath))[0]
    
    # Get mark profiles from desk directory
    desk_dir = os.path.dirname(os.path.dirname(filepath))
    mark_profiles = analyze_marks_in_directory(desk_dir)
    
    # v2 analysis
    arms = analyze_hoon_file_v2(filepath, mark_profiles)
    if not arms:
        return {'error': f'No arms found in {filepath}'}
    
    # Also analyze companion files
    app_dir = os.path.dirname(filepath)
    companion_arms = []
    for f in sorted(os.listdir(app_dir)):
        if f.endswith('.hoon') and f != os.path.basename(filepath):
            fpath = os.path.join(app_dir, f)
            try:
                companion_arms.extend(analyze_hoon_file_v2(fpath, mark_profiles))
            except:
                pass
    
    # Compute layout
    canvas_w, canvas_h = 800, 600
    elements = compute_layout_v2(arms, canvas_w, canvas_h)
    
    # Render
    img = render_layout_v2(elements, app_name, canvas_w, canvas_h)
    
    # Save
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        img_path = os.path.join(output_dir, f'{app_name}_layout_{timestamp}.png')
        img.save(img_path)
        
        # Metadata
        meta = {
            'app_name': app_name,
            'source_file': filepath,
            'timestamp': timestamp,
            'version': 'v2',
            'total_arms': len(arms),
            'mark_profiles_used': len(mark_profiles),
            'arm_profiles': [
                {
                    'name': a.base.name,
                    'category': a.base.category,
                    'ui_role': a.base.ui_role,
                    'significance': round(a.base.significance, 3),
                    'visual_form': a.visual_form,
                    'form_confidence': round(a.form_confidence, 3),
                    'poke_mark': a.poke_mark,
                    'peek_path': a.peek_path,
                    'library_signals': a.library_signals,
                }
                for a in sorted(arms, key=lambda x: x.base.significance, reverse=True)
            ],
        }
        meta_path = os.path.join(output_dir, f'{app_name}_meta_{timestamp}.json')
        with open(meta_path, 'w') as f:
            json.dump(meta, f, indent=2)
        
        return {
            'image_path': img_path,
            'meta_path': meta_path,
            'total_arms': len(arms),
            'forms_used': list(set(a.visual_form for a in arms)),
            'marks_detected': [a.poke_mark for a in arms if a.poke_mark],
            'scry_paths': [a.peek_path for a in arms if a.peek_path],
        }
    
    return {'total_arms': len(arms)}


if __name__ == '__main__':
    print("Hoon UI Generator v2 — loaded.")
