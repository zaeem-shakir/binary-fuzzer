import time, re, json
from pathlib import *
from scramble_json import scramble_json 
from csvFuzzer import csvFuzzer
import magic

input_path = './example_inputs'
binary_path = './binaries'
files = []

def detect_extension(filepath):
    try:
        mime = (magic.from_file(filepath, mime=True) or "").lower()
    except Exception:
        mime = ""

    try:
        with open(filepath, "rb") as f:
            head_bytes = f.read(4096)
            head_text = head_bytes.decode("utf-8", errors="ignore").strip()
    except Exception:
        head_bytes = b""
        head_text = ""

    if head_bytes.startswith(b'\xff\xd8') or b'JFIF' in head_bytes or b'Exif' in head_bytes:
        return 'jpg'
    if head_bytes.startswith(b'\x89PNG') or head_bytes.startswith(b'GIF8'):
        return 'img'

    # --- HTML / XML detection by tags (handles <html> pages) ---
    low = head_text.lower()
    if low.startswith('<?xml') or low.lstrip().startswith('<!doctype') or re.search(r'<\s*html\b', low) or re.search(r'<[a-zA-Z]+\s', low):
        return 'xml'

    # --- JSON detection (structure) ---
    if head_text.startswith('{') or head_text.startswith('['):
        try:
            import json
            json.loads(head_text)
            return 'json'
        except Exception:
            # might be truncated JSON in header — still prefer json if looks like it
            if head_text.count(':') > 0 and ('{' in head_text or '[' in head_text):
                return 'json'

    # --- CSV heuristic: consistent comma-separated columns of numbers/text ---
    if '\n' in head_text and ',' in head_text:
        lines = [ln for ln in head_text.splitlines() if ln.strip()]
        if len(lines) >= 1:
            cols = [ln.count(',') for ln in lines[:20]]
            # if most lines have same number of commas and there are commas, treat as csv
            if cols and (sum(1 for c in cols if c == cols[0]) / len(cols)) > 0.6 and cols[0] >= 1:
                # further check: tokens look numeric-ish for majority
                toks = [line.split(',') for line in lines[:20]]
                numeric_ratio = 0
                checked = 0
                for t in toks:
                    for cell in t:
                        cell = cell.strip()
                        if cell == "":
                            continue
                        checked += 1
                        if re.fullmatch(r'[-+]?\d+(\.\d+)?', cell):
                            numeric_ratio += 1
                if checked == 0 or (numeric_ratio / max(1, checked)) > 0.5:
                    return 'csv'

    if b'JPG' in head_bytes and any(b < 32 for b in head_bytes[:16]):
        return 'jpg'

    # --- MIME-based fallbacks (images, csv, text, etc.) ---
    if 'json' in mime:
        return 'json'
    if 'xml' in mime or 'html' in mime:
        return 'xml'
    if 'csv' in mime or mime == 'text/csv':
        return 'csv'
    if 'jpeg' in mime or 'jpg' in mime:
        return 'jpg'
    if 'png' in mime or 'gif' in mime or mime.startswith('image/'):
        return 'img'
    if 'text' in mime or 'plain' in mime or mime == '':
        return 'txt'

    return 'bin'

def initialize():
    files.clear()
    for p in Path(input_path).iterdir():
        if p.is_file():
            binary_file = str(Path(binary_path) / p.stem)
            example_input_file = str(p)
            extension = detect_extension(example_input_file)
            files.append([binary_file, example_input_file, extension])

    print("###################################################################")
    print("######################### Initialized Data ########################")
    for f in files:
        print(f)
    print("###################################################################\n\n")

def main_fuzzer():
    for binary_file, example_file, extension  in files:
        if extension == 'txt':
            print("no support added for txt files yet")
        elif extension == 'json':
            scramble_json(binary_file, example_file, extension, 60)
        elif extension == 'csv':
            csvFuzzer(binary_file, example_file, extension, 10)
        elif extension == 'jpg':
            print("no support added for jpg files yet")
        elif extension == 'xml':
            print("no support added for xml files yet")
        else:
            print("unknown extension ", extension)
    return


if __name__ == '__main__':
    start_time = time.time()    

    initialize()

    if files is not None:
        main_fuzzer()

    print("\n\nTotal time: {:.3f} seconds".format(time.time() - start_time))

