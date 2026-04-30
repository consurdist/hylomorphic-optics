"""
Phase 0.4 B: Predictive Value Testing
Tests whether organizational and computational complexity predict UI presence.

Method:
1. Label files as UI-serving or not (pattern detection)
2. Univariate logistic regression: org_score -> UI, comp_score -> UI
3. Bivariate: (org_score, comp_score) -> UI
4. Compare: does 2D predict better than either 1D?
5. Per-language analysis

Date: 2026-04-30
"""

import os
import re
import json
import math
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

# Re-use the structural analyzer
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from structural_analyzer import (
    PythonAnalyzer, JavaScriptAnalyzer, RustAnalyzer, 
    BaseAnalyzer, FileMetrics
)


# === UI Pattern Detection ===

PYTHON_UI_SIGNALS = {
    # Frameworks
    'django', 'flask', 'fastapi', 'streamlit', 'gradio', 'dash',
    'pyqt', 'pyside', 'tkinter', 'kivy', 'wxpython', 'pywebview',
    # Patterns
    'render', 'template', 'view', 'route', 'endpoint', 'handler',
    'widget', 'button', 'click', 'form', 'submit', 'component',
    'app.route', 'get(', 'post(', 'put(', 'delete(',
    # HTML/CSS
    'html', 'css', 'style', 'class=', 'div>', '<form', '<button',
}

JS_UI_SIGNALS = {
    # Frameworks
    'react', 'vue', 'angular', 'svelte', 'next', 'nuxt', 'remix',
    'ember', 'backbone', 'preact', 'solid', 'qwik',
    # Patterns
    'component', 'render', 'jsx', 'createElement', 'useState',
    'useEffect', 'useRef', 'useContext', 'useMemo',
    'onClick', 'onChange', 'onSubmit', 'onMount',
    'router', 'route', 'navigate', 'link',
    'template', 'directive', 'ngFor', 'ngIf', 'v-if', 'v-for',
    # Server
    'express', 'koa', 'hapi', 'fastify', 'nest',
    'app.get', 'app.post', 'handler', 'middleware',
    # HTML
    '<div', '<button', '<form', '<input', '<select',
}

RUST_UI_SIGNALS = {
    # GUI frameworks
    'gtk', 'qt', 'iced', 'druid', 'egui', 'tao', 'winit',
    'dioxus', 'leptos', 'yew', 'sycamore',
    # Terminal UI
    'tui', 'crossterm', 'termion', 'ratatui', 'cursive',
    # Patterns
    'widget', 'button', 'click', 'handler', 'event',
    'window', 'canvas', 'view', 'scene', 'frame',
    'render', 'draw', 'paint', 'update', 'layout',
}


def detect_ui_python(filepath: str, source: str) -> Tuple[bool, List[str]]:
    """Detect if a Python file is UI-serving. Returns (is_ui, signals_found)."""
    source_lower = source.lower()
    filename = os.path.basename(filepath).lower()
    
    signals = []
    
    # File-level signals
    if filename in ['app.py', 'views.py', 'routes.py', 'main.py', 'server.py',
                     'handlers.py', 'pages.py', 'ui.py', 'gui.py',
                     'controllers.py', 'controller.py']:
        signals.append(f'filename:{filename}')
    
    # Framework imports
    for sig in ['flask', 'django', 'fastapi', 'streamlit', 'gradio', 'dash',
                'tkinter', 'pyqt5', 'pyside', 'kivy', 'wx',
                'odoo.http', 'bottle', 'tornado', 'sanic', 'starlette',
                'gi.repository', 'gi.repository.Gtk', 'gi.repository.Gdk']:
        if f'import {sig}' in source_lower or f'from {sig}' in source_lower:
            signals.append(f'import:{sig}')
    
    # Decorator patterns — expanded
    for sig in ['@app.route', '@app.get', '@app.post', '@blueprint.route',
                '@api.route', '@view_config', '@http.route', '@http.get',
                '@socketio.on', '@app.websocket']:
        if sig in source_lower:
            signals.append(f'decorator:{sig}')
    
    # Class-based patterns (Odoo, Django class views)
    for sig in ['http.controller', 'view.mixin', 'class.*controller',
                'djangorestframework', 'api.view', 'api_view']:
        if sig in source_lower:
            signals.append(f'class:{sig}')
    
    # Template/render patterns
    for sig in ['<html', '<div', '<button', '<form', '<input', 'render_template',
                'render(', 'send_file', 'jsonify', 'make_response',
                'request.render', 'template', 't-name', 'qweb']:
        if sig in source_lower:
            signals.append(f'render:{sig}')
    
    # HTML/XML template content
    if re.search(r'<template\b', source_lower) or re.search(r't-name=', source_lower):
        signals.append('xml_template')
    
    return len(signals) >= 1, signals


