# Third-party software and source information

PDF2SVGoEMFconverter's own source code is licensed under GNU GPL version 3. See `LICENSE`. Third-party components retain their own copyright and license terms. The GPL license for this project does not replace any third-party license.

## Inkscape and Poppler

The existing Windows x64 portable archive bundles Inkscape 1.3 (build `0e150ed6c4`, 2023-07-21), including Poppler and its GLib interface. The converter invokes Inkscape through its command line and loads the Poppler GLib and GObject DLLs directly for PDF page counting.

- Inkscape's complete binaries are GPL-3.0-or-later; see `Inkscape/share/inkscape/doc/COPYING`, `LICENSE`, and the license texts and credits in that directory.
- Inkscape 1.3 release and source archive: https://gitlab.com/inkscape/inkscape/-/releases/INKSCAPE_1_3
- Inkscape 1.3 source tarball: https://inkscape.org/release/inkscape-1.3/source/archive/xz/dl/inkscape-1.3.tar.xz (upstream release SHA-256: `bf4f286b025e0169b8948cc14d5199a9b4c204d761c894c4b48496571ec76307`).
- Poppler is GPL-licensed. Its upstream source repository is https://gitlab.freedesktop.org/poppler/poppler. The bundled DLLs are `libpoppler-129.dll` and `libpoppler-glib-8.dll`.
- Windows build dependencies and packaging information: https://gitlab.com/inkscape/infra/inkscape-ci-windows and https://repo.msys2.org/mingw/sources/.

## Python and other third-party components

The Inkscape bundle includes Python 3.10.12 under the Python Software Foundation license and other applicable notices, as well as Tcl/Tk and other Python packages. Retain `Inkscape/lib/python3.10/LICENSE.txt` and the package-specific notices. Python 3.10.12 source: https://www.python.org/downloads/release/python-31012/.

Other libraries, extensions, fonts and resources are supplied by the Inkscape distribution under their respective terms, including GPL, LGPL, MPL and permissive licenses. Preserve their original notices. The Standard edition does not bundle these third-party binaries; users acquire the prerequisites separately from their respective distributors.

## Binary redistribution status

The upstream links above are starting points for obtaining source, not a verified complete Corresponding Source manifest for every library in the existing portable archive. The exact dependency builds, applicable patches, license notices and source locations must be verified before a new self-contained binary archive is publicly distributed. Under GPLv3 section 6, network distribution of object code requires equivalent access to Corresponding Source; see https://www.gnu.org/licenses/gpl-3.0.html#section6. Do not assume that generic upstream project links alone satisfy that requirement.

The project's own source, including the Windows launcher source, is available at https://github.com/baohuynguyen/PDF2SVGoEMFconverter. For questions about the bundled components or source availability, contact the project maintainer through the repository.
