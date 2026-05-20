"""
Phase 0.5 Stream A1: Mark Type Extractor

Deep-parses mar/*.hoon files and their corresponding sur/*.hoon type definitions
to extract data structure → visual form mappings.

MITNEA calibration: Documents which visual forms are inferred from structure
alone, and which would require annotation.

Date: 2026-04-30
"""

import os
import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


@dataclass
class TypeDefinition:
    """A Hoon type definition extracted from sur/*.hoon."""
    name: str
    source_file: str
    raw_definition: str
    
    # Classification
    structure: str = "unknown"  # cell, tagged_union, map, list, enum, atom, gate
    visual_form: str = "card"
    confidence: float = 0.0
    
    # Structure details
    fields: List[str] = field(default_factory=list)
    field_types: Dict[str, str] = field(default_factory=dict)
    variants: List[str] = field(default_factory=list)
    is_board: bool = False  # map with [file, rank] keys
    is_list: bool = False
    is_map: bool = False
    is_action: bool = False  # tagged union
    
    # MITNEA note
    mitnea_note: str = ""


@dataclass
class MarkDefinition:
    """A mark file with its associated type information."""
    mark_name: str
    mark_file: str
    
    # From mark file
    type_name: str = ""
    type_reference: str = ""  # e.g., "chess-agent-action:chess"
    has_json_grab: bool = False
    has_json_grow: bool = False
    
    # From sur file (if found)
    type_def: Optional[TypeDefinition] = None
    
    # Resolved visual form
    visual_form: str = "card"
    confidence: float = 0.0
    mitnea_note: str = ""


