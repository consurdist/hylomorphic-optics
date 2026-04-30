#!/usr/bin/env python3
"""Hoon AST Feature Extractor — Phase 0.3

Extracts structural features from Hoon source files for significance analysis.
Parses: arm definitions, imports, type annotations, nesting depth, core/door structure.

Usage:
    python3 hoon_ast_parser.py <file_or_directory> [--output results.json]
"""

import re
import json
import os
import sys
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from collections import Counter
from datetime import datetime


@dataclass
class HoonArm:
    """A Hoon arm (function) definition."""
    name: str
    line_number: int
    position_in_core: int  # 0-indexed position among sibling arms
    total_arms_in_core: int  # total arms in the containing core
    nesting_depth: int  # how deep in nested cores
    has_type_annotation: bool  # has ^- return type
    has_gate: bool  # has |= (takes arguments)
    is_standard_agent_arm: bool  # one of the standard Gall agent arms
    gate_arity: int  # number of arguments in gate
    core_type: str  # 'core', 'door', 'mold', 'unknown'


@dataclass
class HoonType:
    """A Hoon type definition (+$ or +$)."""
    name: str
    line_number: int
    type_kind: str  # 'alias', 'union', 'cell', 'atom', 'custom'
    complexity: int  # rough measure of type complexity


@dataclass
class HoonImport:
    """A Hoon import (/- or /+)."""
    source: str  # desk/path being imported
    import_type: str  # 'sur' (/) or 'lib' (+)
    line_number: int
    is_named: bool  # has alias (e.g., ml=mcp)


@dataclass
class HoonCore:
    """A Hoon core (|% ... -- or |_ ... --)."""
    core_type: str  # 'core', 'door', 'mold'
    line_number: int
    arm_names: List[str] = field(default_factory=list)
    nesting_depth: int = 0
    parent: Optional[str] = None


@dataclass
class HoonFileAST:
    """Complete AST features for a Hoon file."""
    filename: str
    total_lines: int
    imports: List[HoonImport] = field(default_factory=list)
    arms: List[HoonArm] = field(default_factory=list)
    types: List[HoonType] = field(default_factory=list)
    cores: List[HoonCore] = field(default_factory=list)
    comments: int = 0
    blank_lines: int = 0
    code_lines: int = 0
    
    # UI-specific features
    sail_blocks: int = 0  # %h (static HTML) Sail constructs
    sail_elements: int = 0  # individual Sail HTML elements (div, p, etc.)
    has_eyre_binding: bool = False  # serves HTTP
    has_json_response: bool = False  # returns JSON
    has_html_response: bool = False  # returns HTML
    http_handlers: int = 0  # number of HTTP request handlers


# Standard Gall agent arm names (empirically from LCARS/Urbit analysis)
STANDARD_AGENT_ARMS = {
    'on-init', 'on-save', 'on-load', 'on-poke', 'on-watch',
    'on-leave', 'on-peek', 'on-agent', 'on-arvo', 'on-fail',
}


