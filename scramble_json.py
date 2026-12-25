
from pathlib import Path
import json, random, time, subprocess, os, math, base64

def scramble_json(binary_path, example_input_path, extension, alloted_time):
    start = time.time()
    try:
        with open(example_input_path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print(f"Failed to parse the json input {example_input_path}")
        return

    def deep_noise(obj, depth=0):
        if depth > 40:
            return obj
        if isinstance(obj, dict):
            keys = list(obj.keys())
            for k in keys:
                if random.random() < 0.8:
                    obj[k] = deep_noise(obj[k], depth+1)
            if random.random() < 0.9:
                for _ in range(random.randint(1,4)):
                    nk = f"X_{random.randint(0,99999)}"
                    choice = random.choice([
                        {"n": 2**63-1},
                        {"deep": {str(i): i for i in range(random.randint(1,5))}},
                        ["A"*random.randint(1000,200000)],
                        base64.b64encode(os.urandom(random.randint(8,512))).decode('ascii'),
                        None,
                        float('inf'),
                        float('nan'),
                        -99999999999999999999999999
                    ])
                    obj[nk] = choice
            if random.random() < 0.5 and obj:
                k = random.choice(list(obj.keys()))
                obj[k] = deep_noise(obj.get(k, None), depth+1)
        elif isinstance(obj, list):
            if random.random() < 0.8:
                for i in range(len(obj)):
                    if random.random() < 0.9:
                        obj[i] = deep_noise(obj[i], depth+1)
            if random.random() < 0.9:
                for _ in range(random.randint(1,6)):
                    obj.append(random.choice([
                        "B"*random.randint(500,200000),
                        {"nested": [0]*random.randint(1,500)},
                        10**random.randint(10,300),
                        base64.b64encode(os.urandom(random.randint(16,1024))).decode('ascii')
                    ]))
            if obj and random.random() < 0.3:
                for _ in range(random.randint(0,3)):
                    if len(obj) == 0:
                        break
                    idx = random.randint(0, len(obj)-1)
                    obj.pop(idx)
        elif isinstance(obj, (int, float)):
            op = random.choice(["big", "neg", "rand", "float"])
            if op == "big":
                obj = 10**random.randint(9,200)
            elif op == "neg":
                obj = -obj if isinstance(obj, (int,float)) else -999999999
            elif op == "rand":
                obj = random.randint(-2**63, 2**63-1)
            else:
                obj = float('nan') if random.random() < 0.3 else float('inf')
        elif isinstance(obj, str):
            r = random.random()
            if r < 0.45:
                obj = obj + ("Z"*random.randint(500,200000))
            elif r < 0.8:
                raw = os.urandom(random.randint(10,200))
                try:
                    obj = obj + raw.decode('utf-8', errors='ignore')
                except:
                    obj = obj + base64.b64encode(raw).decode('ascii')
            else:
                obj = ""  # empty string can trigger parsing/logic bugs
        else:
            if random.random() < 0.3:
                obj = random.choice([None, True, False, float('nan'), float('inf')])
        return obj

    outdir = Path('/fuzzer_output')
    outdir.mkdir(parents=True, exist_ok=True)
    base = Path(binary_path).name

    while time.time() - start < alloted_time:
        payload_obj = json.loads(json.dumps(data))
        payload_obj = deep_noise(payload_obj)

        try:
            text = json.dumps(payload_obj, allow_nan=True)
        except Exception:
            text = json.dumps(payload_obj, default=str, allow_nan=True)

        b = bytearray(text.encode('utf-8', errors='ignore'))
        payload = bytes(b)

        try:
            proc = subprocess.run([binary_path], input=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1)
            rc = proc.returncode
            if rc != 0:
                out_file = outdir / f"bad_{base}.txt"
                out_file.write_bytes(payload)
                print(f"break found: {binary_path} returncode={rc}")
                print(proc.stderr.decode(errors='ignore'))
                return
        except Exception as e:
            out_file = outdir / f"bad_{base}.txt"
            try:
                out_file.write_bytes(payload)
            except:
                pass
            print(f"exception while running {binary_path}: {e}")
            return

    print(f"no failure found for {binary_path} within {alloted_time} seconds")
