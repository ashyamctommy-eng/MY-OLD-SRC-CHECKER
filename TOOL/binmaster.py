import sys
import json
import subprocess
import os

def check_bin_live(bin_code):
    try:
        # Pydroid Fix: Kyunki operate.py bhi TOOL folder me hi hai
        tool_dir = os.path.dirname(os.path.abspath(__file__))
        operate_path = os.path.join(tool_dir, "operate.py")
        
        if not os.path.exists(operate_path):
            return {"status": "ERROR", "msg": f"operate.py not found at: {operate_path}"}

        # Subprocess call with exact cwd (tool_dir)
        proc = subprocess.run(
            [sys.executable, operate_path],
            input=f"{bin_code}\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, 
            text=True,
            timeout=30, 
            cwd=tool_dir # Ab luhan.py aur bin.py bhi TOOL folder me hi dhoondega
        )
        
        output = proc.stdout.strip()
        
        # Parse output
        for line in output.splitlines():
            if "|" in line and line.count("|") >= 4:
                parts = [p.strip() for p in line.split('|')]
                return {
                    "status": "SUCCESS",
                    "data": {
                        "bin": parts[0],
                        "brand": parts[1].upper(),
                        "type": parts[2].upper(),
                        "bank": parts[3].upper(),
                        "country": parts[4].upper()
                    }
                }
                
        # Error handling
        err_msg = output.splitlines()[-1] if output else "Blank Output: operate.py crashed without error log."
        return {"status": "ERROR", "msg": err_msg[:200]}
        
    except subprocess.TimeoutExpired:
        return {"status": "ERROR", "msg": "Timeout: operate.py took more than 30 seconds!"}
    except Exception as e:
        return {"status": "ERROR", "msg": f"System Crash: {str(e)[:200]}"}

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1].upper() == "CHECK":
        bin_val = sys.argv[2][:6]
        result = check_bin_live(bin_val)
        print(json.dumps(result))
