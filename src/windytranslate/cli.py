"""windytranslate find en sw [--all] [--notice] | windytranslate translate en fr "text" """
import argparse
import os
import sys

from .catalogue import candidates


def _any_letter(stream) -> None:
    """Windows writes a file or a pipe in a Western code page: a Russian or Greek answer would stop the program there."""
    if hasattr(stream, "reconfigure") and (stream.encoding or "").lower().replace("-", "") != "utf8":
        if stream.isatty() or os.environ.get("PYTHONIOENCODING"):
            stream.reconfigure(errors="replace")
        else:
            stream.reconfigure(encoding="utf-8")


def _describe(m) -> str:
    q = (f"chrF++ {m.chrf} ({m.score.get('band')}) on {m.score.get('benchmark', 'FLORES-200')}"
         if m.chrf is not None else "not yet scored")
    flag = "" if m.licence_clear else f"  [licence note: {m.licence_status}]"
    return f"{m.repo}\n  {m.name}\n  quality: {q}\n  licence: {m.licence}{flag}\n  page:    {m.page}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="windytranslate", description="Windstorm Labs open models (windytranslate.com)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find", help="best model for a language pair")
    f.add_argument("src"); f.add_argument("tgt")
    f.add_argument("--all", action="store_true"); f.add_argument("--notice", action="store_true")
    t = sub.add_parser("translate", help='translate locally (pip install "windytranslate[local]")')
    t.add_argument("src"); t.add_argument("tgt"); t.add_argument("text", nargs="+")
    a = ap.parse_args(argv)
    _any_letter(sys.stdout)
    _any_letter(sys.stderr)
    try:
        return _run(a)
    except (ImportError, LookupError, ValueError, OSError) as e:   # one line a person can act on, no traceback
        why = f"cannot reach the catalogue or the model ({e})" if isinstance(e, OSError) else str(e)
        print(f"windytranslate: {why}", file=sys.stderr)
        return 1


def _run(a) -> int:
    if a.cmd == "find":
        found = candidates(a.src, a.tgt)
        if not found:
            print(f"No model for {a.src} -> {a.tgt}. Browse https://windytranslate.com/languages", file=sys.stderr)
            return 1
        for m in (found if a.all else found[:1]):
            print(_describe(m))
            if a.notice:
                print("\n--- NOTICE (ship this with your product) ---\n" + m.notice)
            print()
        return 0
    from .local import translate
    print(translate(" ".join(a.text), a.src, a.tgt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
