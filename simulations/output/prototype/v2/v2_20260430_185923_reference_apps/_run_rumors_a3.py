
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype_v2 import generate_ui_v2

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_v2_20260430_185923"

r = generate_ui_v2("/home/stephen/.hermes/workspace-uui/reference-apps/suite/app/rumors.hoon", "rumors_a3", output_dir)
if "error" not in r:
    print(f"Arms: {r['total_arms']}, Forms: {r['forms_used']}")
    
    # Check per-arm library signals
    meta_file = r['meta_path']
    with open(meta_file) as f:
        meta = json.load(f)
    
    print(f"\nPer-arm library signals:")
    for arm in meta['arm_profiles']:
        libs = [k for k in arm['library_signals'].keys() if k != 'default-agent']
        if libs:
            print(f"  {arm['name']:25s} form={arm['visual_form']:8s} libs={libs}")
        else:
            print(f"  {arm['name']:25s} form={arm['visual_form']:8s} (no specific lib)")
