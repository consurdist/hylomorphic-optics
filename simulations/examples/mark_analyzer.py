"""
Phase 0.4 Prototype v2: Mark Analyzer (WP1 + WP2)

Detects marks accepted by on-poke handlers and analyzes mark files
to infer data structure → visual form mapping.

All signals from code structure, not markup.

Date: 2026-04-30
"""

import os
import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


@dataclass
class MarkProfile:
    """Semantic profile for a Hoon mark."""
    name: str
    source_file: str = ""
    
    # Data structure classification
    data_type: str = "unknown"  # text, record, list, map, union, complex
    visual_form: str = "card"   # input, feed, form, table, buttons, card, board
    
    # Structure details
    fields: List[str] = field(default_factory=list)
    field_types: Dict[str, str] = field(default_factory=dict)
    has_json: bool = False
    is_action: bool = False  # tagged union of actions
    is_list: bool = False
    is_map: bool = False
    
    # Confidence
    confidence: float = 0.0


# Primitive type → visual form mapping
TEXT_TYPES = {'@t', '@ta', 'cord', 'tape', 'term', 'knot', '@', 'noun'}
NUMERIC_TYPES = {'@ud', '@rs', '@rd', 'ud', 'rs', '@ux', '@uv', '@p'}
BOOL_TYPES = {'?', '@f', 'flag'}
LIST_TYPES = {'list'}
MAP_TYPES = {'map', 'jug', 'bi-jet'}

# Known mark patterns and their visual forms
KNOWN_MARKS = {
    # HTTP/UI marks
    'handle-http-request': ('record', 'form', 0.9),
    'rumor': ('record', 'input', 0.8),  # [when=@da what=@t]
    'html': ('text', 'card', 0.7),
    'json': ('record', 'card', 0.7),
    
    # Action marks (tagged unions)
    'blog-action': ('union', 'buttons', 0.8),
    'chess-agent-action': ('union', 'buttons', 0.8),
    'album-action': ('union', 'buttons', 0.7),
    'board-action': ('union', 'buttons', 0.7),
    
    # Data marks
    'astrolabe-point': ('record', 'card', 0.7),
    'blog-post': ('record', 'card', 0.7),
    'chess-state': ('record', 'board', 0.8),
    
    # Notification marks
    'fact': ('record', 'card', 0.5),
    'update': ('record', 'card', 0.5),
    'diff': ('record', 'card', 0.5),
}


def classify_type_str(type_str: str) -> Tuple[str, str]:
    """
    Classify a Hoon type string into data_type and visual_form.
    Returns (data_type, visual_form).
    """
    t = type_str.strip().lower()
    
    # Text types
    if any(t == pt or t.startswith(pt) for pt in TEXT_TYPES):
        return ('text', 'input')
    
    # Numeric types
    if any(t == pt or t.startswith(pt) for pt in NUMERIC_TYPES):
        return ('numeric', 'input')
    
    # Boolean
    if t in BOOL_TYPES:
        return ('boolean', 'toggle')
    
    # List types
    if t.startswith('list') or t.startswith('(list'):
        return ('list', 'feed')
    
    # Map types
    if t.startswith('map') or t.startswith('(map'):
        return ('map', 'table')
    
    # Cell/record (contains brackets or multiple fields)
    if '[' in t or t.startswith('$:'):
        return ('record', 'form')
    
    # Union (contains $% or ?)
    if '$%(' in t or t.startswith('?('):
        return ('union', 'buttons')
    
    return ('complex', 'card')


