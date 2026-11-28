import argparse, os, shutil, sys

ROOT_FOLDER = "Date financiare firma"
BUCKET_MODE = "first"   # must match BUCKET_MODE in web_lookup_mfinante.py


def bucket_for(cui, mode):
    if mode == "last":
        return cui[-2:].zfill(2)
    if mode == "first":
        return cui[:2].zfill(2)
    return None


def resolve_root(override=None):
    if override:
        return os.path.abspath(override)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(script_dir) == ROOT_FOLDER:
        return script_dir
    return os.path.join(script_dir, ROOT_FOLDER)


def is_firm_folder(path, name):
    """A firm folder directly contains files like <CUI>_<year>.html.
    This tells it apart from a 2-digit bucket folder (which only contains firm folders)."""
    try:
        for f in os.listdir(path):
            if f.startswith(name + "_") and f.lower().endswith(".html") \
                    and os.path.isfile(os.path.join(path, f)):
                return True
    except OSError:
        pass
    return False


def merge_move(src, dest, dry):
    """Move src into dest. If dest already exists, move only the files missing there."""
    conflicts = 0
    if not os.path.exists(dest):
        if not dry:
            shutil.move(src, dest)
        return 0
    for f in os.listdir(src):
        s, d = os.path.join(src, f), os.path.join(dest, f)
        if os.path.exists(d):
            conflicts += 1
            print(f"    conflict, file exists in both places (left in source): {s}")
        elif not dry:
            shutil.move(s, d)
    if not dry and conflicts == 0:
        os.rmdir(src)
    return conflicts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", help=f"path to the '{ROOT_FOLDER}' folder")
    ap.add_argument("--mode", choices=["last", "first"], default=BUCKET_MODE)
    ap.add_argument("--dry-run", action="store_true", help="only show what would be moved")
    a = ap.parse_args()

    root = resolve_root(a.root)
    if not os.path.isdir(root):
        sys.exit(f"Folder not found: {root}")
    print(f"Root: {root}\nMode: {a.mode}{'  (DRY RUN)' if a.dry_run else ''}\n")

    moved = skipped = conflicts = 0
    for name in sorted(os.listdir(root)):
        src = os.path.join(root, name)
        if not os.path.isdir(src) or not name.isdigit():
            continue
        if not is_firm_folder(src, name):
            skipped += 1          # a bucket folder or something unrelated
            continue

        bucket = bucket_for(name, a.mode)
        bucket_dir = os.path.join(root, bucket)
        dest = os.path.join(bucket_dir, name)
        print(f"{name} -> {bucket}/{name}")

        if a.dry_run:
            moved += 1
            continue

        if os.path.abspath(src) == os.path.abspath(bucket_dir):
            # very short CUI (2 digits): the firm folder has the same name as its own bucket
            tmp = os.path.join(root, f"_tmp_{name}")
            os.rename(src, tmp)
            os.makedirs(bucket_dir, exist_ok=True)
            conflicts += merge_move(tmp, dest, False)
        else:
            os.makedirs(bucket_dir, exist_ok=True)
            conflicts += merge_move(src, dest, False)
        moved += 1

    print(f"\nDone. {moved} firm folders {'would be ' if a.dry_run else ''}moved, "
          f"{skipped} other folders ignored, {conflicts} file conflicts.")


if __name__ == "__main__":
    main()