
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype_v2 import generate_ui_v2

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_v2_20260430_185923"

print("Generating chess with board rendering...")
r = generate_ui_v2("/home/stephen/.hermes/workspace-uui/reference-apps/chess/chess-app/src/chess/app/chess.hoon", "chess_board", output_dir)
if "error" not in r:
    print(f"  Arms: {r['total_arms']}, Forms: {r['forms_used']}")
    print(f"  Image: {r['image_path']}")
else:
    print(f"  ERROR: {r['error']}")
