
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype_v2 import generate_ui_v2

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_v2_20260430_185923"

print("Generating v2 chess (fixed path + game→board)...")
r = generate_ui_v2("/home/stephen/.hermes/workspace-uui/reference-apps/chess/chess-app/src/chess/app/chess.hoon", "chess", output_dir)
if "error" not in r:
    print(f"  Arms: {r['total_arms']}, Forms: {r['forms_used']}")
    print(f"  Marks: {r['marks_detected']}")
    print(f"  Scry: {r['scry_paths']}")
else:
    print(f"  ERROR: {r['error']}")

print("\nGenerating v2 rumors...")
r2 = generate_ui_v2("/home/stephen/.hermes/workspace-uui/reference-apps/suite/app/rumors.hoon", "rumors", output_dir)
if "error" not in r2:
    print(f"  Arms: {r2['total_arms']}, Forms: {r2['forms_used']}")
    print(f"  Marks: {r2['marks_detected']}")
    print(f"  Scry: {r2['scry_paths']}")
else:
    print(f"  ERROR: {r2['error']}")
