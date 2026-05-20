
import sys, json, os
sys.path.insert(0, "/home/stephen/.hermes/workspace-uui/uui/simulations/examples")
from hoon_ui_prototype import generate_ui_from_hoon

output_dir = "/home/stephen/.hermes/workspace-uui/uui/simulations/output/prototype_20260430_181411"
files = [('mcp-server', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/app/mcp-server.hoon', 'mcp/app'), ('dbug', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/dbug.hoon', 'mcp/lib'), ('default-agent', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/default-agent.hoon', 'mcp/lib'), ('json-utils', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/json-utils.hoon', 'mcp/lib'), ('mcp', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/mcp.hoon', 'mcp/lib'), ('pretty-file', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/pretty-file.hoon', 'mcp/lib'), ('server', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/server.hoon', 'mcp/lib'), ('skeleton', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/skeleton.hoon', 'mcp/lib'), ('strand', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/strand.hoon', 'mcp/lib'), ('strandio', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/strandio.hoon', 'mcp/lib'), ('test-agent', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/test-agent.hoon', 'mcp/lib'), ('test', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/test.hoon', 'mcp/lib'), ('verb', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/mcp/lib/verb.hoon', 'mcp/lib'), ('reg-tester', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/app/reg-tester.hoon', 'groundwire/app'), ('urb-watcher', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/app/urb-watcher.hoon', 'groundwire/app'), ('bip32', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/lib/bip32.hoon', 'groundwire/lib'), ('bip39', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/lib/bip39.hoon', 'groundwire/lib'), ('bip69', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/lib/bip69.hoon', 'groundwire/lib'), ('bitcoin-utils', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/lib/bitcoin-utils.hoon', 'groundwire/lib'), ('bitcoin', '/home/stephen/.local/share/groundwire-alpha/hopweb-nossep-macsum-dasted--noslug-tolnum-nomlec-daplyd/groundwire/lib/bitcoin.hoon', 'groundwire/lib')]

results = []
for name, fpath, desk in files:
    print(f"Generating {name} ({desk})...")
    try:
        r = generate_ui_from_hoon(fpath, name, output_dir)
        if "error" not in r:
            print(f"  Arms: {r['total_arms']}, Cats: {r['categories']}")
            results.append({"app": name, "desk": desk, "total_arms": r["total_arms"], "categories": r["categories"]})
        else:
            print(f"  ERROR: {r['error']}")
    except Exception as e:
        print(f"  EXCEPTION: {e}")

print(f"\n{len(results)} layouts generated")
with open(os.path.join(output_dir, "summary.json"), "w") as fout:
    json.dump(results, fout, indent=2)