class HoonParser:
    """Minimal Hoon parser for structural feature extraction.
    
    Not a full parser — extracts arm definitions, type annotations,
    imports, and core structure without full syntax understanding.
    """
    
    def __init__(self):
        self.current_nesting = 0
        self.core_stack = []  # stack of (core_type, arm_list, line)
    
    def parse_file(self, filepath: str) -> HoonFileAST:
        """Parse a Hoon file and extract structural features."""
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
        
        filename = os.path.basename(filepath)
        ast = HoonFileAST(filename=filename, total_lines=len(lines))
        
        self.current_nesting = 0
        self.core_stack = []
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            line_num = i + 1
            
            # Skip blank lines
            if not stripped:
                ast.blank_lines += 1
                continue
            
            # Comments
            if stripped.startswith('::'):
                ast.comments += 1
                continue
            
            ast.code_lines += 1
            
            # Imports: /- sur or /+ lib
            imp = self._parse_import(stripped, line_num)
            if imp:
                ast.imports.append(imp)
                continue
            
            # Core open: |% or |_
            core_open = self._parse_core_open(stripped, line_num)
            if core_open:
                self.core_stack.append(core_open)
                self.current_nesting += 1
                ast.cores.append(core_open)
                continue
            
            # Core close: --
            if stripped == '--':
                if self.core_stack:
                    completed_core = self.core_stack.pop()
                    self.current_nesting = max(0, self.current_nesting - 1)
                continue
            
            # Arm definition: ++ name
            arm = self._parse_arm(stripped, line_num)
            if arm:
                arm.nesting_depth = self.current_nesting
                if self.core_stack:
                    parent_core = self.core_stack[-1]
                    parent_core.arm_names.append(arm.name)
                    arm.core_type = parent_core.core_type
                ast.arms.append(arm)
                continue
            
            # Type definition: +$ name
            htype = self._parse_type(stripped, line_num)
            if htype:
                ast.types.append(htype)
                continue
        
        # Post-process: set arm positions within cores
        self._assign_arm_positions(ast)
        
        # Post-process: detect Sail UI blocks and HTTP handlers
        self._detect_ui_patterns(ast, lines)
        
        return ast
    
    def _parse_import(self, line: str, line_num: int) -> Optional[HoonImport]:
        """Parse /- or /+ import statements."""
        # /- imports from sur, /+ imports from lib
        match = re.match(r'^(/[+-])\s+(.+)$', line)
        if match:
            import_type = 'sur' if match.group(1) == '/-' else 'lib'
            sources = match.group(2).strip()
            
            # Handle multi-import: /+ a, b, c or /+ a=b, c
            for src in sources.split(','):
                src = src.strip()
                if not src:
                    continue
                is_named = '=' in src
                source_name = src.split('=')[0].strip() if is_named else src.strip()
                return HoonImport(
                    source=source_name,
                    import_type=import_type,
                    line_number=line_num,
                    is_named=is_named,
                )
        return None
    
    def _parse_core_open(self, line: str, line_num: int) -> Optional[HoonCore]:
        """Parse core/door opening."""
        if line == '|%':
            return HoonCore(core_type='core', line_number=line_num, nesting_depth=self.current_nesting)
        elif line.startswith('|_'):
            return HoonCore(core_type='door', line_number=line_num, nesting_depth=self.current_nesting)
        elif line.startswith('|*'):
            return HoonCore(core_type='mold', line_number=line_num, nesting_depth=self.current_nesting)
        return None
    
    def _parse_arm(self, line: str, line_num: int) -> Optional[HoonArm]:
        """Parse ++ arm definition."""
        match = re.match(r'^\+\+\s+(\S+)', line)
        if match:
            name = match.group(1)
            
            is_standard = name in STANDARD_AGENT_ARMS
            
            return HoonArm(
                name=name,
                line_number=line_num,
                position_in_core=0,
                total_arms_in_core=0,
                nesting_depth=self.current_nesting,
                has_type_annotation=False,
                has_gate=False,
                is_standard_agent_arm=is_standard,
                gate_arity=0,
                core_type=self.core_stack[-1].core_type if self.core_stack else 'unknown',
            )
        return None
    
    def _parse_type(self, line: str, line_num: int) -> Optional[HoonType]:
        """Parse +$ type definition."""
        match = re.match(r'^\+\$\s+(\S+)', line)
        if match:
            name = match.group(1)
            rest = line[match.end():].strip()
            
            # Determine type kind
            type_kind = 'custom'
            complexity = 1
            
            if rest.startswith('$%'):
                type_kind = 'union'
                complexity = rest.count('%') + 1
            elif rest.startswith('$:'):
                type_kind = 'cell'
                complexity = len(rest.split()) - 1
            elif rest.startswith('$@'):
                type_kind = 'atom'
            elif rest.startswith('$-'):
                type_kind = 'function'
                complexity = 2
            elif rest.startswith('$+'):
                type_kind = 'alias'
            
            return HoonType(
                name=name,
                line_number=line_num,
                type_kind=type_kind,
                complexity=complexity,
            )
        return None
    
    def _assign_arm_positions(self, ast: HoonFileAST):
        """Assign arm positions within their parent cores."""
        core_arms: Dict[int, List[HoonArm]] = {}
        for arm in ast.arms:
            depth = arm.nesting_depth
            if depth not in core_arms:
                core_arms[depth] = []
            core_arms[depth].append(arm)
        
        for depth, arms in core_arms.items():
            total = len(arms)
            for pos, arm in enumerate(arms):
                arm.position_in_core = pos
                arm.total_arms_in_core = total
    
    def _detect_ui_patterns(self, ast: HoonFileAST, lines: List[str]):
        """Detect Sail templates, HTTP handlers, and UI-related patterns.
        
        Enhanced detection includes API surface patterns that indicate UI presence:
        - JSON mark definitions (serialization boundary for JS frontends)
        - Scry endpoints (on-peek returning data)
        - Subscription paths (on-watch handlers)
        - Poke mark handling (on-poke accepting input)
        """
        sail_elements = {'div', 'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                        'span', 'a', 'img', 'ul', 'ol', 'li', 'table', 'tr', 'td',
                        'form', 'input', 'button', 'select', 'option', 'textarea',
                        'header', 'footer', 'nav', 'main', 'section', 'article',
                        'pre', 'code', 'blockquote', 'br', 'hr'}
        
        in_sail = False
        current_arm = None
        
        # Track what arms do (for API surface detection)
        arm_behaviors = {}  # arm_name -> set of behaviors
        
        for line_num, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Track current arm
            arm_match = re.match(r'^\+\+\s+(\S+)', stripped)
            if arm_match:
                current_arm = arm_match.group(1)
                arm_behaviors[current_arm] = set()
            
            # Sail blocks
            sail_match = re.match(r'^;(\w+)', stripped)
            if sail_match:
                tag = sail_match.group(1).lower()
                if tag in sail_elements:
                    ast.sail_elements += 1
                    if not in_sail:
                        ast.sail_blocks += 1
                        in_sail = True
            
            # HTTP/Eyre patterns
            if '%eyre' in stripped or 'eyre' in stripped.lower():
                if 'connect' in stripped or 'bind' in stripped:
                    ast.has_eyre_binding = True
                    ast.http_handlers += 1
                    if current_arm:
                        arm_behaviors.setdefault(current_arm, set()).add('http')
            
            if 'give-simple-payload' in stripped or 'manx' in stripped:
                ast.has_html_response = True
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('html')
            
            if 'en:json:html' in stripped or 'application/json' in stripped:
                ast.has_json_response = True
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('json')
            
            # JSON mark patterns: /mar/*.hoon files defining JSON conversion
            if 'enjs:format' in stripped or 'dejs:format' in stripped:
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('json_mark')
            
            # Scry patterns: on-peek returning data
            if current_arm == 'on-peek':
                if '%x' in stripped or '%gx' in stripped or '%gy' in stripped:
                    if current_arm:
                        arm_behaviors.setdefault(current_arm, set()).add('scry')
            
            # Subscription patterns: on-watch
            if current_arm == 'on-watch':
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('subscription')
            
            # Poke patterns: on-poke accepting marks
            if current_arm == 'on-poke':
                if '%json' in stripped or 'cage' in stripped or 'mark' in stripped:
                    if current_arm:
                        arm_behaviors.setdefault(current_arm, set()).add('poke')
            
            # JSON encoding/decoding anywhere
            if 'pairs:enjs' in stripped or 'enjs:format' in stripped:
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('json_encode')
            if 'dejs:format' in stripped or 'ot:dejs' in stripped:
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('json_decode')
            
            # Channel API patterns (subscription to events)
            if 'channel' in stripped.lower() and ('give' in stripped or 'send' in stripped):
                if current_arm:
                    arm_behaviors.setdefault(current_arm, set()).add('channel')
        
        # Aggregate: if any arm does JSON encoding/decoding/scry/subscription/poke,
        # the file has an API surface
        api_surface = set()
        for arm_name, behaviors in arm_behaviors.items():
            api_surface.update(behaviors)
        
        if api_surface:
            ast.has_json_response = ast.has_json_response or bool(api_surface & {'json', 'json_encode', 'json_decode', 'json_mark'})
            # If the file has scry, subscription, or poke handling, it serves a UI
            if api_surface & {'scry', 'subscription', 'poke', 'json_encode', 'channel'}:
                ast.has_html_response = True  # Reuse this as "has_ui_surface"

    def compute_significance_vector(self, ast: HoonFileAST) -> Dict:
        """Compute structural significance features for the file."""
        if not ast.arms:
            return {
                'filename': ast.filename,
                'total_lines': ast.total_lines,
                'total_arms': 0,
                'total_types': len(ast.types),
                'total_imports': len(ast.imports),
                'total_cores': len(ast.cores),
                'first_arm_is_standard': False,
                'standard_arm_ratio': 0,
                'max_nesting_depth': 0,
                'avg_nesting_depth': 0,
                'avg_type_complexity': 0,
                'sur_imports': sum(1 for i in ast.imports if i.import_type == 'sur'),
                'lib_imports': sum(1 for i in ast.imports if i.import_type == 'lib'),
                'code_density': round(ast.code_lines / ast.total_lines, 3) if ast.total_lines else 0,
                'comment_density': round(ast.comments / ast.total_lines, 3) if ast.total_lines else 0,
                'arm_names': [],
                'type_names': [t.name for t in ast.types],
                'type_kinds': dict(Counter(t.type_kind for t in ast.types)),
                'sail_blocks': ast.sail_blocks,
                'sail_elements': ast.sail_elements,
                'has_ui': ast.sail_elements > 0 or ast.has_html_response,
                'has_eyre_binding': ast.has_eyre_binding,
                'has_json_response': ast.has_json_response,
                'http_handlers': ast.http_handlers,
            }
        
        total_arms = len(ast.arms)
        
        # 1. First arm significance (first arm = most important?)
        first_arm_is_standard = ast.arms[0].is_standard_agent_arm if ast.arms else False
        
        # 2. Standard arm ratio (how many are standard Gall agent arms?)
        standard_count = sum(1 for a in ast.arms if a.is_standard_agent_arm)
        standard_ratio = standard_count / total_arms if total_arms > 0 else 0
        
        # 3. Nesting distribution
        depths = [a.nesting_depth for a in ast.arms]
        max_depth = max(depths) if depths else 0
        avg_depth = sum(depths) / len(depths) if depths else 0
        
        # 4. Type complexity
        type_complexities = [t.complexity for t in ast.types]
        avg_type_complexity = sum(type_complexities) / len(type_complexities) if type_complexities else 0
        
        # 5. Import diversity
        sur_imports = sum(1 for i in ast.imports if i.import_type == 'sur')
        lib_imports = sum(1 for i in ast.imports if i.import_type == 'lib')
        
        # 6. Code density
        code_ratio = ast.code_lines / ast.total_lines if ast.total_lines > 0 else 0
        comment_ratio = ast.comments / ast.total_lines if ast.total_lines > 0 else 0
        
        return {
            'filename': ast.filename,
            'total_lines': ast.total_lines,
            'total_arms': total_arms,
            'total_types': len(ast.types),
            'total_imports': len(ast.imports),
            'total_cores': len(ast.cores),
            
            # Structural features (map to optical parameters)
            'first_arm_is_standard': first_arm_is_standard,
            'standard_arm_ratio': round(standard_ratio, 3),
            'max_nesting_depth': max_depth,
            'avg_nesting_depth': round(avg_depth, 2),
            'avg_type_complexity': round(avg_type_complexity, 2),
            'sur_imports': sur_imports,
            'lib_imports': lib_imports,
            'code_density': round(code_ratio, 3),
            'comment_density': round(comment_ratio, 3),
            
            # Arm names (for pattern analysis)
            'arm_names': [a.name for a in ast.arms],
            'type_names': [t.name for t in ast.types],
            'type_kinds': dict(Counter(t.type_kind for t in ast.types)),
            
            # UI features
            'sail_blocks': ast.sail_blocks,
            'sail_elements': ast.sail_elements,
            'has_ui': ast.sail_elements > 0 or ast.has_html_response,
            'has_eyre_binding': ast.has_eyre_binding,
            'has_json_response': ast.has_json_response,
            'http_handlers': ast.http_handlers,
        }
    
    def map_to_optical_parameters(self, features: Dict) -> Dict:
        """Map structural features to optical parameters.
        
        This is the core mapping from Phase 0.3 — structural properties
        to the optical framework established in Phase 0.1.
        """
        # Refractive index: higher = more complex/dense code
        # Based on: nesting depth, type complexity, import count, code density
        n_base = 1.0
        n_nesting = features['avg_nesting_depth'] * 0.15
        n_types = features['avg_type_complexity'] * 0.1
        n_imports = min(features['total_imports'] * 0.05, 0.5)
        n_density = features['code_density'] * 0.2
        refractive_index = n_base + n_nesting + n_types + n_imports + n_density
        
        # Focal distance: deeper nesting = further from user (more abstract)
        focal_distance = 1.0 + features['max_nesting_depth'] * 0.5
        
        # Standard arm ratio -> quadrant allocation
        # High standard ratio = more structured, more quadrant-organized
        quadrant_organisation = features['standard_arm_ratio']
        
        # First arm significance -> phenomenological intensity
        # If first arm is a standard agent arm, the file has conventional structure
        first_arm_significance = 0.8 if features['first_arm_is_standard'] else 0.5
        
        return {
            'refractive_index': round(refractive_index, 3),
            'focal_distance': round(focal_distance, 2),
            'quadrant_organisation': round(quadrant_organisation, 3),
            'first_arm_significance': first_arm_significance,
            'structural_complexity': round(
                features['avg_nesting_depth'] * 0.3 +
                features['avg_type_complexity'] * 0.2 +
                features['standard_arm_ratio'] * 0.3 +
                features['code_density'] * 0.2, 3
            ),
        }


