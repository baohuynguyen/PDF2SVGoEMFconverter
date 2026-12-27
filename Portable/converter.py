"""Windows PDF to Office vector converter."""
import argparse
import ctypes as ct
import os
from pathlib import Path

import subprocess
import sys
import uuid

import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".runtime"


def local(path):
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"Output outside project: {path}")
    return path


def engine():
    exe = ROOT / "Inkscape" / "bin" / "inkscape.exe"
    if not exe.is_file():
        raise FileNotFoundError("Missing Inkscape. Extract the entire portable package.")
    return exe


def environment():
    local(CACHE).mkdir(exist_ok=True)
    env = os.environ.copy()
    for key in ("TEMP", "TMP", "TMPDIR", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "MPLCONFIGDIR"):
        env[key] = str(CACHE)
    env["INKSCAPE_PROFILE_DIR"] = str(local(CACHE / "inkscape"))
    return env


def page_count(exe, pdf):
    # Inkscape 1.3 silently imports page 1 for out-of-range requests.
    with os.add_dll_directory(str(exe.parent)):
        lib = ct.CDLL(str(exe.parent / "libpoppler-glib-8.dll"))
        obj = ct.CDLL(str(exe.parent / "libgobject-2.0-0.dll"))
    lib.poppler_document_new_from_file.argtypes = [ct.c_char_p, ct.c_char_p, ct.c_void_p]
    lib.poppler_document_new_from_file.restype = ct.c_void_p
    lib.poppler_document_get_n_pages.argtypes = [ct.c_void_p]
    obj.g_object_unref.argtypes = [ct.c_void_p]
    obj.g_object_unref.restype = None
    doc = lib.poppler_document_new_from_file(pdf.as_uri().encode(), None, None)
    if not doc:
        raise ValueError("Cannot open PDF. Check the file or password.")
    try:
        return lib.poppler_document_get_n_pages(doc)
    finally:
        obj.g_object_unref(doc)


def pages(spec, count):
    if count < 1:
        raise ValueError("Empty PDF")
    if spec.strip().lower() == "all":
        return range(1, count + 1)
    result = {}
    for part in spec.split(","):
        bounds = part.strip().split("-")
        if len(bounds) > 2 or not all(b.strip().isdecimal() for b in bounds):
            raise ValueError("Enter 1, 2-4, 1,3 or all")
        a, b = int(bounds[0]), int(bounds[-1])
        if not 1 <= a <= b <= count:
            raise ValueError(f"Invalid page selection {part}. Page count: {count}.")
        result.update(dict.fromkeys(range(a, b + 1)))
    return list(result)


def destination(pdf=None):
    return local(ROOT / "Output")


def convert(source, fmt="both", spec="1", crop=False, overwrite=False, report=print, *, progress=lambda x: None, used=None):
    pdf = Path(source).resolve(strict=True)
    if not pdf.is_file() or pdf.suffix.lower() != ".pdf":
        raise ValueError("Select a PDF file")
    exe, env = engine(), environment()
    selected = pages(spec, page_count(exe, pdf))
    folder = destination(pdf)
    folder.mkdir(parents=True, exist_ok=True)
    formats = ("svg", "emf") if fmt == "both" else (fmt,)
    for index, n in enumerate(selected):
        def advance(fraction):
            progress((index + fraction) / len(selected))
        stem = pdf.stem if len(selected) == 1 else f"{pdf.stem}_p{n:03}"
        if used is not None:
            base = stem
            suffix = 2
            while stem.casefold() in used:
                stem = f"{base} ({suffix})"
                suffix += 1
            used.add(stem.casefold())
        outputs = {}
        for ext in formats:
            target = local(folder / f"{stem}.{ext}")
            if target.exists() and not overwrite:
                report(f"Skipped existing file • {target}")
            else:
                outputs[ext] = target
        if not outputs:
            advance(1)
            continue
        work = CACHE / uuid.uuid4().hex
        work.mkdir()
        try:
            def run(*args):
                proc = subprocess.run([exe, *args], cwd=work, env=env, capture_output=True,
                                      creationflags=subprocess.CREATE_NO_WINDOW, timeout=180)
                if proc.returncode:
                    raise RuntimeError(proc.stderr.decode(errors="replace")[-800:] or f"Inkscape {proc.returncode}")
            # Use the same fitted SVG canvas for both exports.
            run("--pdf-poppler", f"--pages={n}", "-D" if crop else "-C",
                "--export-plain-svg", "--export-filename=figure.svg", pdf)
            svg = ET.parse(work / "figure.svg").getroot()
            if not svg.tag.endswith("}svg"):
                raise ValueError("Invalid SVG")
            if any(e.tag.endswith("}image") for e in svg.iter()):
                report(f"Page {n} contains embedded raster images")
            advance(0.5 if "emf" in outputs else 0.95)
            if "emf" in outputs:
                run("--export-filename=figure.emf", "figure.svg")
                with (work / "figure.emf").open("rb") as stream:
                    if stream.read(44)[40:] != b" EMF":
                        raise ValueError("Invalid EMF")
            for ext, target in outputs.items():
                file = work / f"figure.{ext}"
                (file.replace if overwrite else file.rename)(target)
                report(f"Page {n} → {target}")
        finally:
            for name in ("figure.svg", "figure.emf"):
                (work / name).unlink(missing_ok=True)
            work.rmdir()
        advance(1)


def batch(files, fmt, spec, crop, overwrite, report, progress=lambda x: None):
    errors = 0
    used = set()
    paths = list(dict.fromkeys(files))
    for i, path in enumerate(paths):
        def update(part):
            progress(int(100 * (i + part) / len(paths)))
        try:
            report(f"Processing {path}")
            convert(path, fmt, spec, crop, overwrite, report, progress=update, used=used)
        except Exception as exc:
            errors += 1
            report(f"Error • {path} • {exc}")
            update(1)
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("-f", "--format", choices=["svg","emf","both"], default="both")
    parser.add_argument("-p", "--pages", default="1")
    parser.add_argument("--crop", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    files = []
    for path in args.files:
        files.extend(sorted(path.glob("*.pdf")) if path.is_dir() else [path])
    if not files:
        parser.error("No PDF files found")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    sys.exit(bool(batch(files, args.format, args.pages, args.crop, args.overwrite, print)))
