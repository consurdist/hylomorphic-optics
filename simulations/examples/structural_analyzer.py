"""
Phase 0.4: Language-Agnostic Structural Analyzer
Computes two independent structural measures per file:
  - Organizational: HOW code is arranged (nesting, imports, density, hierarchy)
  - Computational: WHAT code computes (branching, operations, calls, arithmetic)

Tests orthogonality: Pearson correlation between the two measures.

Date: 2026-04-30
"""

import os
import re
import json
import math
import ast
import tokenize
import io
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from collections import defaultdict


@dataclass
class FileMetrics:
    """Structural metrics for a single file."""
    filepath: str
    language: str
    file_size: int = 0
    line_count: int = 0

    # Organizational measures
    max_nesting_depth: int = 0
    avg_nesting_depth: float = 0.0
    import_count: int = 0
    class_count: int = 0
    function_count: int = 0
    code_density: float = 0.0  # code_lines / total_lines
    hierarchy_depth: int = 0  # max class nesting or function nesting

    # Computational measures
    branch_count: int = 0  # if/else/match/switch/ternary
    loop_count: int = 0
    function_call_count: int = 0
    arithmetic_op_count: int = 0
    comparison_op_count: int = 0
    assignment_count: int = 0
    return_count: int = 0

    # Derived scores (normalized within corpus)
    organizational_score: float = 0.0
    computational_score: float = 0.0

    # UI detection (from Phase 0.3 methodology)
    has_ui_signals: bool = False
    ui_signal_count: int = 0


class BaseAnalyzer:
    """Base class for language-specific analyzers."""

    def __init__(self):
        self.file_metrics: List[FileMetrics] = []

    def analyze_file(self, filepath: str) -> Optional[FileMetrics]:
        raise NotImplementedError

    def analyze_directory(self, directory: str, extensions: List[str]) -> List[FileMetrics]:
        """Analyze all files with given extensions in directory."""
        results = []
        for root, dirs, files in os.walk(directory):
            # Skip hidden, node_modules, __pycache__, target, .git, venv
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in
                       ['node_modules', '__pycache__', 'target', 'venv', 'env',
                        'dist', 'build', '.tox', '.mypy_cache', 'vendor']]

            for fname in files:
                if any(fname.endswith(ext) for ext in extensions):
                    filepath = os.path.join(root, fname)
                    try:
                        metrics = self.analyze_file(filepath)
                        if metrics:
                            results.append(metrics)
                    except Exception as e:
                        # Skip files that fail to parse (binary, encoding issues)
                        pass
        self.file_metrics = results
        return results

    def compute_derived_scores(self, metrics_list: List[FileMetrics]):
        """Normalize organizational and computational scores to [0, 1].
        
        CRITICAL: Uses DENSITY measures (per line), not raw counts.
        Raw counts are confounded by file size (r > 0.9 with file size).
        Density measures reveal true structural independence (r ≈ 0).
        """
        if not metrics_list:
            return

        org_raw = []
        comp_raw = []

        for m in metrics_list:
            lines = max(m.line_count, 1)
            
            # Organizational: density measures (per line) + depth measures
            org = (
                m.max_nesting_depth * 2.0 +
                m.avg_nesting_depth * 1.5 +
                (m.import_count / lines) * 50.0 +   # imports per line
                (m.class_count / lines) * 100.0 +    # classes per line
                (m.function_count / lines) * 50.0 +   # functions per line
                m.code_density * 5.0 +
                m.hierarchy_depth * 2.0
            )
            # Computational: density measures (per line) + operation ratios
            comp = (
                (m.branch_count / lines) * 50.0 +     # branches per line
                (m.loop_count / lines) * 50.0 +        # loops per line
                (m.function_call_count / lines) * 20.0 + # calls per line
                (m.arithmetic_op_count / lines) * 30.0 + # arithmetic per line
                (m.comparison_op_count / lines) * 30.0 + # comparisons per line
                (m.assignment_count / lines) * 20.0 +   # assignments per line
                (m.return_count / lines) * 30.0         # returns per line
            )
            org_raw.append(org)
            comp_raw.append(comp)

        # Normalize to [0, 1]
        org_min, org_max = min(org_raw), max(org_raw)
        comp_min, comp_max = min(comp_raw), max(comp_raw)

        org_range = org_max - org_min if org_max > org_min else 1.0
        comp_range = comp_max - comp_min if comp_max > comp_min else 1.0

        for i, m in enumerate(metrics_list):
            m.organizational_score = (org_raw[i] - org_min) / org_range
            m.computational_score = (comp_raw[i] - comp_min) / comp_range

    @staticmethod
    def pearson_correlation(x: List[float], y: List[float]) -> float:
        """Compute Pearson correlation coefficient."""
        n = len(x)
        if n < 3:
            return 0.0

        mean_x = sum(x) / n
        mean_y = sum(y) / n

        cov = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
        std_x = math.sqrt(sum((xi - mean_x) ** 2 for xi in x))
        std_y = math.sqrt(sum((yi - mean_y) ** 2 for yi in y))

        if std_x == 0 or std_y == 0:
            return 0.0

        return cov / (std_x * std_y)