def extract_type_from_mark(mark_file: str) -> Tuple[str, bool, bool]:
    """
    Extract type name and JSON capabilities from a mark file.
    Returns (type_reference, has_json_grab, has_json_grow).
    """
    try:
        with open(mark_file, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except:
        return ("", False, False)
    
    # Extract type from |_ header or grab > noun
    type_ref = ""
    
    # Pattern 1: |_  act=type-name:module
    header_match = re.search(r'\|_\s+\w+=(\S+(?::\S+)?)', content)
    if header_match:
        type_ref = header_match.group(1)
    
    # Pattern 2: ++  noun  type-name in grab section
    if not type_ref:
        grab_noun = re.search(r'\+\+\s*grab\s+.*?\+\+\s*noun\s+(\S+(?::\S+)?)', content, re.DOTALL)
        if grab_noun:
            type_ref = grab_noun.group(1)
    
    # JSON capabilities
    has_json_grab = bool(re.search(r'\+\+\s*grab\s+.*?\+\+\s*json', content, re.DOTALL))
    has_json_grow = bool(re.search(r'\+\+\s*grow\s+.*?\+\+\s*json', content, re.DOTALL))
    
    return (type_ref, has_json_grab, has_json_grow)


def find_sur_file(mark_file: str, type_ref: str) -> Optional[str]:
    """
    Find the sur/*.hoon file that defines the referenced type.
    """
    # Walk up from mark file to find the desk root
    current = mark_file  # Start from the file itself
    desk_root = None
    
    for _ in range(10):  # limit depth
        if os.path.isdir(os.path.join(current, 'sur')):
            desk_root = current
            break
        if os.path.isdir(os.path.join(current, 'app')):
            desk_root = current
            break
        parent = os.path.dirname(current)
        if parent == current:
            break
        current = parent
    
    if not desk_root:
        return None
    
    # Extract module name from type_ref (e.g., "chess-agent-action:chess" → "chess")
    if ':' in type_ref:
        module = type_ref.split(':')[1]
    else:
        # Try to find any sur file
        module = None
    
    # Search for sur files
    sur_dir = os.path.join(desk_root, 'sur')
    if not os.path.isdir(sur_dir):
        # Try parent dirs
        for _ in range(3):
            desk_root = os.path.dirname(desk_root)
            sur_dir = os.path.join(desk_root, 'sur')
            if os.path.isdir(sur_dir):
                break
    
    if not os.path.isdir(sur_dir):
        return None
    
    # Look for matching sur file
    if module:
        sur_file = os.path.join(sur_dir, f"{module}.hoon")
        if os.path.exists(sur_file):
            return sur_file
    
    # Search all sur files for the type definition
    type_name = type_ref.split(':')[0] if ':' in type_ref else type_ref
    for f in sorted(os.listdir(sur_dir)):
        if f.endswith('.hoon'):
            fpath = os.path.join(sur_dir, f)
            try:
                with open(fpath, 'r', encoding='utf-8', errors='replace') as fh:
                    if f'+$  {type_name}' in fh.read():
                        return fpath
            except:
                pass
    
    return None


def classify_type_definition(raw_def: str, type_name: str) -> Tuple[str, str, float, str]:
    """
    Classify a Hoon type definition based on its TOP-LEVEL structure.
    Handles both single-line (+$ name body) and multi-line (+$ name\n  body) definitions.
    Returns (structure, visual_form, confidence, mitnea_note).
    """
    lines = raw_def.strip().split('\n')
    
    # Find top-level structure token
    if len(lines) == 1:
        # Single-line: body is after type name on the same line
        # e.g., "+$  rumor   [when=@da what=@t]"
        after_name = raw_def.split(type_name, 1)[-1].strip() if type_name in raw_def else ""
        top_level = after_name
        body = after_name
    else:
        # Multi-line: body starts on the next indented line
        top_level = ""
        for line in lines[1:]:
            stripped = line.strip()
            if stripped and not stripped.startswith('::'):
                top_level = stripped
                break
        body = '\n'.join(lines[1:])
    
    # Tagged union: $% at top level
    if top_level.startswith('$%') or '$%(' in top_level:
        variants = re.findall(r'%(\w[\w-]+)', body)
        
        # Check if it's an action (common action verbs or name contains "action")
        action_verbs = {'send', 'accept', 'decline', 'resign', 'move', 'save',
                       'delete', 'publish', 'unpublish', 'offer', 'revoke',
                       'request', 'make', 'update', 'create', 'remove',
                       'challenge', 'claim', 'start', 'stop', 'export'}
        has_action = any(v in variants for v in action_verbs) or 'action' in type_name.lower()
        
        if has_action:
            return ('tagged_union', 'buttons', 0.8,
                   f"Tagged union with {len(variants)} action variants → buttons")
        else:
            return ('tagged_union', 'card', 0.5,
                   f"Tagged union with {len(variants)} variants → card")
    
    # Map type at top level: (map key value) or map found in body
    if top_level.startswith('(map ') or '(map ' in body[:300]:
        # Check for board pattern: map of [file, rank] to piece
        if ('file' in body[:500].lower() and 'rank' in body[:500].lower()) or \
           ('square' in body[:300].lower()) or \
           ('chess-board' in type_name.lower()):
            return ('map', 'board', 0.9,
                   f"Map with spatial keys (file/rank) → board")
        return ('map', 'table', 0.7, "Map type → table")
    
    # Cell/record at top level: $: or $~ with :* (default value pattern) or bare $~ (other defaults)
    if top_level.startswith('$:') or top_level.startswith('$~'):
        # First check if the body contains a map pattern (e.g., chess-board)
        if '(map ' in body and ('square' in body.lower() or 'file' in body.lower() or 'rank' in body.lower()):
            return ('map', 'board', 0.8, f"Default value with spatial map pattern → board")
        
        fields = re.findall(r'(\w[\w-]*)=', body)
        if fields:
            # Check for text input (single @t field)
            field_types = re.findall(r'(\w[\w-]*)=(\S+)', body)
            if len(field_types) == 1 and field_types[0][1] in ('@t', 'cord', 'tape'):
                return ('atom', 'input', 0.7, f"Single text field ({field_types[0][0]}=@t) → input")
            return ('cell', 'form', 0.7,
                   f"Cell with {len(fields)} fields ({', '.join(fields[:5])}) → form")
        return ('cell', 'card', 0.5, "Cell without named fields → card")
    
    # Also check body for tagged union patterns (sometimes nested in $~ blocks)
    if '$%(' in body[:500] or '$%  ' in body[:500]:
        variants = re.findall(r'%(\w[\w-]+)', body[:1000])
        action_verbs = {'send', 'accept', 'decline', 'resign', 'move', 'save',
                       'delete', 'publish', 'unpublish', 'offer', 'revoke',
                       'request', 'make', 'update', 'create', 'remove',
                       'challenge', 'claim', 'start', 'stop', 'export'}
        has_action = any(v in variants for v in action_verbs) or 'action' in type_name.lower()
        if has_action and variants:
            return ('tagged_union', 'buttons', 0.8,
                   f"Tagged union with {len(variants)} action variants → buttons")
    
    # Cell with inline fields: [field1=@t field2=@ud ...]
    if top_level.startswith('['):
        fields = re.findall(r'(\w[\w-]*)=(\S+)', top_level)
        if fields:
            if len(fields) == 1 and fields[0][1] in ('@t', 'cord', 'tape'):
                return ('atom', 'input', 0.7, f"Single text field → input")
            return ('cell', 'form', 0.6, f"Inline cell with {len(fields)} fields → form")
    
    # Enum: $? at top level
    if top_level.startswith('$?('):
        return ('enum', 'toggle', 0.5, "Enum type → toggle")
    
    # Atom: @t, @ud, etc.
    if re.match(r'^@\w*\s*$', top_level):
        if '@t' in top_level or 'cord' in top_level:
            return ('atom', 'input', 0.6, "Text atom → input")
        return ('atom', 'card', 0.3, "Numeric/other atom → card")
    
    return ('unknown', 'card', 0.2,
           f"Unrecognized top-level structure '{top_level[:30]}' → card (default)")


def analyze_type_definition(sur_file: str, type_name: str) -> Optional[TypeDefinition]:
    """
    Find and analyze a specific type definition in a sur file.
    """
    try:
        with open(sur_file, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
    except:
        return None
    
    # Find the type definition — handle both single-line and multi-line
    # Single-line: +$  name  [body on same line]
    # Multi-line:  +$  name\n    body on next lines
    
    # Try single-line first
    pattern_sl = rf'\+\$\s+{re.escape(type_name)}\b\s+(\S.+)'
    match_sl = re.search(pattern_sl, content)
    
    # Try multi-line
    pattern_ml = rf'\+\$\s+{re.escape(type_name)}\b\s*\n((?:[ \t]+.*\n)*)'
    match_ml = re.search(pattern_ml, content)
    
    if match_sl and (not match_ml or match_sl.start() < match_ml.start()):
        # Single-line: the body is on the same line
        raw_def = match_sl.group(0)
    elif match_ml:
        raw_def = match_ml.group(0)
    else:
        return None
    
    raw_def = match_sl.group(0) if match_sl and (not match_ml or match_sl.start() < match_ml.start()) else match_ml.group(0)
    structure, visual_form, confidence, mitnea_note = classify_type_definition(raw_def, type_name)
    
    # Extract fields from raw definition
    fields = re.findall(r'(\w[\w-]*)=', raw_def)
    field_types = {}
    for f_match in re.finditer(r'(\w[\w-]*)=(\S+)', raw_def):
        field_types[f_match.group(1)] = f_match.group(2)
    
    # Extract variants for tagged unions
    variants = re.findall(r'%(\w[\w-]+)', raw_def)
    
    # Check for board pattern
    is_board = ('file' in raw_def.lower() and 'rank' in raw_def.lower()) or \
               'chess-board' in type_name.lower()
    is_list = '(list ' in raw_def
    is_map = '(map ' in raw_def
    is_action = 'action' in type_name.lower() or structure == 'tagged_union'
    
    return TypeDefinition(
        name=type_name,
        source_file=sur_file,
        raw_definition=raw_def[:500],
        structure=structure,
        visual_form=visual_form,
        confidence=confidence,
        fields=fields,
        field_types=field_types,
        variants=variants,
        is_board=is_board,
        is_list=is_list,
        is_map=is_map,
        is_action=is_action,
        mitnea_note=mitnea_note,
    )


def analyze_mark_deep(mark_file: str) -> MarkDefinition:
    """
    Deep-analyze a mark file: extract type, find sur definition, classify.
    """
    mark_name = os.path.splitext(os.path.basename(mark_file))[0]
    
    type_ref, has_json_grab, has_json_grow = extract_type_from_mark(mark_file)
    
    mark_def = MarkDefinition(
        mark_name=mark_name,
        mark_file=mark_file,
        type_name=type_ref.split(':')[0] if ':' in type_ref else type_ref,
        type_reference=type_ref,
        has_json_grab=has_json_grab,
        has_json_grow=has_json_grow,
    )
    
    # Find and analyze the sur file
    if type_ref:
        sur_file = find_sur_file(mark_file, type_ref)
        if sur_file:
            type_def = analyze_type_definition(sur_file, mark_def.type_name)
            if type_def:
                mark_def.type_def = type_def
                mark_def.visual_form = type_def.visual_form
                mark_def.confidence = type_def.confidence
                mark_def.mitnea_note = type_def.mitnea_note
    
    # Fallback: classify from mark name
    if mark_def.visual_form == "card" and mark_def.confidence == 0:
        if 'action' in mark_name:
            mark_def.visual_form = 'buttons'
            mark_def.confidence = 0.5
            mark_def.mitnea_note = "Inferred from mark name pattern (action → buttons)"
        elif 'update' in mark_name:
            mark_def.visual_form = 'card'
            mark_def.confidence = 0.4
            mark_def.mitnea_note = "Inferred from mark name pattern (update → card)"
    
    return mark_def


def analyze_all_marks(directory: str) -> Dict[str, MarkDefinition]:
    """
    Find and deep-analyze all mark files in a desk directory.
    Returns dict of mark_name → MarkDefinition.
    """
    marks = {}
    
    # Search for mar directories
    for root, dirs, files in os.walk(directory):
        if os.path.basename(root) == 'mar':
            for f in sorted(files):
                if not f.endswith('.hoon'):
                    continue
                fpath = os.path.join(root, f)
                
                # Handle nested marks (e.g., mar/gossip/rumor.hoon)
                rel = os.path.relpath(fpath, os.path.join(root, '..'))
                mark_key = rel.replace('mar/', '').replace('.hoon', '').replace('/', '/')
                
                try:
                    mark_def = analyze_mark_deep(fpath)
                    marks[mark_key] = mark_def
                except Exception as e:
                    pass
            
            # Check subdirectories for nested marks
            for subdir in sorted(dirs):
                sub_path = os.path.join(root, subdir)
                if os.path.isdir(sub_path):
                    for sf in sorted(os.listdir(sub_path)):
                        if sf.endswith('.hoon'):
                            sfpath = os.path.join(sub_path, sf)
                            mark_key = f"{subdir}/{os.path.splitext(sf)[0]}"
                            try:
                                mark_def = analyze_mark_deep(sfpath)
                                marks[mark_key] = mark_def
                            except:
                                pass
    
    return marks


if __name__ == '__main__':
    print("Mark Type Extractor — loaded.")
