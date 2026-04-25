#!/usr/bin/env python3
"""LCARS Semantic Analysis Pipeline - Phase 0.2 B2"""
import json, base64, os, io, re, urllib.request, time
from pathlib import Path
from datetime import datetime

# Use PIL for image resizing
from PIL import Image
import numpy as np

with open('/home/stephen/.hermes/.env') as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, _, v = line.partition('=')
            os.environ[k.strip()] = v.strip()

api_key = os.environ['OPENROUTER_API_KEY']
base_url = 'https://openrouter.ai/api/v1/chat/completions'
BASE = Path('/home/stephen/.hermes/workspace-uui/uui/vault/materials/external/lcars_curated')
OUTPUT = Path('/home/stephen/.hermes/workspace-uui/uui/vault/Theory/Phase-0/Analysis/Semantic')
OUTPUT.mkdir(parents=True, exist_ok=True)
TS = datetime.now().strftime('%Y%m%d_%H%M%S')

CATEGORY_CONTEXT = {
    'screens': 'LCARS display screen — fixed wall/desk-mounted monitor on a starship. Consider information hierarchy, quadrant organization, alert status.',
    'consoles': 'LCARS console — large, fixed control station (Helm, Tactical, Engineering). Physically stationary, multi-function with integrated controls. Consider control layout and station context.',
    'padds': 'LCARS PADD — small, portable tablet. Simplified display vs fixed screens. Consider small form factor, whether data-focused or control-focused.',
    'msd': 'Master Systems Display — large technical schematic of ship systems. Focus on subsystem identification and engineering detail.',
    'others': 'Handheld device (tricorder, scanner). Consider specialized function, compact display.',
}

PROMPT_TEMPLATE = '''Analyze this LCARS interface from Star Trek. {context}

Respond ONLY with valid JSON (no markdown, no explanation):
{{
  "functional_category": "pick exactly ONE: science, medical, engineering, tactical, operations, navigation, communication, command, database, recreational, diagnostic, or unknown",
  "alert_status": "normal|caution|warning|critical|red_alert|unknown",
  "layout_type": "quadrant|horizontal_panels|vertical_panels|central_focus|grid|schematic|minimal|complex_mixed|unknown",
  "dominant_colors": ["hex codes"],
  "color_description": "brief description",
  "text_labels": ["visible text labels"],
  "information_density": "sparse|moderate|dense|very_dense",
  "has_graphical_element": true_or_false,
  "has_controls": true_or_false,
  "primary_function": "1-2 sentence description",
  "phenomenological_notes": "what draws the eye first, what is secondary"
}}'''

def encode_image(filepath, max_dim=512, quality=85):
    """Load, resize, and encode image as JPEG base64."""
    img = Image.open(filepath).convert('RGB')
    w, h = img.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=quality)
    return base64.b64encode(buf.getvalue()).decode()

def call_vision(b64_img, prompt):
    payload = json.dumps({
        'model': 'openai/gpt-4o-mini',
        'messages': [{'role': 'user', 'content': [
            {'type': 'text', 'text': prompt},
            {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{b64_img}'}},
        ]}],
        'max_tokens': 1500,
        'temperature': 0.1,
    }).encode()
    req = urllib.request.Request(base_url, data=payload, headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}',
    })
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())

LIMIT = None  # Set to int for testing

# Collect files
cat_map = {'screens': 'screens', 'consoles': 'devices/consoles', 'padds': 'devices/padds', 'msd': 'msd', 'others': 'devices/others'}
all_files = []
for cat, subdir in cat_map.items():
    dp = BASE / subdir
    if not dp.exists():
        continue
    for f in sorted(dp.iterdir()):
        if f.is_file() and f.suffix.lower() in ('.png', '.jpg', '.jpeg'):
            all_files.append((cat, f))
            if LIMIT and len(all_files) >= LIMIT:
                break
    if LIMIT and len(all_files) >= LIMIT:
        break

print(f'Total images: {len(all_files)}', flush=True)
results = []
ok = 0
fail = 0
cost = 0.0

for i, (cat, fpath) in enumerate(all_files):
    try:
        b64 = encode_image(fpath)
        prompt = PROMPT_TEMPLATE.format(context=CATEGORY_CONTEXT.get(cat, CATEGORY_CONTEXT['screens']))
        resp = call_vision(b64, prompt)

        content = resp['choices'][0]['message']['content'].strip()
        usage = resp.get('usage', {})
        cost += usage.get('prompt_tokens', 0) * 0.15 / 1e6 + usage.get('completion_tokens', 0) * 0.6 / 1e6

        jm = re.search(r'\{[\s\S]*\}', content)
        if jm:
            parsed = json.loads(jm.group())
            parsed['filename'] = fpath.name
            parsed['category'] = cat
            results.append(parsed)
            ok += 1
        else:
            results.append({'filename': fpath.name, 'category': cat, 'error': 'no_json', 'raw': content[:300]})
            fail += 1
    except Exception as e:
        results.append({'filename': fpath.name, 'category': cat, 'error': str(e)[:200]})
        fail += 1

    if (i + 1) % 25 == 0 or i == 0:
        print(f'{i + 1}/{len(all_files)}: ok={ok} fail={fail} cost=${cost:.2f}', flush=True)
        checkpoint = {
            'metadata': {'checkpoint': True, 'processed': i + 1, 'total': len(all_files), 'ok': ok, 'fail': fail, 'cost_usd': round(cost, 2)},
            'results': results,
        }
        with open(OUTPUT / 'checkpoint.json', 'w') as f:
            json.dump(checkpoint, f)
    time.sleep(0.2)

# Final save
output = {
    'metadata': {
        'analysis_date': datetime.now().isoformat(),
        'model': 'openai/gpt-4o-mini',
        'total_images': len(all_files),
        'successful': ok,
        'failed': fail,
        'estimated_cost_usd': round(cost, 2),
    },
    'results': results,
}
outpath = OUTPUT / f'semantic_analysis_{TS}.json'
with open(outpath, 'w') as f:
    json.dump(output, f, indent=2)

# Remove checkpoint
(OUTPUT / 'checkpoint.json').unlink(missing_ok=True)

cats = {}
for r in results:
    fc = r.get('functional_category', 'error')
    cats[fc] = cats.get(fc, 0) + 1

print(f'\nDone: ok={ok} fail={fail} cost=${cost:.2f}', flush=True)
print(f'Output: {outpath}', flush=True)
print('Categories:', flush=True)
for fc, n in sorted(cats.items(), key=lambda x: -x[1]):
    print(f'  {fc}: {n}', flush=True)
