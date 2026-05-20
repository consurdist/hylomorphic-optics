"""
Phase 0.5 Stream B1: Linguistic Analysis of Identifiers

Tokenizes function/variable/class names and classifies into semantic categories.
Tests whether name-based semantic signals predict UI properties.

All signals from code structure (naming conventions are structural patterns).

MITNEA calibration: Documents which UI properties can be inferred from naming
conventions alone, vs requiring domain knowledge.

Date: 2026-05-20
"""

import os
import re
import ast
import json
import math
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from collections import Counter


# === Semantic Token Categories ===

TOKEN_CATEGORIES = {
    'spatial': {
        'position', 'layout', 'grid', 'column', 'row', 'margin', 'padding',
        'size', 'width', 'height', 'top', 'left', 'right', 'bottom', 'center',
        'align', 'justify', 'flex', 'stack', 'sidebar', 'header', 'footer',
        'nav', 'panel', 'zone', 'area', 'region', 'section', 'container',
        'wrapper', 'frame', 'bounds', 'coordinate', 'x', 'y', 'place',
    },
    'interactive': {
        'click', 'submit', 'input', 'select', 'toggle', 'drag', 'hover',
        'focus', 'blur', 'keydown', 'keyup', 'mousedown', 'mouseup',
        'touch', 'swipe', 'scroll', 'pinch', 'zoom', 'gesture',
        'press', 'tap', 'double', 'contextmenu', 'change', 'event',
        'handler', 'listener', 'callback', 'trigger', 'dispatch',
        'emit', 'fire', 'action', 'command', 'execute', 'perform',
    },
    'display': {
        'render', 'show', 'hide', 'display', 'view', 'template',
        'component', 'widget', 'element', 'node', 'item', 'entry',
        'visible', 'hidden', 'opacity', 'color', 'background', 'border',
        'shadow', 'gradient', 'animation', 'transition', 'style',
        'theme', 'palette', 'font', 'text', 'label', 'title', 'heading',
        'icon', 'image', 'picture', 'photo', 'thumbnail', 'avatar',
        'badge', 'indicator', 'marker', 'dot', 'line', 'bar', 'chart',
    },
    'data': {
        'fetch', 'load', 'save', 'store', 'cache', 'query', 'search',
        'filter', 'sort', 'map', 'reduce', 'find', 'get', 'set', 'update',
        'delete', 'create', 'read', 'write', 'insert', 'remove', 'clear',
        'reset', 'refresh', 'sync', 'import', 'export', 'parse', 'serialize',
        'data', 'record', 'item', 'list', 'array', 'collection', 'dataset',
        'database', 'table', 'row', 'column', 'field', 'value', 'key',
    },
    'navigation': {
        'route', 'link', 'page', 'menu', 'tab', 'nav', 'navigation',
        'history', 'back', 'forward', 'next', 'previous', 'breadcrumb',
        'redirect', 'goto', 'navigate', 'path', 'url', 'href', 'anchor',
        'home', 'index', 'root', 'dashboard', 'settings', 'profile',
        'login', 'logout', 'signup', 'register', 'auth', 'session',
    },
    'state': {
        'state', 'store', 'context', 'reducer', 'action', 'dispatch',
        'mutation', 'getter', 'setter', 'observable', 'signal', 'subject',
        'behavior', 'stream', 'subscription', 'publish', 'emit',
        'model', 'schema', 'type', 'interface', 'class', 'struct',
        'config', 'option', 'setting', 'preference', 'flag', 'mode',
    },
    'network': {
        'request', 'response', 'api', 'endpoint', 'fetch', 'post',
        'get', 'put', 'delete', 'patch', 'http', 'https', 'ws', 'socket',
        'websocket', 'sse', 'graphql', 'rest', 'rpc', 'grpc',
        'server', 'client', 'proxy', 'middleware', 'cors', 'auth',
        'header', 'body', 'payload', 'params', 'query', 'cookie',
    },
}


def tokenize_identifier(name: str) -> List[str]:
    """
    Split an identifier into word tokens.
    Handles camelCase, snake_case, PascalCase, kebab-case.
    """
    # Replace separators with spaces
    name = name.replace('-', '_')
    
    # Split on underscores
    parts = name.split('_')
    
    # Further split camelCase/PascalCase
    tokens = []
    for part in parts:
        # Split on uppercase boundaries
        words = re.findall(r'[a-z]+|[A-Z][a-z]*|[0-9]+', part)
        tokens.extend(w.lower() for w in words if w)
    
    return tokens


def classify_token(token: str) -> Optional[str]:
    """
    Classify a single token into a semantic category.
    Returns category name or None.
    """
    # Check each category
    for category, keywords in TOKEN_CATEGORIES.items():
        if token in keywords:
            return category
    return None


@dataclass
class FileLinguisticProfile:
    """Linguistic profile for a single file."""
    filepath: str
    language: str
    
    # Token counts
    total_tokens: int = 0
    category_counts: Dict[str, int] = field(default_factory=dict)
    
    # Derived scores (density per token)
    category_densities: Dict[str, float] = field(default_factory=dict)
    
    # Identifier stats
    total_identifiers: int = 0
    mean_name_length: float = 0.0
    meaningful_ratio: float = 0.0  # ratio of tokens that classify into a category


