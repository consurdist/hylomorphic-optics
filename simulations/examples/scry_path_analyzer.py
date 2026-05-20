"""
Phase 0.4 Prototype v2: Scry-Path Analyzer (WP3)

Interprets scry paths from on-peek handlers to infer display type.

All signals from code structure (path patterns), not markup.

Date: 2026-04-30
"""

import re
from dataclasses import dataclass
from typing import List, Dict, Optional


# Known path patterns and their display implications
PATH_SEMANTICS = {
    # Plural nouns → collections/feeds
    'rumors': 'feed',
    'posts': 'feed',
    'items': 'feed',
    'messages': 'feed',
    'updates': 'feed',
    'events': 'feed',
    'logs': 'feed',
    'friends': 'table',
    'peers': 'table',
    'ships': 'table',
    'points': 'table',
    'players': 'table',
    
    # Singular nouns → state/detail cards
    'state': 'card',
    'config': 'card',
    'settings': 'card',
    'profile': 'card',
    'status': 'card',
    'info': 'card',
    'detail': 'card',
    
    # Spatial/game nouns → boards/maps
    'board': 'board',
    'game': 'board',
    'grid': 'board',
    'map': 'board',
    'chart': 'chart',
    'starmap': 'chart',
    
    # Content nouns → editors/displays
    'post': 'card',
    'draft': 'card',
    'content': 'card',
    'data': 'card',
}


@dataclass
class ScryEndpoint:
    """A single scry path endpoint."""
    care: str  # x, y, z
    path: str
    display_hint: str  # feed, card, board, chart, table, form
    confidence: float
    noun_hint: str  # the last meaningful path component


def classify_path_semantics(path_parts: List[str]) -> tuple:
    """
    Classify a scry path into display type.
    Returns (display_hint, confidence, noun_hint).
    """
    if not path_parts:
        return ('card', 0.3, '')
    
    # Clean parts — skip type annotations (@ud, @t, etc.) and ~ (null)
    clean = []
    for p in path_parts:
        stripped = p.strip("%'\"").lower()
        if stripped and not stripped.startswith('@') and stripped != '~':
            clean.append(stripped)
    
    if not clean:
        return ('card', 0.3, '')
    
    # Check last meaningful part
    last = clean[-1]
    
    # Direct match
    if last in PATH_SEMANTICS:
        return (PATH_SEMANTICS[last], 0.8, last)
    
    # Plural heuristic (ends in 's' but not 'ss')
    if last.endswith('s') and not last.endswith('ss') and len(last) > 2:
        # Check if singular form is known
        singular = last[:-1]
        if singular in PATH_SEMANTICS:
            return (PATH_SEMANTICS[singular], 0.6, last)
        return ('feed', 0.5, last)
    
    # Check for ID-like parameters in path
    has_id = any('@' in p or p.startswith('%') for p in clean)
    if has_id:
        return ('card', 0.6, last)  # detail view
    
    # State/config patterns
    if last in {'state', 'config', 'settings', 'current'}:
        return ('card', 0.7, last)
    
    # Default
    return ('card', 0.3, last)


def detect_scry_endpoints(source: str) -> List[ScryEndpoint]:
    """
    Detect all scry path endpoints from on-peek handler.
    """
    endpoints = []
    
    # Find on-peek arm
    peek_match = re.search(r'\+\+\s*on-peek\s*\n((?:[^\+].*\n)*?)(?:\+\+|$)', source)
    if not peek_match:
        return endpoints
    
    peek_body = peek_match.group(1)
    
    # Pattern 1: ?=([%x /path] ...) or ?=([%x %noun /path] ...)
    path_patterns = re.findall(r'\[%([xyz])\s+([^\]]+)\]', peek_body)
    for care, path_str in path_patterns:
        path_str = path_str.strip()
        parts = [p.strip().strip("'\"") for p in re.split(r'[/\s]+', path_str) if p.strip().strip("'\"")]
        
        display, conf, noun = classify_path_semantics(parts)
        endpoints.append(ScryEndpoint(
            care=care,
            path=path_str,
            display_hint=display,
            confidence=conf,
            noun_hint=noun,
        ))
    
    # Pattern 2: simple path match like ?. ?=([%x %rumors ~])
    simple_patterns = re.findall(r'\[%([xyz])\s+(\w+)(?:\s+~)?\]', peek_body)
    for care, noun in simple_patterns:
        if not any(e.noun_hint == noun for e in endpoints):
            display, conf, _ = classify_path_semantics([noun])
            endpoints.append(ScryEndpoint(
                care=care,
                path=noun,
                display_hint=display,
                confidence=conf,
                noun_hint=noun,
            ))
    
    # Pattern 3: ?. ?=([%x path] ...) — more flexible
    flex_patterns = re.findall(r'\[%([xyz])\s+(\S+)\]', peek_body)
    for care, path_str in flex_patterns:
        path_str = path_str.rstrip('~').strip()
        if path_str and not any(e.path == path_str for e in endpoints):
            parts = path_str.split('/')
            display, conf, noun = classify_path_semantics(parts)
            endpoints.append(ScryEndpoint(
                care=care,
                path=path_str,
                display_hint=display,
                confidence=conf,
                noun_hint=noun,
            ))
    
    return endpoints