def detect_poke_marks(source: str) -> List[Dict]:
    """
    Detect marks accepted by on-poke handler.
    Returns list of {mark_name, context}.
    """
    marks = []
    
    # Find on-poke arm
    poke_match = re.search(r'\+\+\s*on-poke\s*\n((?:[^\+].*\n)*?)(?:\+\+|$)', source)
    if not poke_match:
        return marks
    
    poke_body = poke_match.group(1)
    
    # Pattern 1: ?+ mark or ?- mark switch
    # Case labels: %mark-name
    case_labels = re.findall(r'%(\w[\w-]+)', poke_body)
    for label in case_labels:
        # Skip common non-mark patterns
        if label in {'pass', 'give', 'slip', 'fact', 'arvo', 'e', 'c', 'g', 'j', 'k'}:
            continue
        if label.startswith('handle-') or label in {'noun', 'json'}:
            marks.append({'name': label, 'context': 'switch_case'})
        elif len(label) > 2:
            marks.append({'name': label, 'context': 'switch_case'})
    
    # Pattern 2: mark parameter in function signature
    mark_param = re.findall(r'\[=?(\w+)=(?:mark|cage|vase)', poke_body)
    for m in mark_param:
        if m not in marks:
            pass  # Already captured by case labels
    
    # Pattern 3: vase unpacking with mark
    vase_patterns = re.findall(r'!<\([^)]+\s+(\w+)\)', poke_body)
    
    return marks


def detect_peek_paths(source: str) -> List[Dict]:
    """
    Detect scry paths handled by on-peek.
    Returns list of {path, display_hint}.
    """
    paths = []
    
    # Find on-peek arm
    peek_match = re.search(r'\+\+\s*on-peek\s*\n((?:[^\+].*\n)*?)(?:\+\+|$)', source)
    if not peek_match:
        return paths
    
    peek_body = peek_match.group(1)
    
    # Pattern: ?=([%x path] ...) or ?=([%y path] ...)
    path_patterns = re.findall(r'\[%([xyz])\s+([^\]]+)\]', peek_body)
    for care, path_str in path_patterns:
        path_str = path_str.strip()
        
        # Classify path
        parts = [p.strip().strip("'") for p in path_str.split('/') if p.strip()]
        
        display_hint = 'card'  # default
        if parts:
            last = parts[-1].lower()
            # Plural noun → list/feed
            if last.endswith('s') and not last.endswith('ss'):
                display_hint = 'feed'
            # State/config → card
            elif last in {'state', 'config', 'settings', 'profile'}:
                display_hint = 'card'
            # ID parameter → detail
            elif any('@' in p or '%' in p for p in parts):
                display_hint = 'card'  # detail view
        
        paths.append({
            'care': care,
            'path': path_str,
            'display_hint': display_hint,
            'parts': parts,
        })
    
    # Also check for path matching patterns
    path_matches = re.findall(r'\?=\(\[%([xyz])\s+(\S+)\]', peek_body)
    for care, path_str in path_matches:
        if not any(p['path'] == path_str for p in paths):
            paths.append({
                'care': care,
                'path': path_str,
                'display_hint': 'card',
                'parts': path_str.split('/'),
            })
    
    return paths


def analyze_mark_file(filepath: str) -> Optional[MarkProfile]:
    """
    Analyze a mar/*.hoon file to determine the mark's data structure.
    """
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()
    except:
        return None
    
    mark_name = os.path.splitext(os.path.basename(filepath))[0]
    
    profile = MarkProfile(
        name=mark_name,
        source_file=filepath,
    )
    
    # Check known marks
    if mark_name.lower() in KNOWN_MARKS:
        dtype, vform, conf = KNOWN_MARKS[mark_name.lower()]
        profile.data_type = dtype
        profile.visual_form = vform
        profile.confidence = conf
    
    # Detect JSON grab/grow
    if 'grab:json' in source or 'grow:json' in source or 'dejs:format' in source:
        profile.has_json = True
        if profile.data_type == 'unknown':
            profile.data_type = 'record'
            profile.visual_form = 'form'
            profile.confidence = 0.6
    
    # Detect type definition
    # +$  type-name  $:  field1=@t  field2=@ud  ==
    type_def = re.search(r'\+\$\s+\w+\s+(\$:[^=]+==)', source, re.DOTALL)
    if type_def:
        type_str = type_def.group(1)
        # Extract fields
        fields = re.findall(r'(\w+)=(\S+)', type_str)
        if fields:
            profile.fields = [f[0] for f in fields]
            profile.field_types = {f[0]: f[1] for f in fields}
            if profile.data_type == 'unknown':
                profile.data_type = 'record'
                profile.visual_form = 'form'
                profile.confidence = 0.7
    
    # Detect list type
    if re.search(r'\(list\s', source):
        profile.is_list = True
        if profile.data_type == 'unknown':
            profile.data_type = 'list'
            profile.visual_form = 'feed'
            profile.confidence = 0.6
    
    # Detect union/action type
    if re.search(r'\$\%\(', source) or re.search(r'\?\(', source):
        profile.is_action = True
        if profile.data_type == 'unknown':
            profile.data_type = 'union'
            profile.visual_form = 'buttons'
            profile.confidence = 0.5
    
    # Detect grab from noun
    if 'grab:noun' in source:
        if profile.data_type == 'unknown':
            profile.data_type = 'complex'
            profile.visual_form = 'card'
            profile.confidence = 0.3
    
    return profile


