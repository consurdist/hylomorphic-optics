
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype import generate_ui_from_hoon

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_20260430_181411"
base_dir = "/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/base/app"
apps = ['acme', 'aqua', 'azimuth', 'azimuth-rpc', 'azimuth-tracker', 'claz', 'dbug', 'dns-collector', 'dojo', 'eth-sender', 'eth-watcher', 'herm', 'hood', 'language-server', 'lens', 'ping', 'roller', 'roller-rpc', 'shoe', 'spider', 'test', 'time', 'verb-logger']

results = []
for name in apps:
    fpath = os.path.join(base_dir, name + ".hoon")
    if not os.path.exists(fpath):
        continue
    try:
        r = generate_ui_from_hoon(fpath, name, output_dir)
        if "error" not in r and r["total_arms"] > 3:
            print(f"{name}: {r['total_arms']} arms, {r['categories']}")
            results.append({"app": name, "total_arms": r["total_arms"], "categories": r["categories"]})
    except Exception as e:
        pass

print(f"\n{len(results)} layouts generated from base desk")
with open(os.path.join(output_dir, "summary_base.json"), "w") as fout:
    json.dump(results, fout, indent=2)
