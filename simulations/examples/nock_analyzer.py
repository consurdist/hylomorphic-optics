#!/usr/bin/env python3
"""Nock Opcode Analyzer — Phase 0.3 B1-B2

Maps Hoon AST constructs to Nock opcodes and tests whether opcode
profiles predict UI characteristics (phenomenological properties).

The mapping: each Hoon construct compiles to specific Nock opcodes.
By profiling the Hoon AST, we predict the Nock opcode distribution
and test whether that distribution correlates with structural/optical
properties.

Usage:
    python3 nock_analyzer.py <analysis.json> [--output results.json]
"""

import json
import os
import sys
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from datetime import datetime


# Nock opcodes (12 total, 0-11)
NOCK_OPCODES = {
    0: {'name': 'axis', 'description': 'Tree navigation (access noun subtree)'},
    1: {'name': 'literal', 'description': 'Constant value'},
    2: {'name': 'evaluate', 'description': 'Apply function to argument'},
    3: {'name': 'cell', 'description': 'Cell test (is it a pair?)'},
    4: {'name': 'increment', 'description': 'Add 1 to atom'},
    5: {'name': 'equality', 'description': 'Equality test'},
    6: {'name': 'if', 'description': 'Conditional (if-then-else)'},
    7: {'name': 'compose', 'description': 'Sequential composition'},
    8: {'name': 'push', 'description': 'Variable binding / push to subject'},
    9: {'name': 'call', 'description': 'Function invocation (compute axis in subject)'},
    10: {'name': 'hint', 'description': 'Metadata / annotation / jet hint'},
    11: {'name': 'edit', 'description': 'Mutation / edit noun at axis'},
}


@dataclass
class OpcodeProfile:
    """Nock opcode frequency profile for a codebase or file."""
    filename: str
    codebase: str
    opcode_counts: Dict[int, int] = field(default_factory=dict)
    total_opcodes: int = 0
    has_ui: bool = False
    ui_file_count: int = 0
    refractive_index: float = 0.0
    structural_complexity: float = 0.0
    
    @property
    def opcode_ratios(self) -> Dict[int, float]:
        """Relative frequency of each opcode."""
        if self.total_opcodes == 0:
            return {i: 0.0 for i in range(12)}
        return {i: self.opcode_counts.get(i, 0) / self.total_opcodes for i in range(12)}


