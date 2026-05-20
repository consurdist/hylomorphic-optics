
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype import generate_ui_from_hoon

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_20260430_181411"
ref_base = "/home/stephen/.hermes/workspace-uui/reference-apps"
apps = ['astrolabe', 'blog', 'chess', 'gora', 'Board', 'albums', 'fund', 'hits', 'radio', 'suite']

all_results = {}

for app in apps:
    app_path = os.path.join(ref_base, app)
    if not os.path.isdir(app_path):
        continue
    
    # Find desk dir
    desk_dir = None
    for root, dirs, files in os.walk(app_path):
        app_sub = os.path.join(root, "app")
        if os.path.isdir(app_sub):
            desk_dir = root
            break
    
    if not desk_dir:
        continue
    
    # Analyze main app file
    app_dir = os.path.join(desk_dir, "app")
    main_file = os.path.join(app_dir, app + ".hoon")
    if not os.path.exists(main_file):
        # Try first .hoon file in app/
        hoon_files = [f for f in os.listdir(app_dir) if f.endswith(".hoon")]
        if hoon_files:
            main_file = os.path.join(app_dir, hoon_files[0])
    
    if not os.path.exists(main_file):
        print(f"{app}: no main file found")
        continue
    
    print(f"\nGenerating %{app} from {os.path.basename(main_file)}...")
    try:
        r = generate_ui_from_hoon(main_file, app, output_dir)
        if "error" not in r:
            print(f"  Arms: {r['total_arms']}, Cats: {r['categories']}")
            
            # Also analyze all files in the app dir for context
            context_arms = 0
            for f in os.listdir(app_dir):
                if f.endswith(".hoon") and f != os.path.basename(main_file):
                    fp = os.path.join(app_dir, f)
                    try:
                        cr = generate_ui_from_hoon(fp, f.replace(".hoon", ""), output_dir)
                        if "error" not in cr:
                            context_arms += cr["total_arms"]
                    except:
                        pass
            
            print(f"  Context: {context_arms} arms in companion files")
            all_results[app] = {"arms": r["total_arms"], "categories": r["categories"], "context_arms": context_arms}
        else:
            print(f"  ERROR: {r['error']}")
    except Exception as e:
        print(f"  EXCEPTION: {e}")

print(f"\n{len(all_results)} reference apps generated")
with open(os.path.join(output_dir, "summary_ref.json"), "w") as fout:
    json.dump(all_results, fout, indent=2)