def detect_ui_javascript(filepath: str, source: str) -> Tuple[bool, List[str]]:
    """Detect if a JS/TS file is UI-serving."""
    source_lower = source.lower()
    filename = os.path.basename(filepath).lower()
    ext = os.path.splitext(filepath)[1].lower()
    
    signals = []
    
    # File-level
    if filename in ['app.tsx', 'app.jsx', 'index.tsx', 'index.jsx',
                     'page.tsx', 'page.jsx', 'layout.tsx', 'layout.jsx']:
        signals.append(f'filename:{filename}')
    
    if ext in ['.tsx', '.jsx']:
        signals.append(f'extension:{ext}')
    
    # Import signals
    for sig in ['react', 'vue', 'angular', 'svelte', 'next', 'preact',
                'solid-js', '@angular', 'lit', 'alpine']:
        if f"from '{sig}" in source_lower or f'from "{sig}' in source_lower or \
           f"require('{sig}" in source_lower:
            signals.append(f'import:{sig}')
    
    # JSX signals
    if re.search(r'<[A-Z]\w+', source):  # Capitalized JSX tags
        signals.append('jsx:component')
    if re.search(r'return\s*\(\s*<', source) or re.search(r'return\s*<', source):
        signals.append('jsx:return')
    
    # Hook signals
    for hook in ['useState', 'useEffect', 'useRef', 'useContext',
                 'useMemo', 'useCallback', 'useReducer']:
        if hook in source:
            signals.append(f'hook:{hook}')
    
    # Server signals
    for sig in ['express()', 'new express', 'app.get(', 'app.post(',
                'createServer', 'fastify(', 'koa()']:
        if sig in source_lower:
            signals.append(f'server:{sig}')
    
    # HTML content
    for sig in ['<div', '<button', '<form', '<input', '<select', '<canvas']:
        if sig in source_lower:
            signals.append(f'html:{sig}')
    
    return len(signals) >= 1, signals


def detect_ui_rust(filepath: str, source: str) -> Tuple[bool, List[str]]:
    """Detect if a Rust file is UI-serving."""
    source_lower = source.lower()
    filename = os.path.basename(filepath).lower()
    
    signals = []
    
    # File-level
    if filename in ['main.rs', 'app.rs', 'view.rs', 'widget.rs', 'ui.rs',
                     'window.rs', 'component.rs', 'handler.rs', 'routes.rs']:
        signals.append(f'filename:{filename}')
    
    # GUI framework imports
    for sig in ['gtk', 'iced', 'egui', 'druid', 'tao', 'winit',
                'crossterm', 'termion', 'ratatui', 'tui', 'cursive',
                'dioxus', 'leptos', 'yew', 'sycamore', 'slint',
                'fltk', 'orbtk', 'makepad']:
        if f'use {sig}' in source_lower:
            signals.append(f'use:{sig}')
    
    # Web framework imports (actix, axum, warp, rocket, tide)
    for sig in ['actix_web', 'axum', 'warp', 'rocket', 'tide',
                'hyper', 'tower', 'gotham', 'ntex']:
        if f'use {sig}' in source_lower or f'{sig}::' in source_lower:
            signals.append(f'web:{sig}')
    
    # Web server route patterns
    for sig in ['#[get(', '#[post(', '#[put(', '#[delete(',
                '#[route(', 'web::get()', 'web::post()',
                'Router::new().route', 'route("/',
                '.get(', '.post(', '.put(', '.delete(']:
        if sig in source:
            signals.append(f'route:{sig}')
    
    # Macro signals (TUI/GUI)
    for sig in ['view!', 'widget!', 'button!', 'text!', 'column!',
                'row!', 'container!', 'iced::application']:
        if sig in source_lower:
            signals.append(f'macro:{sig}')
    
    # Trait implementations
    for sig in ['impl widget', 'impl view', 'impl application',
                'fn view(', 'fn update(', 'fn style(']:
        if sig in source_lower:
            signals.append(f'trait:{sig}')
    
    # GTK signals
    for sig in ['connect_clicked', 'connect_activate', 'gtk::application',
                'gtk::window', 'gtk::button']:
        if sig in source_lower:
            signals.append(f'gtk:{sig}')
    
    # HTML/template responses
    for sig in ['html(', 'Html(', 'template(', 'handlebars',
                'askama', 'tera', 'maud']:
        if sig in source:
            signals.append(f'template:{sig}')
    
    return len(signals) >= 1, signals


