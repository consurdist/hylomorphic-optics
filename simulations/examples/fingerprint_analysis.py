"""
Phase 0.4 C: 2D Code Fingerprint (Repository Level)

Computes each repository's aggregate position in (organizational, computational) space.
Tests whether the 2D position predicts UI characteristics.

Shift from file-level to repo-level: significance is relational, not intrinsic.

Date: 2026-04-30
"""

import os
import json
import math
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from structural_analyzer import (
    PythonAnalyzer, JavaScriptAnalyzer, RustAnalyzer, BaseAnalyzer, FileMetrics
)
from predictive_analysis import detect_ui_python, detect_ui_javascript, detect_ui_rust


@dataclass
class RepoFingerprint:
    """2D code fingerprint for a repository."""
    name: str
    language: str
    
    # File counts
    total_files: int = 0
    non_trivial_files: int = 0
    ui_files: int = 0
    
    # 2D position (mean density scores across non-trivial files)
    org_mean: float = 0.0
    comp_mean: float = 0.0
    org_std: float = 0.0
    comp_std: float = 0.0
    
    # Distribution characteristics
    org_skew: float = 0.0  # positive = long tail of high-org files
    comp_skew: float = 0.0
    
    # UI characteristics
    ui_rate: float = 0.0
    
    # File size characteristics
    mean_lines: float = 0.0
    median_lines: float = 0.0
    max_lines: int = 0
    
    # Structural diversity
    org_gini: float = 0.0  # inequality of org scores across files
    comp_gini: float = 0.0


def compute_gini(values: List[float]) -> float:
    """Compute Gini coefficient (inequality measure). 0 = perfect equality, 1 = perfect inequality."""
    if not values or len(values) < 2:
        return 0.0
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    total = sum(sorted_vals)
    if total == 0:
        return 0.0
    cumulative = 0
    gini_sum = 0
    for i, v in enumerate(sorted_vals):
        cumulative += v
        gini_sum += (2 * (i + 1) - n - 1) * v
    return gini_sum / (n * total)


def compute_skewness(values: List[float]) -> float:
    """Compute skewness (third standardized moment)."""
    n = len(values)
    if n < 3:
        return 0.0
    mean = sum(values) / n
    std = math.sqrt(sum((x - mean)**2 for x in values) / n)
    if std == 0:
        return 0.0
    return sum(((x - mean) / std)**3 for x in values) / n


def compute_repo_fingerprint(repo_path: str, repo_name: str, language: str,
                              analyzer, extensions: List[str],
                              detect_fn) -> Optional[RepoFingerprint]:
    """Compute the 2D fingerprint for a single repository."""
    
    metrics = analyzer.analyze_directory(repo_path, extensions)
    if not metrics:
        return None
    
    # Filter non-trivial
    nt = [m for m in metrics if m.line_count > 50]
    if len(nt) < 5:
        return None
    
    # Compute density scores
    org_scores = []
    comp_scores = []
    ui_count = 0
    line_counts = []
    
    for m in nt:
        lines = max(m.line_count, 1)
        org = (m.import_count / lines) * 100 + (m.class_count / lines) * 100 + m.code_density * 10
        comp = (m.branch_count / lines) * 100 + (m.loop_count / lines) * 100 + (m.arithmetic_op_count / lines) * 100
        org_scores.append(org)
        comp_scores.append(comp)
        line_counts.append(m.line_count)
        
        # UI detection
        fpath = os.path.join(repo_path, m.filepath)
        try:
            with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                source = f.read()
            is_ui, _ = detect_fn(fpath, source)
            if is_ui:
                ui_count += 1
        except:
            pass
    
    if not org_scores:
        return None
    
    n = len(org_scores)
    org_mean = sum(org_scores) / n
    comp_mean = sum(comp_scores) / n
    org_std = math.sqrt(sum((x - org_mean)**2 for x in org_scores) / n)
    comp_std = math.sqrt(sum((x - comp_mean)**2 for x in comp_scores) / n)
    
    return RepoFingerprint(
        name=repo_name,
        language=language,
        total_files=len(metrics),
        non_trivial_files=n,
        ui_files=ui_count,
        org_mean=round(org_mean, 4),
        comp_mean=round(comp_mean, 4),
        org_std=round(org_std, 4),
        comp_std=round(comp_std, 4),
        org_skew=round(compute_skewness(org_scores), 4),
        comp_skew=round(compute_skewness(comp_scores), 4),
        ui_rate=round(ui_count / n, 4) if n > 0 else 0,
        mean_lines=round(sum(line_counts) / n, 1),
        median_lines=sorted(line_counts)[n // 2],
        max_lines=max(line_counts),
        org_gini=round(compute_gini(org_scores), 4),
        comp_gini=round(compute_gini(comp_scores), 4),
    )


def run_fingerprint_analysis(repo_base: str, corpus_mapping: Dict[str, str]) -> Dict:
    """Compute 2D fingerprints for all repos."""
    
    analyzers = {
        'python': (PythonAnalyzer(), ['.py'], detect_ui_python),
        'javascript': (JavaScriptAnalyzer(), ['.js', '.jsx', '.ts', '.tsx', '.mjs'], detect_ui_javascript),
        'rust': (RustAnalyzer(), ['.rs'], detect_ui_rust),
    }
    
    fingerprints = []
    
    for lang, (analyzer, exts, detect_fn) in analyzers.items():
        for repo_name in sorted(corpus_mapping.keys()):
            if corpus_mapping[repo_name] != lang:
                continue
            repo_path = os.path.join(repo_base, repo_name)
            if not os.path.isdir(repo_path):
                continue
            
            fp = compute_repo_fingerprint(repo_path, repo_name, lang, analyzer, exts, detect_fn)
            if fp:
                fingerprints.append(fp)
    
    return {
        'fingerprints': [vars(fp) for fp in fingerprints],
        'n_repos': len(fingerprints),
    }


if __name__ == '__main__':
    print("Phase 0.4 C: 2D Code Fingerprint — loaded.")
