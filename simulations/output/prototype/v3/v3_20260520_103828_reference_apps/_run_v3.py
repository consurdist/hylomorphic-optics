
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype_v2 import generate_ui_v2

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_v3_20260520_103828"
app_files = [('astrolabe', '/home/stephen/.hermes/workspace-uui/reference-apps/astrolabe/desk/app/astrolabe.hoon'), ('blog', '/home/stephen/.hermes/workspace-uui/reference-apps/blog/src/backend/app/blog.hoon'), ('chess', '/home/stephen/.hermes/workspace-uui/reference-apps/chess/chess-app/src/chess/app/chess.hoon'), ('gora', '/home/stephen/.hermes/workspace-uui/reference-apps/gora/vue/app/gora.hoon'), ('Board', '/home/stephen/.hermes/workspace-uui/reference-apps/Board/app/board.hoon'), ('albums', '/home/stephen/.hermes/workspace-uui/reference-apps/albums/desk/app/albums.hoon'), ('fund', '/home/stephen/.hermes/workspace-uui/reference-apps/fund/src/app/fund.hoon'), ('hits', '/home/stephen/.hermes/workspace-uui/reference-apps/hits/desk/app/hits.hoon'), ('radio', '/home/stephen/.hermes/workspace-uui/reference-apps/radio/desk/app/tower.hoon'), ('suite', '/home/stephen/.hermes/workspace-uui/reference-apps/suite/app/face.hoon')]

results = []
for app_name, filepath in app_files:
    print(f"Generating v3 %{app_name}...")
    try:
        r = generate_ui_v2(filepath, app_name, output_dir)
        if "error" not in r:
            print(f"  Arms: {r['total_arms']}, Forms: {r['forms_used']}")
            if r['marks_detected']:
                print(f"  Marks: {r['marks_detected']}")
            if r['scry_paths']:
                print(f"  Scry: {r['scry_paths']}")
            results.append({"app": app_name, "total_arms": r["total_arms"],
                           "forms": r["forms_used"], "marks": r["marks_detected"],
                           "scry": r["scry_paths"]})
    except Exception as e:
        print(f"  EXCEPTION: {e}")

print(f"\n{len(results)} v3 layouts generated")
with open(os.path.join(output_dir, "summary_v3.json"), "w") as fout:
    json.dump(results, fout, indent=2)
