"""Windows PDF to Office vector converter."""
import argparse
from functools import lru_cache
import re
import platform
import ctypes as ct
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
import winreg
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".runtime"


def local(path):
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"Output outside project: {path}")
    return path


def engine():
    override = os.getenv("INKSCAPE_EXE")
    if override:
        path = Path(override.strip('"'))
        if not path.is_file():
            raise FileNotFoundError(f"Invalid INKSCAPE_EXE: {path}. Set it to inkscape.exe or unset it.")
        return path.resolve()
    choices = [shutil.which("inkscape.exe")]
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            choices.append(winreg.QueryValue(hive, r"Software\Microsoft\Windows\CurrentVersion\App Paths\inkscape.exe"))
        except OSError:
            pass
    for key in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.getenv(key):
            for suffix in ("Inkscape/bin", "Inkscape", "Programs/Inkscape/bin"):
                choices.append(Path(os.environ[key]) / suffix / "inkscape.exe")
    for item in choices:
        if item and Path(item).is_file():
            return Path(item).resolve()
    raise FileNotFoundError("Inkscape not found. Set INKSCAPE_EXE to the path of inkscape.exe.")


def environment():
    local(CACHE).mkdir(exist_ok=True)
    env = os.environ.copy()
    for key in ("TEMP", "TMP", "TMPDIR", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "MPLCONFIGDIR"):
        env[key] = str(CACHE)
    env["INKSCAPE_PROFILE_DIR"] = str(local(CACHE / "inkscape"))
    return env


def python_info():
    return f"Python {platform.python_version()} ({ct.sizeof(ct.c_void_p)*8}-bit)"


def select_option(version, help_text):
    if version.split(".")[0] == "0":
        raise RuntimeError("Inkscape 1.x or newer is required. Install Inkscape 1.3 or select another build.")
    flags = set(re.findall(r"--[a-z][a-z0-9-]*", help_text))
    required = {"--pdf-poppler", "--export-filename", "--export-plain-svg",
                "--export-area-page", "--export-area-drawing"}
    missing = sorted(required - flags)
    if missing:
        raise RuntimeError("Missing Inkscape options: " + ", ".join(missing) +
                           ". Select an Inkscape build with Poppler/Cairo PDF support.")
    for flag in ("--pages", "--pdf-page"):
        if flag in flags:
            return flag
    raise RuntimeError("Missing --pages or --pdf-page. Install Inkscape with PDF page selection.")


def probe(exe, option):
    env = environment()
    env.update(LANG="C", LANGUAGE="C", LC_ALL="C")
    try:
        proc = subprocess.run([exe, option], env=env, cwd=exe.parent, capture_output=True,
                              creationflags=subprocess.CREATE_NO_WINDOW, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"Cannot run {exe} {option}. Check the installation. {exc}") from exc
    text = (proc.stdout + proc.stderr).decode("utf-8", "replace")
    if proc.returncode:
        raise RuntimeError(f"{exe.name} {option} failed ({proc.returncode}). Repair Inkscape. {text[-300:]}")
    return text


@lru_cache(maxsize=1)
def load_poppler(exe):
    def dll(pattern):
        paths = sorted(exe.parent.glob(pattern))
        if not paths:
            raise FileNotFoundError(f"Missing {pattern} in {exe.parent}")
        return ct.CDLL(str(paths[0]))
    with os.add_dll_directory(str(exe.parent)):
        lib = dll("libpoppler-glib-*.dll")
        obj = dll("libgobject-2.0-*.dll")
    lib.poppler_document_new_from_file.argtypes = [ct.c_char_p, ct.c_char_p, ct.c_void_p]
    lib.poppler_document_new_from_file.restype = ct.c_void_p
    lib.poppler_document_get_n_pages.argtypes = [ct.c_void_p]
    obj.g_object_unref.argtypes = [ct.c_void_p]
    obj.g_object_unref.restype = None
    return lib, obj


@lru_cache(maxsize=1)
def detect():
    if sys.version_info < (3, 9):
        raise RuntimeError(f"{python_info()} detected. Install Python 3.9 or newer with Tkinter.")
    exe = engine()
    match = re.search(r"Inkscape\s+(\d+\.\d+(?:\.\d+)*)", probe(exe, "--version"), re.I)
    if not match:
        raise RuntimeError(f"Cannot identify the Inkscape version at {exe}. Check INKSCAPE_EXE.")
    version = match[1]
    try:
        flag = select_option(version, probe(exe, "--help"))
    except RuntimeError as exc:
        raise RuntimeError(f"Inkscape {version} ({exe}): {exc}") from exc
    info = None
    warning = ""
    try:
        load_poppler(exe)
    except (AttributeError, OSError) as exc:
        info = shutil.which("pdfinfo.exe")
        warning = (f"Inkscape {version}: cannot load PDF libraries ({exc}). "
                   "Use matching Python and Inkscape architectures, repair Inkscape, "
                   "or add Poppler pdfinfo.exe to PATH.")
        if not info:
            raise RuntimeError(warning) from exc
        warning += f" Using {info} instead."
    return exe, version, flag, info, warning


def diagnostics():
    exe, version, flag, _, warning = detect()
    summary = f"{python_info()}  |  Inkscape {version}  |  Poppler/Cairo  |  {flag}"
    return summary, str(exe) + ("\nWarning: " + warning if warning else "")


def page_count(exe, pdf, info=None):
    # Some builds silently import page 1 for out-of-range requests.
    if info:
        proc = subprocess.run([info, str(pdf)], env=environment(), capture_output=True,
                              creationflags=subprocess.CREATE_NO_WINDOW, timeout=30)
        match = re.search(rb"(?m)^Pages:\s*(\d+)", proc.stdout)
        if proc.returncode or not match:
            raise ValueError("pdfinfo could not count pages. Check the PDF and its password.")
        return int(match[1])
    lib, obj = load_poppler(exe)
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
    exe, _, flag, info, _ = detect()
    env = environment()
    selected = pages(spec, page_count(exe, pdf, info))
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
            run("--pdf-poppler", f"{flag}={n}", "-D" if crop else "-C",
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
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--diagnose", action="store_true", help="Check Python and Inkscape, then exit")
    parser.add_argument("-f", "--format", choices=["svg","emf","both"], default="both")
    parser.add_argument("-p", "--pages", default="1")
    parser.add_argument("--crop", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        summary, details = diagnostics()
    except (RuntimeError, OSError) as exc:
        parser.error(f"{python_info()} | {exc}")
    print(summary)
    if args.diagnose or "Warning:" in details:
        print(details)
    if args.diagnose:
        sys.exit(0)
    files = []
    for path in args.files:
        files.extend(sorted(path.glob("*.pdf")) if path.is_dir() else [path])
    if not files:
        parser.error("No PDF files found")
    sys.exit(bool(batch(files, args.format, args.pages, args.crop, args.overwrite, print)))
