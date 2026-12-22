"""Copy the skills and agents into a Claude Code config folder, or remove them.

    python install.py              # show what would be installed, change nothing
    python install.py --install    # copy into ~/.claude (or --target DIR)
    python install.py --uninstall  # remove only the files this repo installs

Existing files with the same name are never overwritten without --force, and an installed
file that no longer matches this repo (edited, or someone else's) is not removed without it.
"""
import argparse
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent


def planned(target: Path) -> list[tuple[Path, Path]]:
    pairs = [(p, target / "skills" / p.parent.name / "SKILL.md")
             for p in sorted((REPO / "skills").glob("*/SKILL.md"))]
    pairs += [(p, target / "agents" / p.name) for p in sorted((REPO / "agents").glob("*.md"))]
    return pairs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", type=Path, default=Path.home() / ".claude")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--install", action="store_true")
    mode.add_argument("--uninstall", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite, or remove, files that differ from this repo's")
    args = ap.parse_args(argv)

    pairs = planned(args.target)
    if args.uninstall:
        kept = 0
        for src, dst in pairs:
            if dst.exists():
                if not args.force and dst.read_bytes() != src.read_bytes():
                    print(f"kept {dst}: it differs from this repo's copy (--force removes it)")
                    kept += 1
                    continue
                dst.unlink()
                print(f"removed {dst}")
                if dst.parent.name != "agents" and not any(dst.parent.iterdir()):
                    dst.parent.rmdir()
        return 1 if kept else 0
    if not args.install:
        for src, dst in pairs:
            state = "exists" if dst.exists() else "new"
            print(f"{state:>6}  {dst}")
        print("\nNothing changed. Run with --install to copy.")
        return 0
    clashes = [dst for _, dst in pairs if dst.exists()]
    if clashes and not args.force:
        print("These already exist (use --force to overwrite):", *clashes, sep="\n  ")
        return 1
    for src, dst in pairs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(f"installed {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