class PythonAnalyzer(BaseAnalyzer):
    """Python structural analyzer using ast module."""

    def analyze_file(self, filepath: str) -> Optional[FileMetrics]:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()

        if not source.strip():
            return None

        try:
            tree = ast.parse(source)
        except SyntaxError:
            return None

        metrics = FileMetrics(
            filepath=filepath,
            language='python',
            file_size=len(source),
            line_count=source.count('\n') + 1
        )

        # Count code vs blank/comment lines
        lines = source.split('\n')
        code_lines = sum(1 for l in lines if l.strip() and not l.strip().startswith('#'))
        metrics.code_density = code_lines / max(len(lines), 1)

        # Walk AST
        self._walk_node(tree, metrics, depth=0)
        return metrics

    def _walk_node(self, node, metrics: FileMetrics, depth: int, class_depth: int = 0):
        """Recursively walk AST, collecting metrics."""
        metrics.max_nesting_depth = max(metrics.max_nesting_depth, depth)

        # Imports
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            metrics.import_count += len(getattr(node, 'names', [])) or 1

        # Classes
        elif isinstance(node, ast.ClassDef):
            metrics.class_count += 1
            class_depth += 1
            metrics.hierarchy_depth = max(metrics.hierarchy_depth, class_depth)

            # UI signal detection
            base_names = [self._get_name(base) for base in node.bases]
            if any(n in ['QWidget', 'QMainWindow', 'QDialog', 'Frame', 'Window',
                          'View', 'Component', 'App', 'Application'] for n in base_names):
                metrics.has_ui_signals = True
                metrics.ui_signal_count += 1

        # Functions
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            metrics.function_count += 1

            # UI signal detection
            name = node.name.lower()
            if any(sig in name for sig in ['render', 'display', 'draw', 'paint',
                                            'show', 'view', 'widget', 'button',
                                            'click', 'handle_click', 'on_click',
                                            'route', 'endpoint', 'handler']):
                metrics.has_ui_signals = True
                metrics.ui_signal_count += 1

        # Branching
        elif isinstance(node, ast.If):
            metrics.branch_count += 1
        elif isinstance(node, (ast.While, ast.For)):
            metrics.loop_count += 1
        elif isinstance(node, ast.Match):
            metrics.branch_count += len(node.cases)

        # Function calls
        elif isinstance(node, ast.Call):
            metrics.function_call_count += 1

        # Arithmetic
        elif isinstance(node, ast.BinOp):
            metrics.arithmetic_op_count += 1
        elif isinstance(node, ast.Compare):
            metrics.comparison_op_count += 1

        # Assignments
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            metrics.assignment_count += 1

        # Returns
        elif isinstance(node, ast.Return):
            metrics.return_count += 1

        # UI signal detection in decorators
        if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
            for dec in node.decorator_list:
                dec_name = self._get_name(dec)
                if any(sig in dec_name.lower() for sig in ['route', 'app.get', 'app.post',
                                                            'click', 'handler', 'event']):
                    metrics.has_ui_signals = True
                    metrics.ui_signal_count += 1

        # Recurse into children
        for child in ast.iter_child_nodes(node):
            child_depth = depth + 1 if self._increases_depth(node) else depth
            child_class = class_depth + 1 if isinstance(node, ast.ClassDef) else class_depth
            self._walk_node(child, metrics, child_depth, child_class)

        # Compute average nesting (approximation via depth sum / node count)
        metrics.avg_nesting_depth = metrics.max_nesting_depth * 0.4  # heuristic

    def _increases_depth(self, node) -> bool:
        """Does this node increase logical nesting depth?"""
        return isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                  ast.ClassDef, ast.If, ast.For, ast.While,
                                  ast.With, ast.Try, ast.ExceptHandler,
                                  ast.Match, ast.match_case))

    def _get_name(self, node) -> str:
        """Extract name from AST node."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Subscript):
            return self._get_name(node.value)
        return ""


class JavaScriptAnalyzer(BaseAnalyzer):
    """JavaScript/TypeScript structural analyzer using regex patterns."""

    def __init__(self):
        super().__init__()
        # Patterns for JS/TS structural features
        self.import_pattern = re.compile(
            r'(?:import\s+.*?from\s+["\']|require\s*\(["\']|const\s+\w+\s*=\s*require)'
        )
        self.class_pattern = re.compile(r'\bclass\s+\w+')
        self.function_pattern = re.compile(
            r'\b(?:function\s+\w+|(?:const|let|var)\s+\w+\s*=\s*(?:async\s+)?(?:function|\([^)]*\)\s*=>|[^=]*=>))'
        )
        self.branch_pattern = re.compile(
            r'\b(?:if\s*\(|else\s+if|\?\s*[^?:]|switch\s*\(|case\s+|default\s*:)'
        )
        self.loop_pattern = re.compile(
            r'\b(?:for\s*\(|while\s*\(|do\s*\{|\.forEach|\.map\(|\.filter\(|\.reduce\()'
        )
        self.call_pattern = re.compile(r'\w+\s*\(')
        self.arith_pattern = re.compile(r'[+\-*/%](?!=)(?![+/])')
        self.compare_pattern = re.compile(r'(?:===?|!==?|<=?|>=?|&&|\|\|)')
        self.assign_pattern = re.compile(r'(?:=\s*(?!=)|\+=|-=|\*=|/=)')
        self.return_pattern = re.compile(r'\breturn\b')

    def analyze_file(self, filepath: str) -> Optional[FileMetrics]:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()

        if not source.strip():
            return None

        # Skip minified files (heuristic: very long lines)
        lines = source.split('\n')
        if lines and max(len(l) for l in lines) > 500:
            return None

        metrics = FileMetrics(
            filepath=filepath,
            language='javascript',
            file_size=len(source),
            line_count=len(lines)
        )

        # Code density
        code_lines = sum(1 for l in lines
                        if l.strip()
                        and not l.strip().startswith('//')
                        and not l.strip().startswith('/*')
                        and not l.strip().startswith('*'))
        metrics.code_density = code_lines / max(len(lines), 1)

        # Nesting depth via brace counting
        metrics.max_nesting_depth = self._compute_nesting_depth(source)
        metrics.avg_nesting_depth = metrics.max_nesting_depth * 0.4

        # Count features
        metrics.import_count = len(self.import_pattern.findall(source))
        metrics.class_count = len(self.class_pattern.findall(source))
        metrics.function_count = len(self.function_pattern.findall(source))
        metrics.branch_count = len(self.branch_pattern.findall(source))
        metrics.loop_count = len(self.loop_pattern.findall(source))

        # Function calls (rough: word followed by open paren, minus keywords)
        calls = self.call_pattern.findall(source)
        keywords = {'if', 'for', 'while', 'switch', 'catch', 'function', 'return', 'typeof', 'instanceof'}
        metrics.function_call_count = sum(1 for c in calls if c.strip('(').strip() not in keywords)

        metrics.arithmetic_op_count = len(self.arith_pattern.findall(source))
        metrics.comparison_op_count = len(self.compare_pattern.findall(source))
        metrics.assignment_count = len(self.assign_pattern.findall(source))
        metrics.return_count = len(self.return_pattern.findall(source))

        # Hierarchy depth: class + function nesting
        metrics.hierarchy_depth = metrics.class_count + min(metrics.function_count // 5, 5)

        # UI signal detection
        ui_patterns = ['render', 'component', 'widget', 'button', 'click', 'handler',
                       'useState', 'useEffect', 'jsx', 'createElement', 'react',
                       'vue', 'angular', 'svelte', 'onSubmit', 'onClick', 'onChange',
                       'router', 'express', 'app.get', 'app.post', 'handler']
        source_lower = source.lower()
        for pat in ui_patterns:
            if pat.lower() in source_lower:
                metrics.has_ui_signals = True
                metrics.ui_signal_count += 1

        return metrics

    def _compute_nesting_depth(self, source: str) -> int:
        """Compute max nesting depth via brace counting."""
        # Remove strings and comments
        cleaned = re.sub(r'//.*$', '', source, flags=re.MULTILINE)
        cleaned = re.sub(r'/\*.*?\*/', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'"[^"]*"', '""', cleaned)
        cleaned = re.sub(r"'[^']*'", "''", cleaned)
        cleaned = re.sub(r'`[^`]*`', '``', cleaned)

        max_depth = 0
        current_depth = 0
        for char in cleaned:
            if char == '{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == '}':
                current_depth = max(0, current_depth - 1)
        return max_depth


class RustAnalyzer(BaseAnalyzer):
    """Rust structural analyzer using regex patterns."""

    def __init__(self):
        super().__init__()
        self.use_pattern = re.compile(r'\buse\s+')
        self.mod_pattern = re.compile(r'\bmod\s+\w+')
        self.struct_pattern = re.compile(r'\b(?:struct|enum|trait|impl)\s+\w+')
        self.fn_pattern = re.compile(r'\bfn\s+\w+')
        self.branch_pattern = re.compile(r'\b(?:if\s|else\s|match\s|\b=>)')
        self.loop_pattern = re.compile(r'\b(?:for\s|while\s|loop\s*\{)')
        self.call_pattern = re.compile(r'\w+\s*\(')
        self.arith_pattern = re.compile(r'[+\-*/%](?!=)(?![+/])')
        self.compare_pattern = re.compile(r'(?:==|!=|<=?|>=?|&&|\|\|)')
        self.assign_pattern = re.compile(r'\blet\s+(?:mut\s+)?\w+')
        self.return_pattern = re.compile(r'\breturn\b')

    def analyze_file(self, filepath: str) -> Optional[FileMetrics]:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            source = f.read()

        if not source.strip():
            return None

        lines = source.split('\n')
        metrics = FileMetrics(
            filepath=filepath,
            language='rust',
            file_size=len(source),
            line_count=len(lines)
        )

        # Code density
        code_lines = sum(1 for l in lines
                        if l.strip()
                        and not l.strip().startswith('//')
                        and not l.strip().startswith('/*')
                        and not l.strip().startswith('*'))
        metrics.code_density = code_lines / max(len(lines), 1)

        # Nesting depth
        metrics.max_nesting_depth = self._compute_nesting_depth(source)
        metrics.avg_nesting_depth = metrics.max_nesting_depth * 0.4

        # Count features
        metrics.import_count = len(self.use_pattern.findall(source))
        metrics.class_count = len(self.struct_pattern.findall(source))  # struct/enum/trait/impl
        metrics.function_count = len(self.fn_pattern.findall(source))
        metrics.branch_count = len(self.branch_pattern.findall(source))
        metrics.loop_count = len(self.loop_pattern.findall(source))

        calls = self.call_pattern.findall(source)
        keywords = {'if', 'for', 'while', 'match', 'fn', 'let', 'return', 'use', 'mod',
                     'pub', 'mut', 'self', 'Self', 'impl', 'struct', 'enum', 'trait'}
        metrics.function_call_count = sum(1 for c in calls if c.strip('(').strip() not in keywords)

        metrics.arithmetic_op_count = len(self.arith_pattern.findall(source))
        metrics.comparison_op_count = len(self.compare_pattern.findall(source))
        metrics.assignment_count = len(self.assign_pattern.findall(source))
        metrics.return_count = len(self.return_pattern.findall(source))

        # Hierarchy
        metrics.hierarchy_depth = metrics.class_count + min(metrics.function_count // 5, 5)

        # UI signal detection
        ui_patterns = ['gtk', 'qt', 'iced', 'druid', 'egui', 'tao', 'winit',
                       'render', 'widget', 'button', 'click', 'handler', 'event',
                       'window', 'canvas', 'view', 'scene', 'frame']
        source_lower = source.lower()
        for pat in ui_patterns:
            if pat in source_lower:
                metrics.has_ui_signals = True
                metrics.ui_signal_count += 1

        return metrics

    def _compute_nesting_depth(self, source: str) -> int:
        """Compute max nesting depth via brace counting."""
        cleaned = re.sub(r'//.*$', '', source, flags=re.MULTILINE)
        cleaned = re.sub(r'/\*.*?\*/', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'"[^"]*"', '""', cleaned)

        max_depth = 0
        current_depth = 0
        for char in cleaned:
            if char == '{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == '}':
                current_depth = max(0, current_depth - 1)
        return max_depth


def run_corpus_analysis(repo_base: str, corpus_file: str = None) -> Dict:
    """
    Run structural analysis on a cloned corpus.
    
    Args:
        repo_base: directory containing cloned repos
        corpus_file: optional JSON file mapping repo names to language
    """
    analyzers = {
        '.py': PythonAnalyzer(),
        '.js': JavaScriptAnalyzer(),
        '.jsx': JavaScriptAnalyzer(),
        '.ts': JavaScriptAnalyzer(),
        '.tsx': JavaScriptAnalyzer(),
        '.mjs': JavaScriptAnalyzer(),
        '.rs': RustAnalyzer(),
    }

    all_metrics = []

    for repo_name in sorted(os.listdir(repo_base)):
        repo_path = os.path.join(repo_base, repo_name)
        if not os.path.isdir(repo_path) or repo_name.startswith('.'):
            continue

        print(f"  Analyzing {repo_name}...")
        repo_metrics = []

        for ext, analyzer in analyzers.items():
            metrics = analyzer.analyze_directory(repo_path, [ext])
            for m in metrics:
                m.filepath = os.path.relpath(m.filepath, repo_path)
            repo_metrics.extend(metrics)

        print(f"    Found {len(repo_metrics)} files")
        all_metrics.extend(repo_metrics)

    # Compute derived scores across entire corpus
    base = BaseAnalyzer()
    base.compute_derived_scores(all_metrics)

    return {
        'total_files': len(all_metrics),
        'metrics': [asdict(m) for m in all_metrics],
    }


def compute_orthogonality(metrics_list: List[FileMetrics], min_files: int = 10) -> Dict:
    """Test orthogonality between organizational and computational scores."""
    if len(metrics_list) < min_files:
        return {'error': f'Insufficient files: {len(metrics_list)} < {min_files}'}

    org_scores = [m.organizational_score for m in metrics_list]
    comp_scores = [m.computational_score for m in metrics_list]

    base = BaseAnalyzer()
    r = base.pearson_correlation(org_scores, comp_scores)

    # Also test on non-zero files (exclude trivially empty files)
    non_trivial = [m for m in metrics_list if m.line_count > 10]
    if len(non_trivial) >= min_files:
        org_nt = [m.organizational_score for m in non_trivial]
        comp_nt = [m.computational_score for m in non_trivial]
        r_nt = base.pearson_correlation(org_nt, comp_nt)
    else:
        r_nt = r

    return {
        'all_files': len(metrics_list),
        'non_trivial_files': len(non_trivial),
        'pearson_r_all': round(r, 4),
        'pearson_r_non_trivial': round(r_nt, 4),
        'orthogonal': abs(r_nt) < 0.1,
        'org_mean': round(sum(org_scores) / len(org_scores), 4),
        'comp_mean': round(sum(comp_scores) / len(comp_scores), 4),
        'org_std': round(math.sqrt(sum((x - sum(org_scores)/len(org_scores))**2 for x in org_scores) / len(org_scores)), 4),
        'comp_std': round(math.sqrt(sum((x - sum(comp_scores)/len(comp_scores))**2 for x in comp_scores) / len(comp_scores)), 4),
    }


if __name__ == '__main__':
    print("Phase 0.4 Structural Analyzer — loaded.")
    print("Analyzers available: Python, JavaScript, Rust")
    print("Use run_corpus_analysis() to analyze a directory of repos.")