def analyze_marks_in_directory(directory: str) -> Dict[str, MarkProfile]:
    """
    Find and analyze all mark files in a desk directory.
    Returns dict of mark_name → MarkProfile.
    """
    profiles = {}
    
    mar_dir = os.path.join(directory, 'mar')
    if not os.path.isdir(mar_dir):
        # Also check lib/ for mark-like files
        mar_dir = os.path.join(directory, 'lib')
    
    if os.path.isdir(mar_dir):
        for fname in sorted(os.listdir(mar_dir)):
            if not fname.endswith('.hoon'):
                continue
            
            # Check for nested mar dirs (e.g., mar/gossip/rumor.hoon)
            fpath = os.path.join(mar_dir, fname)
            if os.path.isfile(fpath):
                profile = analyze_mark_file(fpath)
                if profile:
                    profiles[profile.name] = profile
            
            # Check subdirectories
            subdir = os.path.join(mar_dir, fname)
            if os.path.isdir(subdir):
                for subfname in sorted(os.listdir(subdir)):
                    if subfname.endswith('.hoon'):
                        subpath = os.path.join(subdir, subfname)
                        profile = analyze_mark_file(subpath)
                        if profile:
                            profiles[f"{fname}/{profile.name}"] = profile
    
    return profiles


def build_poke_ui_map(source: str, mark_profiles: Dict[str, MarkProfile]) -> List[Dict]:
    """
    Build a map of on-poke marks → visual forms.
    Returns list of {mark, visual_form, confidence, details}.
    """
    poke_marks = detect_poke_marks(source)
    ui_map = []
    
    for pm in poke_marks:
        mark_name = pm['name']
        
        # Look up in mark profiles
        if mark_name in mark_profiles:
            profile = mark_profiles[mark_name]
            ui_map.append({
                'mark': mark_name,
                'visual_form': profile.visual_form,
                'confidence': profile.confidence,
                'data_type': profile.data_type,
                'fields': profile.fields,
                'has_json': profile.has_json,
            })
        elif mark_name.lower() in KNOWN_MARKS:
            dtype, vform, conf = KNOWN_MARKS[mark_name.lower()]
            ui_map.append({
                'mark': mark_name,
                'visual_form': vform,
                'confidence': conf,
                'data_type': dtype,
                'fields': [],
                'has_json': False,
            })
        elif mark_name == 'handle-http-request':
            ui_map.append({
                'mark': mark_name,
                'visual_form': 'form',
                'confidence': 0.8,
                'data_type': 'record',
                'fields': [],
                'has_json': False,
            })
        elif mark_name == 'noun':
            # Generic noun — can't infer form
            ui_map.append({
                'mark': mark_name,
                'visual_form': 'card',
                'confidence': 0.2,
                'data_type': 'complex',
                'fields': [],
                'has_json': False,
            })
        else:
            # Unknown mark — try to infer from name
            vform = 'card'  # default
            if 'action' in mark_name:
                vform = 'buttons'
            elif 'fact' in mark_name or 'update' in mark_name:
                vform = 'card'
            
            ui_map.append({
                'mark': mark_name,
                'visual_form': vform,
                'confidence': 0.3,
                'data_type': 'unknown',
                'fields': [],
                'has_json': False,
            })
    
    return ui_map


if __name__ == '__main__':
    print("Mark Analyzer — loaded.")
