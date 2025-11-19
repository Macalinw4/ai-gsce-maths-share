import os, zipfile, shutil

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
BOARDS = ["AQA", "OCR", "Edexcel"]

def flatten_single_nested(dir_path: str):
    """If data/BOARD contains a single subfolder (e.g. AQA/AQA), move its contents up one level."""
    try:
        entries = [e for e in os.listdir(dir_path) if not e.startswith(".")]
        if len(entries) == 1:
            inner = os.path.join(dir_path, entries[0])
            if os.path.isdir(inner):
                for name in os.listdir(inner):
                    src = os.path.join(inner, name)
                    dst = os.path.join(dir_path, name)
                    if os.path.exists(dst):
                        # avoid collisions
                        base, ext = os.path.splitext(name)
                        dst = os.path.join(dir_path, f"{base}_copy{ext}")
                    shutil.move(src, dst)
                shutil.rmtree(inner, ignore_errors=True)
    except FileNotFoundError:
        pass

def ensure_dir(p):
    os.makedirs(p, exist_ok=True)

def unzip_board(board: str):
    zip_path = os.path.join(BASE, f"{board}.zip")
    out_dir = os.path.join(BASE, board)
    if not os.path.exists(zip_path):
        print(f"[!] Missing: {zip_path}")
        return
    ensure_dir(out_dir)
    # extract
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(out_dir)
        print(f"[+] Extracted {len(z.filelist)} files to {out_dir}")
    # flatten nested folder like AQA/AQA
    flatten_single_nested(out_dir)
    print(f"[✓] Normalised: {out_dir}")

def main():
    print(f"[i] Data base: {os.path.abspath(BASE)}")
    for b in BOARDS:
        unzip_board(b)

if __name__ == "__main__":
    main()