def analyze_directory(directory: str) -> List[Dict]:
    """Analyze all .hoon files in a directory."""
    parser = HoonParser()
    results = []
    
    hoon_files = sorted(Path(directory).rglob('*.hoon'))
    print(f'Found {len(hoon_files)} .hoon files in {directory}')
    
    for filepath in hoon_files:
        try:
            ast = parser.parse_file(str(filepath))
            features = parser.compute_significance_vector(ast)
            optical = parser.map_to_optical_parameters(features)
            
            result = {
                'filepath': str(filepath),
                'structural_features': features,
                'optical_parameters': optical,
            }
            results.append(result)
            
        except Exception as e:
            print(f'  Error parsing {filepath}: {e}', file=sys.stderr)
    
    return results


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Hoon AST Feature Extractor')
    parser.add_argument('path', help='File or directory to analyze')
    parser.add_argument('--output', '-o', help='Output JSON file')
    args = parser.parse_args()
    
    path = Path(args.path)
    
    if path.is_file():
        hp = HoonParser()
        ast = hp.parse_file(str(path))
        features = hp.compute_significance_vector(ast)
        optical = hp.map_to_optical_parameters(features)
        result = {'structural_features': features, 'optical_parameters': optical}
        results = [result]
    elif path.is_dir():
        results = analyze_directory(str(path))
    else:
        print(f'Error: {path} not found', file=sys.stderr)
        sys.exit(1)
    
    # Output
    output = {
        'metadata': {
            'analysis_date': datetime.now().isoformat(),
            'total_files': len(results),
            'source': str(path),
        },
        'results': results,
    }
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(output, f, indent=2)
        print(f'Output written to {args.output}')
    else:
        print(json.dumps(output, indent=2))
    
    # Summary
    print(f'\n=== Summary ===', file=sys.stderr)
    print(f'Files analyzed: {len(results)}', file=sys.stderr)
    
    if results:
        avg_n = sum(r['optical_parameters']['refractive_index'] for r in results) / len(results)
        avg_complexity = sum(r['optical_parameters']['structural_complexity'] for r in results) / len(results)
        avg_depth = sum(r['structural_features']['avg_nesting_depth'] for r in results) / len(results)
        print(f'Avg refractive index: {avg_n:.3f}', file=sys.stderr)
        print(f'Avg structural complexity: {avg_complexity:.3f}', file=sys.stderr)
        print(f'Avg nesting depth: {avg_depth:.2f}', file=sys.stderr)


if __name__ == '__main__':
    main()
