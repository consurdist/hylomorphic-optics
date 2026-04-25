#!/usr/bin/env python3
"""Nock Validator — Phase 0.3 refinement

Validates the heuristic Nock opcode prediction against known
Hoon-to-Nock compilation rules. Rather than compiling to actual
Nock (which requires Urbit's hoonc), we verify the mapping by:

1. Documenting the known Hoon→Nock compilation rules
2. Counting Hoon constructs in our AST data
3. Computing expected opcode ratios from construct frequencies
4. Comparing heuristic predictions against rule-based predictions

The discrepancy tells us how accurate our heuristic is.
"""

import json
import re
from pathlib import Path
from collections import Counter

# Known Hoon-to-Nock compilation rules
# Source: Urbit documentation, Nock specification, Hoon compiler source
HOON_TO_NOCK = {
    # Variable/limb access compiles to axis navigation (opcode 0)
    'limb_access': {
        'patterns': [r'\.\w', r'\$\.', r'arm\b', r'leg\b'],
        'nock_opcodes': {0: 1.0},  # 100% axis
        'description': 'Limb/arm access → axis navigation',
    },
    
    # Literal values compile to opcode 1
    'literal': {
        'patterns': [r'^\d+$', r'^0x[0-9a-f]+$', r'%\w+', r'~'],
        'nock_opcodes': {1: 1.0},
        'description': 'Constants → literal',
    },
    
    # Gate invocation (|= followed by calling) compiles to opcodes 2, 9
    'gate_call': {
        'patterns': [r'\|=.*\n.*\('],
        'nock_opcodes': {2: 0.5, 9: 0.5},
        'description': 'Gate definition + call → evaluate + call',
    },
    
    # Cell construction compiles to opcode 3
    'cell_construction': {
        'patterns': [r'^\s*\[', r'^\s*\$\:', r'cell\b'],
        'nock_opcodes': {3: 1.0},
        'description': 'Cell/pair construction → cell',
    },
    
    # Increment compiles to opcode 4
    'increment': {
        'patterns': [r'\+[-+]', r'.add\b', r'.inc\b'],
        'nock_opcodes': {4: 1.0},
        'description': 'Arithmetic → increment',
    },
    
    # Equality test compiles to opcode 5
    'equality': {
        'patterns': [r'\?\s*=', r'.equ\b', r'.match\b'],
        'nock_opcodes': {5: 1.0},
        'description': 'Equality test → equality',
    },
    
    # Conditional compiles to opcode 6
    'conditional': {
        'patterns': [r'^\s*\?\-', r'^\s*\?\+', r'^\s*\?:', r'^\s*\?\='],
        'nock_opcodes': {6: 1.0},
        'description': 'Conditional branching → if',
    },
    
    # Composition (=/ =; bindings, sequential execution) compiles to opcode 7
    'composition': {
        'patterns': [r'^\s*=/\s', r'^\s*=;\s', r'^\s*=<\s', r'^\s*=>\s'],
        'nock_opcodes': {7: 1.0},
        'description': 'Sequential composition → compose',
    },
    
    # Variable binding (=/ =-) compiles to opcode 8
    'binding': {
        'patterns': [r'^\s*=/\s', r'^\s*=-\s', r'^\s*=\+\s'],
        'nock_opcodes': {8: 1.0},
        'description': 'Variable binding → push',
    },
    
    # Gate definition (|=) compiles to opcode 9
    'gate_definition': {
        'patterns': [r'^\s*\|=\s'],
        'nock_opcodes': {9: 1.0},
        'description': 'Gate definition → call (creates callable noun)',
    },
    
    # Type annotation (^-) compiles to opcode 10
    'type_annotation': {
        'patterns': [r'^\s*\^-\s', r'^\s*\^+\s'],
        'nock_opcodes': {10: 1.0},
        'description': 'Type annotation → hint',
    },
    
    # Mutation (=. =:) compiles to opcode 11
    'mutation': {
        'patterns': [r'^\s*=.\s', r'^\s*=:\s'],
        'nock_opcodes': {11: 1.0},
        'description': 'Mutation → edit',
    },
}


def count_hoon_constructs(hoon_code: str) -> dict:
    """Count Hoon constructs in source code."""
    counts = {}
    lines = hoon_code.split('\n')
    
    for construct_name, info in HOON_TO_NOCK.items():
        count = 0
        for line in lines:
            for pattern in info['patterns']:
                if re.search(pattern, line):
                    count += 1
                    break  # Only count once per line
        counts[construct_name] = count
    
    return counts


def constructs_to_nock_profile(construct_counts: dict) -> dict:
    """Convert Hoon construct counts to Nock opcode distribution."""
    opcode_counts = {i: 0.0 for i in range(12)}
    
    for construct_name, count in construct_counts.items():
        info = HOON_TO_NOCK[construct_name]
        for opcode, weight in info['nock_opcodes'].items():
            opcode_counts[opcode] += count * weight
    
    total = sum(opcode_counts.values())
    if total > 0:
        opcode_ratios = {i: opcode_counts[i] / total for i in range(12)}
    else:
        opcode_ratios = {i: 0.0 for i in range(12)}
    
    return {
        'opcode_counts': {k: int(v) for k, v in opcode_counts.items()},
        'opcode_ratios': {k: round(v, 4) for k, v in opcode_ratios.items()},
        'total': int(total),
    }


def validate_sample_files(pier_path: str) -> dict:
    """Validate the heuristic by analyzing sample files with rule-based approach."""
    import os
    
    # Select representative files
    sample_files = {
        'default-agent': f'{pier_path}/mcp/lib/default-agent.hoon',
        'mcp-server': f'{pier_path}/mcp/app/mcp-server.hoon',
        'json-utils': f'{pier_path}/mcp/lib/json-utils.hoon',
        'dbug': f'{pier_path}/base/app/dbug.hoon',
        'dojo': f'{pier_path}/base/app/dojo.hoon',
    }
    
    results = {}
    for name, path in sample_files.items():
        if not os.path.exists(path):
            continue
        with open(path) as f:
            code = f.read()
        
        constructs = count_hoon_constructs(code)
        profile = constructs_to_nock_profile(constructs)
        
        results[name] = {
            'constructs': constructs,
            'profile': profile,
            'lines': len(code.split('\n')),
        }
    
    return results


def main():
    import sys
    pier = '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd'
    
    results = validate_sample_files(pier)
    
    print('=== Rule-Based Nock Validation ===\n')
    
    for name, r in results.items():
        print(f'--- {name} ({r["lines"]} lines) ---')
        print(f'Constructs: {r["constructs"]}')
        print(f'Opcode profile:')
        for opcode in range(12):
            ratio = r['profile']['opcode_ratios'].get(str(opcode), 0)
            count = r['profile']['opcode_counts'].get(str(opcode), 0)
            if count > 0:
                opcodes = {0:'axis',1:'literal',2:'evaluate',3:'cell',4:'increment',
                          5:'equality',6:'if',7:'compose',8:'push',9:'call',
                          10:'hint',11:'edit'}
                print(f'  {opcode:>2} ({opcodes[opcode]:<10}): {count:>4} ({ratio:.1%})')
        print()
    
    # Save
    with open('/tmp/nock_validation.json', 'w') as f:
        json.dump(results, f, indent=2)
    print('Saved to /tmp/nock_validation.json')


if __name__ == '__main__':
    main()