def compute_density_scores(m: FileMetrics) -> Tuple[float, float]:
    """Compute organizational and computational density scores for a file."""
    lines = max(m.line_count, 1)
    
    # Organizational: module structure density
    org = (
        (m.import_count / lines) * 100 +
        (m.class_count / lines) * 100 +
        m.code_density * 10
    )
    
    # Computational: control flow density
    comp = (
        (m.branch_count / lines) * 100 +
        (m.loop_count / lines) * 100 +
        (m.arithmetic_op_count / lines) * 100
    )
    
    return org, comp


def logistic_regression_1d(x: List[float], y: List[int], lr: float = 0.01, epochs: int = 500) -> Dict:
    """Simple logistic regression: P(y=1) = sigmoid(w*x + b).
    Returns weights, loss, and pseudo-R²."""
    n = len(x)
    if n < 10 or sum(y) < 2 or sum(y) > n - 2:
        return {'w': 0, 'b': 0, 'loss': float('inf'), 'r2': 0, 'n_positive': sum(y)}
    
    # Normalize x
    x_mean = sum(x) / n
    x_std = math.sqrt(sum((xi - x_mean)**2 for xi in x) / n) or 1.0
    x_norm = [(xi - x_mean) / x_std for xi in x]
    
    w, b = 0.0, 0.0
    
    for _ in range(epochs):
        # Forward pass
        z = [w * xi + b for xi in x_norm]
        # Clip to prevent overflow
        p = [1.0 / (1.0 + math.exp(-min(max(zi, -20), 20))) for zi in z]
        
        # Gradients
        dw = sum((pi - yi) * xi for pi, yi, xi in zip(p, y, x_norm)) / n
        db = sum(pi - yi for pi, yi in zip(p, y)) / n
        
        w -= lr * dw
        b -= lr * db
    
    # Final predictions
    z = [w * xi + b for xi in x_norm]
    p = [1.0 / (1.0 + math.exp(-min(max(zi, -20), 20))) for zi in z]
    
    # Log loss
    loss = -sum(yi * math.log(max(pi, 1e-10)) + (1-yi) * math.log(max(1-pi, 1e-10)) 
                for yi, pi in zip(y, p)) / n
    
    # Pseudo R² (McFadden's)
    p_mean = sum(y) / n
    ll_null = -sum(yi * math.log(max(p_mean, 1e-10)) + (1-yi) * math.log(max(1-p_mean, 1e-10))
                   for yi in y) / n
    ll_model = -loss
    r2 = 1 - (loss / ll_null) if ll_null > 0 else 0
    
    # Accuracy
    preds = [1 if pi >= 0.5 else 0 for pi in p]
    accuracy = sum(py == y for py, y in zip(preds, y)) / n
    
    return {
        'w': round(w, 4),
        'b': round(b, 4),
        'loss': round(loss, 4),
        'r2_mcfadden': round(r2, 4),
        'accuracy': round(accuracy, 4),
        'n_positive': sum(y),
        'n_total': n,
        'base_rate': round(sum(y)/n, 4),
    }


def logistic_regression_2d(x1: List[float], x2: List[float], y: List[int],
                            lr: float = 0.01, epochs: int = 500) -> Dict:
    """Bivariate logistic regression: P(y=1) = sigmoid(w1*x1 + w2*x2 + b)."""
    n = len(x1)
    if n < 10 or sum(y) < 2 or sum(y) > n - 2:
        return {'w1': 0, 'w2': 0, 'b': 0, 'loss': float('inf'), 'r2': 0}
    
    # Normalize
    def norm(xs):
        m = sum(xs) / n
        s = math.sqrt(sum((x - m)**2 for x in xs) / n) or 1.0
        return [(x - m) / s for x in xs], m, s
    
    x1n, _, _ = norm(x1)
    x2n, _, _ = norm(x2)
    
    w1, w2, b = 0.0, 0.0, 0.0
    
    for _ in range(epochs):
        z = [w1 * a + w2 * bb + b for a, bb in zip(x1n, x2n)]
        p = [1.0 / (1.0 + math.exp(-min(max(zi, -20), 20))) for zi in z]
        
        dw1 = sum((pi - yi) * xi for pi, yi, xi in zip(p, y, x1n)) / n
        dw2 = sum((pi - yi) * xi for pi, yi, xi in zip(p, y, x2n)) / n
        db = sum(pi - yi for pi, yi in zip(p, y)) / n
        
        w1 -= lr * dw1
        w2 -= lr * dw2
        b -= lr * db
    
    # Final
    z = [w1 * a + w2 * bb + b for a, bb in zip(x1n, x2n)]
    p = [1.0 / (1.0 + math.exp(-min(max(zi, -20), 20))) for zi in z]
    
    loss = -sum(yi * math.log(max(pi, 1e-10)) + (1-yi) * math.log(max(1-pi, 1e-10))
                for yi, pi in zip(y, p)) / n
    
    p_mean = sum(y) / n
    ll_null = -sum(yi * math.log(max(p_mean, 1e-10)) + (1-yi) * math.log(max(1-p_mean, 1e-10))
                   for yi in y) / n
    r2 = 1 - (loss / ll_null) if ll_null > 0 else 0
    
    preds = [1 if pi >= 0.5 else 0 for pi in p]
    accuracy = sum(py == yy for py, yy in zip(preds, y)) / n
    
    return {
        'w1': round(w1, 4),
        'w2': round(w2, 4),
        'b': round(b, 4),
        'loss': round(loss, 4),
        'r2_mcfadden': round(r2, 4),
        'accuracy': round(accuracy, 4),
        'n_positive': sum(y),
        'n_total': n,
        'base_rate': round(sum(y)/n, 4),
    }


