# -*- coding: utf-8 -*-
import subprocess, json, os

# GATE MAPPING FIXED FOR /BT AND /B3
GATE_MAP = {
    "shopi": ("shopi.py", True), 
    "stripe_woo": ("stripe_auto_auth.py", True),
    "sauth": ("sauth.py", False), 
    "authnet": ("authorizenet.py", False),
    "bcharge": ("bcharge.py", False), 
    "paypal": ("paypal1$.py", False),
    "bauth": ("bauth.py", False)
}

def process_payment(gate_id, cc, userid="N/A", site="N/A", proxy=None):
    if gate_id not in GATE_MAP: return {"status": "ERROR", "msg": "Invalid Gate"}
    fname, needs_site = GATE_MAP[gate_id]
    path = os.path.join("GATE", fname)
    
    cmd = ["python3", path, str(userid), str(site), cc] if needs_site else ["python3", path, cc]
    
    # 🌟 PROXY BYPASS LOGIC ADDED HERE 🌟
    # Agar gate_id 'sauth' ya 'stripe_woo' hai, toh proxy ko ignore kar dega.
    if proxy and gate_id not in ["sauth", "stripe_woo"]: 
        cmd.append(proxy)
        
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return json.loads(res.stdout.strip().split('\n')[-1])
    except: return {"status": "ERROR", "msg": "Script Crash"}

def process_tool(cmd_type, val):
    try:
        res = subprocess.run(["python3", os.path.join("TOOL", "binmaster.py"), cmd_type, val], capture_output=True, text=True, timeout=30)
        return json.loads(res.stdout.strip().split('\n')[-1])
    except: return {"status": "ERROR", "msg": "Tool Crash"}