def detect_library_signals(source: str, arm_name: str = None) -> Dict[str, str]:
    """
    Detect UI-relevant library usage from imports and usage.
    If arm_name is provided, check only that arm's body for actual usage.
    Returns dict of library → ui_pattern.
    """
    signals = {}
    
    # Check imports (/+ lines) — only as hints, not direct signals
    imports = re.findall(r'^/\+\s+(.+)$', source, re.MULTILINE)
    import_str = ' '.join(imports).lower()
    
    imported_libs = set()
    if 'rudder' in import_str: imported_libs.add('rudder')
    if 'gossip' in import_str: imported_libs.add('gossip')
    if 'pals' in import_str: imported_libs.add('pals')
    if 'markov' in import_str: imported_libs.add('markov')
    if 'default-agent' in import_str: imported_libs.add('default-agent')
    
    # If no arm specified, return file-level signals
    if arm_name is None:
        if 'rudder' in import_str: signals['rudder'] = 'web_form'
        if 'gossip' in import_str: signals['gossip'] = 'social_feed'
        if 'pals' in import_str: signals['pals'] = 'social_graph'
        if 'default-agent' in import_str: signals['default-agent'] = 'boilerplate'
        if '%handle-http-request' in source: signals['eyre'] = 'web_ui'
        if '/~/gossip/source' in source: signals['gossip-sub'] = 'peer_feed'
        if '%profile' in source and '%command' in source: signals['profile-widget'] = 'widget'
        return signals
    
    # Per-arm: check if THIS arm actually uses the library
    arm_pattern = rf'\+\+\s*{re.escape(arm_name)}\s*\n((?:[^\+].*\n)*?)(?:\+\+|$)'
    arm_match = re.search(arm_pattern, source)
    if not arm_match:
        return signals
    
    arm_body = arm_match.group(1)
    
    # Rudder usage: actual calls to rudder functions
    if 'rudder' in imported_libs:
        if any(p in arm_body for p in ['steer:rudder', 'point:rudder', '(fours:rudder',
                                        'fours:rudder', '(rudder ', 'order:rudder']):
            signals['rudder'] = 'web_form'
    
    # Gossip usage
    if 'gossip' in imported_libs:
        if any(p in arm_body for p in ['invent:gossip', 'source:gossip', '/~/gossip',
                                        'give-gossip']):
            signals['gossip'] = 'social_feed'
    
    # Eyre/HTTP: %handle-http-request handling
    if '%handle-http-request' in arm_body:
        signals['eyre'] = 'web_ui'
    
    # Gossip subscription
    if '/~/gossip/source' in arm_body:
        signals['gossip-sub'] = 'peer_feed'
    
    # Profile widget
    if '%profile' in arm_body and '%command' in arm_body:
        signals['profile-widget'] = 'widget'
    
    # Default agent (always available, low signal)
    if 'default-agent' in imported_libs and 'def' in arm_body:
        signals['default-agent'] = 'boilerplate'
    
    return signals


def get_primary_display_hint(endpoints: List[ScryEndpoint]) -> tuple:
    """
    Get the primary display hint from a list of scry endpoints.
    Returns (display_hint, confidence).
    """
    if not endpoints:
        return ('card', 0.0)
    
    # Weight by confidence, prefer higher-confidence hints
    hints = {}
    for ep in endpoints:
        if ep.display_hint not in hints:
            hints[ep.display_hint] = 0
        hints[ep.display_hint] = max(hints[ep.display_hint], ep.confidence)
    
    if not hints:
        return ('card', 0.0)
    
    best = max(hints.items(), key=lambda x: x[1])
    return best


if __name__ == '__main__':
    print("Scry-Path Analyzer — loaded.")