def run_predictive_analysis(repo_base: str, corpus_mapping: Dict[str, str]) -> Dict:
    """
    Run predictive value analysis on the corpus.
    
    Args:
        repo_base: path to corpus directory
        corpus_mapping: {repo_name: language}
    """
    analyzers = {
        'python': (PythonAnalyzer(), ['.py'], detect_ui_python),
        'javascript': (JavaScriptAnalyzer(), ['.js', '.jsx', '.ts', '.tsx', '.mjs'], detect_ui_javascript),
        'rust': (RustAnalyzer(), ['.rs'], detect_ui_rust),
    }
    
    results = {
        'per_language': {},
        'overall': {},
        'per_repo': {},
    }
    
    all_data = []  # (org, comp, is_ui, language, repo)
    
    for lang, (analyzer, exts, detect_fn) in analyzers.items():
        lang_repos = [r for r, l in corpus_mapping.items() if l == lang]
        lang_data = []
        
        for repo_name in sorted(lang_repos):
            repo_path = os.path.join(repo_base, repo_name)
            if not os.path.isdir(repo_path):
                continue
            
            metrics = analyzer.analyze_directory(repo_path, exts)
            
            repo_data = []
            for m in metrics:
                if m.line_count <= 50:
                    continue
                
                # Read source for UI detection
                fpath = os.path.join(repo_path, m.filepath)
                try:
                    with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                        source = f.read()
                except:
                    continue
                
                is_ui, signals = detect_fn(fpath, source)
                org, comp = compute_density_scores(m)
                
                record = {
                    'org': org,
                    'comp': comp,
                    'is_ui': is_ui,
                    'signals': len(signals),
                    'language': lang,
                    'repo': repo_name,
                    'file': m.filepath,
                    'lines': m.line_count,
                }
                repo_data.append(record)
                lang_data.append(record)
                all_data.append(record)
            
            # Per-repo stats
            if repo_data:
                ui_count = sum(1 for r in repo_data if r['is_ui'])
                results['per_repo'][repo_name] = {
                    'language': lang,
                    'total_files': len(repo_data),
                    'ui_files': ui_count,
                    'ui_rate': round(ui_count / len(repo_data), 4) if repo_data else 0,
                }
        
        # Per-language logistic regression
        if lang_data:
            x_org = [d['org'] for d in lang_data]
            x_comp = [d['comp'] for d in lang_data]
            y = [1 if d['is_ui'] else 0 for d in lang_data]
            
            lr_org = logistic_regression_1d(x_org, y)
            lr_comp = logistic_regression_1d(x_comp, y)
            lr_both = logistic_regression_2d(x_org, x_comp, y)
            
            results['per_language'][lang] = {
                'n_files': len(lang_data),
                'n_ui': sum(y),
                'ui_rate': round(sum(y) / len(y), 4),
                'univariate_org': lr_org,
                'univariate_comp': lr_comp,
                'bivariate': lr_both,
            }
    
    # Overall
    if all_data:
        x_org = [d['org'] for d in all_data]
        x_comp = [d['comp'] for d in all_data]
        y = [1 if d['is_ui'] else 0 for d in all_data]
        
        lr_org = logistic_regression_1d(x_org, y)
        lr_comp = logistic_regression_1d(x_comp, y)
        lr_both = logistic_regression_2d(x_org, x_comp, y)
        
        results['overall'] = {
            'n_files': len(all_data),
            'n_ui': sum(y),
            'ui_rate': round(sum(y) / len(y), 4),
            'univariate_org': lr_org,
            'univariate_comp': lr_comp,
            'bivariate': lr_both,
        }
    
    return results


if __name__ == '__main__':
    print("Phase 0.4 B: Predictive Value Analysis — loaded.")
    print("Use run_predictive_analysis() to analyze corpus.")