def extract_python_identifiers(filepath: str) -> List[str]:
    """Extract function, class, and variable names from Python file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()
    except:
        return []
    
    identifiers = []
    
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
            identifiers.append(node.name)
        elif isinstance(node, ast.ClassDef):
            identifiers.append(node.name)
        elif isinstance(node, ast.Name):
            identifiers.append(node.id)
        elif isinstance(node, ast.Attribute):
            identifiers.append(node.attr)
    
    return identifiers


def extract_js_identifiers(filepath: str) -> List[str]:
    """Extract function, class, and variable names from JS/TS file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()
    except:
        return []
    
    identifiers = []
    
    # Function declarations: function name(, const name = ..., export function name
    func_patterns = [
        r'(?:export\s+(?:default\s+)?)?(?:async\s+)?function\s+(\w+)',
        r'(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>)',
        r'(?:const|let|var)\s+(\w+)\s*=\s*async\s*\(',
    ]
    for pat in func_patterns:
        identifiers.extend(re.findall(pat, source))
    
    # Class declarations
    identifiers.extend(re.findall(r'class\s+(\w+)', source))
    
    # Method definitions (inside classes or objects)
    identifiers.extend(re.findall(r'(?:async\s+)?(\w+)\s*\([^)]*\)\s*\{', source))
    
    # Variable declarations (const/let/var)
    identifiers.extend(re.findall(r'(?:const|let|var)\s+(\w+)\s*=', source))
    
    # TypeScript: interface, type, enum
    identifiers.extend(re.findall(r'(?:interface|type|enum)\s+(\w+)', source))
    
    # Destructured names: const { name1, name2 } = ...
    destruct = re.findall(r'\{([^}]+)\}\s*=', source)
    for d in destruct:
        names = [n.strip().split(':')[0].strip() for n in d.split(',')]
        identifiers.extend(n for n in names if n and n.isidentifier())
    
    return identifiers


def analyze_file_linguistic(filepath: str, language: str) -> Optional[FileLinguisticProfile]:
    """Analyze linguistic patterns in a file."""
    
    if language == 'python':
        identifiers = extract_python_identifiers(filepath)
    elif language in ('javascript', 'typescript'):
        identifiers = extract_js_identifiers(filepath)
    else:
        return None
    
    if not identifiers:
        return None
    
    # Tokenize all identifiers
    all_tokens = []
    for ident in identifiers:
        all_tokens.extend(tokenize_identifier(ident))
    
    # Filter out very short tokens and common noise
    noise = {'i', 'j', 'k', 'n', 'x', 'y', 'z', 'a', 'b', 'c', 'e', 'f', 'g',
             'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'id', 'ts', 'db', 'fn',
             'ok', 'err', 'val', 'tmp', 'res', 'req', 'ref', 'obj', 'arg',
             'el', 'idx', 'len', 'src', 'dst', 'str', 'num', 'max', 'min',
             'prev', 'next', 'self', 'init', 'test', 'main', 'run'}
    filtered = [t for t in all_tokens if len(t) > 1 and t not in noise]
    
    # Classify tokens
    category_counts = Counter()
    classified = 0
    for token in filtered:
        cat = classify_token(token)
        if cat:
            category_counts[cat] += 1
            classified += 1
    
    # Compute densities
    total = len(filtered)
    category_densities = {cat: count / total for cat, count in category_counts.items()} if total > 0 else {}
    
    return FileLinguisticProfile(
        filepath=filepath,
        language=language,
        total_tokens=total,
        category_counts=dict(category_counts),
        category_densities=category_densities,
        total_identifiers=len(identifiers),
        mean_name_length=sum(len(i) for i in identifiers) / max(len(identifiers), 1),
        meaningful_ratio=classified / max(total, 1),
    )


def analyze_corpus_linguistic(corpus_base: str, corpus_mapping: Dict[str, str]) -> Dict:
    """Run linguistic analysis on the corpus."""
    
    extensions = {
        'python': (['.py'], extract_python_identifiers),
        'javascript': (['.js', '.jsx', '.ts', '.tsx', '.mjs'], extract_js_identifiers),
    }
    
    all_profiles = []
    repo_profiles = {}
    
    for lang, (exts, _) in extensions.items():
        lang_repos = [r for r, l in corpus_mapping.items() if l == lang]
        
        for repo_name in sorted(lang_repos):
            repo_path = os.path.join(corpus_base, repo_name)
            if not os.path.isdir(repo_path):
                continue
            
            repo_file_profiles = []
            for root, dirs, files in os.walk(repo_path):
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                          ['node_modules', '__pycache__', 'target', 'venv', 'dist', 'build']]
                for f in files:
                    if any(f.endswith(ext) for ext in exts):
                        fpath = os.path.join(root, f)
                        profile = analyze_file_linguistic(fpath, lang)
                        if profile and profile.total_tokens > 5:
                            repo_file_profiles.append(profile)
            
            if repo_file_profiles:
                # Aggregate repo profile
                total_tokens = sum(p.total_tokens for p in repo_file_profiles)
                agg_counts = Counter()
                for p in repo_file_profiles:
                    for cat, count in p.category_counts.items():
                        agg_counts[cat] += count
                
                repo_profiles[repo_name] = {
                    'language': lang,
                    'files': len(repo_file_profiles),
                    'total_tokens': total_tokens,
                    'category_counts': dict(agg_counts),
                    'category_densities': {cat: count/total_tokens for cat, count in agg_counts.items()} if total_tokens > 0 else {},
                    'mean_meaningful_ratio': sum(p.meaningful_ratio for p in repo_file_profiles) / len(repo_file_profiles),
                }
                all_profiles.extend(repo_file_profiles)
    
    return {
        'repo_profiles': repo_profiles,
        'total_files': len(all_profiles),
    }


if __name__ == '__main__':
    print("Linguistic Analyzer — loaded.")