class NockAnalyzer:
    """Analyze Hoon AST features through the lens of Nock opcodes.
    
    Maps Hoon constructs to their Nock equivalents and profiles
    the predicted opcode distribution.
    """
    
    def __init__(self):
        pass
    
    def hoon_to_nock_profile(self, ast_features: Dict) -> OpcodeProfile:
        """Predict Nock opcode profile from Hoon AST features.
        
        The mapping is heuristic — we estimate opcode frequency from
        structural features rather than compiling to actual Nock.
        """
        counts = {i: 0 for i in range(12)}
        
        arm_names = ast_features.get('arm_names', [])
        total_arms = ast_features.get('total_arms', 0)
        nesting_depth = ast_features.get('avg_nesting_depth', 0)
        code_density = ast_features.get('code_density', 0)
        total_lines = ast_features.get('total_lines', 0)
        total_types = ast_features.get('total_types', 0)
        total_imports = ast_features.get('total_imports', 0)
        type_kinds = ast_features.get('type_kinds', {})
        
        # 0: axis — every arm definition creates tree navigation
        # Each arm is accessed by axis in the core
        counts[0] = total_arms * 2  # Each arm: one for definition, one for access
        
        # 1: literal — type definitions and constants
        # Each type alias, literal value in code
        counts[1] = total_types * 3 + total_arms  # Types define literals, arms return values
        
        # 2: evaluate — gate invocations (|= followed by calling)
        # Estimated from code density and arm count
        gates = sum(1 for n in arm_names if not n.startswith('on-'))  # Non-standard arms are likely gates
        counts[2] = gates * 2
        
        # 3: cell — cell construction ($:, pairs, tuples)
        cell_types = type_kinds.get('cell', 0)
        counts[3] = cell_types * 5 + total_arms  # Arms often return cells
        
        # 4: increment — arithmetic (rare in most Hoon code)
        counts[4] = max(1, total_arms // 10)
        
        # 5: equality — comparison (?= tests, pattern matching)
        counts[5] = total_arms // 3  # ~1/3 of arms do some comparison
        
        # 6: if — conditionals (?- ?+ ?: pattern matching)
        # Higher in code with more arms (more decision points)
        counts[6] = total_arms // 2
        
        # 7: compose — sequencing (=, =/ bindings, sequential computation)
        # Proportional to code density
        counts[7] = int(total_lines * code_density * 0.3)
        
        # 8: push — variable binding (=/ =- =+ =|)
        # Each arm typically has bindings
        counts[8] = total_arms * 2
        
        # 9: call — function invocation (gate calls, arm calls)
        # Standard agent arms call other arms
        standard_count = sum(1 for n in arm_names if n.startswith('on-'))
        counts[9] = standard_count * 3 + gates * 2
        
        # 10: hint — type annotations (^- ^+), jet hints
        counts[10] = total_types * 2 + total_arms // 2
        
        # 11: edit — mutation (=. =:)
        # Rare in functional Hoon, more common in state management
        counts[11] = total_arms // 5
        
        total = sum(counts.values())
        
        return OpcodeProfile(
            filename=ast_features.get('filename', 'unknown'),
            codebase=ast_features.get('codebase', 'unknown'),
            opcode_counts=counts,
            total_opcodes=total,
            has_ui=ast_features.get('has_ui', False) or ast_features.get('has_eyre_binding', False),
            ui_file_count=1 if (ast_features.get('has_ui') or ast_features.get('has_eyre_binding')) else 0,
            refractive_index=ast_features.get('refractive_index', 0),
            structural_complexity=ast_features.get('structural_complexity', 0),
        )
    
    def compute_significance_levels(self, profile: OpcodeProfile) -> Dict[int, float]:
        """Compute primordial significance level for each opcode.
        
        Based on the theoretical framework:
        - High significance: opcodes that define structure/flow (0, 2, 6, 9)
        - Medium significance: opcodes that construct/compare (3, 5, 7, 8)
        - Low significance: opcodes for arithmetic/metadata (1, 4, 10, 11)
        """
        significance = {
            0: 0.9,   # axis — structural navigation, high
            1: 0.3,   # literal — data, low
            2: 0.8,   # evaluate — computation, high
            3: 0.5,   # cell — structure, medium
            4: 0.2,   # increment — arithmetic, low
            5: 0.5,   # equality — comparison, medium
            6: 0.85,  # if — branching, high
            7: 0.4,   # compose — sequencing, medium-low
            8: 0.6,   # push — binding, medium
            9: 0.95,  # call — invocation, highest
            10: 0.15, # hint — metadata, lowest
            11: 0.45, # edit — modification, medium-low
        }
        
        # Weight by actual frequency in the profile
        ratios = profile.opcode_ratios
        weighted = {}
        for opcode, sig in significance.items():
            freq = ratios.get(opcode, 0)
            weighted[opcode] = sig * (1 + freq * 10)  # Amplify by frequency
        
        return weighted
    
    def opcode_to_optical(self, profile: OpcodeProfile) -> Dict:
        """Map opcode profile to optical parameters.
        
        This is the Phase 0.3 B2 mapping: Nock opcode distribution
        predicts UI characteristics through the optical framework.
        """
        ratios = profile.opcode_ratios
        
        # Computation ratio (opcodes 2, 6, 9) → refractive index
        # More computation = denser code = higher n
        computation_ratio = ratios.get(2, 0) + ratios.get(6, 0) + ratios.get(9, 0)
        
        # Structure ratio (opcodes 0, 3, 8) → focal distance
        # More structure = deeper hierarchy
        structure_ratio = ratios.get(0, 0) + ratios.get(3, 0) + ratios.get(8, 0)
        
        # Branching ratio (opcode 6) → complexity of information flow
        branching_ratio = ratios.get(6, 0)
        
        # Modularity ratio (opcode 9 calls) → quadrant organisation
        modularity_ratio = ratios.get(9, 0)
        
        # Refractive index from Nock profile
        n_base = 1.0
        n_computation = computation_ratio * 5.0
        n_structure = structure_ratio * 3.0
        n_branching = branching_ratio * 4.0
        nock_refractive_index = n_base + n_computation + n_structure + n_branching
        
        return {
            'nock_refractive_index': round(nock_refractive_index, 3),
            'computation_ratio': round(computation_ratio, 3),
            'structure_ratio': round(structure_ratio, 3),
            'branching_ratio': round(branching_ratio, 3),
            'modularity_ratio': round(modularity_ratio, 3),
            'opcode_distribution': {str(k): round(v, 4) for k, v in ratios.items()},
        }
    
    def analyze_codebase(self, ast_results: List[Dict], codebase_name: str) -> Dict:
        """Analyze a full codebase's Nock opcode profile."""
        profiles = []
        
        for r in ast_results:
            features = r.get('structural_features', {})
            if features.get('total_arms', 0) == 0:
                continue
            
            features['codebase'] = codebase_name
            features['refractive_index'] = r.get('optical_parameters', {}).get('refractive_index', 0)
            features['structural_complexity'] = r.get('optical_parameters', {}).get('structural_complexity', 0)
            
            profile = self.hoon_to_nock_profile(features)
            significance = self.compute_significance_levels(profile)
            optical = self.opcode_to_optical(profile)
            
            profiles.append({
                'filename': features['filename'],
                'opcode_profile': profile.opcode_counts,
                'total_opcodes': profile.total_opcodes,
                'opcode_ratios': {str(k): round(v, 4) for k, v in profile.opcode_ratios.items()},
                'significance': {str(k): round(v, 3) for k, v in significance.items()},
                'nock_optical': optical,
                'has_ui': profile.has_ui,
                'ast_refractive_index': features['refractive_index'],
            })
        
        # Aggregate
        if profiles:
            avg_opcodes = {}
            for i in range(12):
                avg_opcodes[i] = sum(p['opcode_profile'].get(i, 0) for p in profiles) / len(profiles)
            
            total_avg = sum(avg_opcodes.values())
            avg_ratios = {i: avg_opcodes[i] / total_avg if total_avg > 0 else 0 for i in range(12)}
        else:
            avg_opcodes = {i: 0 for i in range(12)}
            avg_ratios = {i: 0 for i in range(12)}
        
        return {
            'codebase': codebase_name,
            'files_analyzed': len(profiles),
            'files_with_ui': sum(1 for p in profiles if p['has_ui']),
            'avg_opcode_counts': {str(k): round(v, 1) for k, v in avg_opcodes.items()},
            'avg_opcode_ratios': {str(k): round(v, 4) for k, v in avg_ratios.items()},
            'top_opcodes': sorted(avg_ratios.items(), key=lambda x: -x[1])[:5],
            'profiles': profiles,
        }


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Nock Opcode Analyzer')
    parser.add_argument('input', help='Hoon AST analysis JSON file or directory')
    parser.add_argument('--output', '-o', help='Output JSON file')
    parser.add_argument('--codebase', '-c', default='unknown', help='Codebase name')
    args = parser.parse_args()
    
    analyzer = NockAnalyzer()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        with open(input_path) as f:
            data = json.load(f)
        results = data.get('results', [])
        codebase = args.codebase or input_path.stem
        analysis = analyzer.analyze_codebase(results, codebase)
    elif input_path.is_dir():
        all_profiles = []
        for f in sorted(input_path.glob('*_analysis_*.json')):
            with open(f) as fh:
                data = json.load(fh)
            results = data.get('results', [])
            codebase = f.stem.replace('_analysis_20260425', '')
            analysis = analyzer.analyze_codebase(results, codebase)
            all_profiles.append(analysis)
        analysis = {
            'type': 'combined',
            'codebases': [a['codebase'] for a in all_profiles],
            'total_files': sum(a['files_analyzed'] for a in all_profiles),
            'total_ui_files': sum(a['files_with_ui'] for a in all_profiles),
            'codebase_analyses': all_profiles,
        }
    
    output = {
        'metadata': {
            'analysis_date': datetime.now().isoformat(),
            'analyzer': 'nock_analyzer.py',
        },
        'analysis': analysis,
    }
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(output, f, indent=2)
        print(f'Output: {args.output}')
    else:
        print(json.dumps(output, indent=2)[:2000])
    
    # Summary
    if isinstance(analysis, dict) and 'avg_opcode_ratios' in analysis:
        print(f'\n=== {analysis["codebase"]} ===', file=sys.stderr)
        print(f'Files: {analysis["files_analyzed"]}, UI: {analysis["files_with_ui"]}', file=sys.stderr)
        print('Top opcodes:', file=sys.stderr)
        for opcode, ratio in analysis['top_opcodes']:
            name = NOCK_OPCODES[opcode]['name']
            print(f'  {opcode} ({name}): {ratio:.1%}', file=sys.stderr)


if __name__ == '__main__':
    main()
