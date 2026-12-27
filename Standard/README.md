# PDF2SVGoEMFconverter

A Windows tool for converting PDF figures to SVG and Enhanced Metafile (EMF), particularly for inserting vector graphics from LaTeX, MATLAB, and Python into Microsoft Word. It uses the Inkscape command-line interface with the Poppler/Cairo PDF importer to preserve drawing details and mathematical notation.

**Author:** Nguyễn Bảo Huy (Bao-Huy Nguyen)  
CTI Lab4EV, School of Electrical and Electronic Engineering  
Hanoi University of Science and Technology, Hanoi, Vietnam

**Development note:** Developed through vibe coding with ChatGPT 6.3 Astra.

## Features

- PDF to SVG, EMF, or both formats.
- Batch conversion of multiple PDFs or all PDFs in a folder.
- Single-page and multiple-page selection.
- Optional cropping of blank margins.
- Graphical interface with percentage-based progress and completion feedback.
- Optional Windows File Explorer context menu integration.
- Centralized output folder.

## Requirements

- Windows.
- Python 3.9 or newer with Tkinter. Run.cmd checks the python command first, then the Windows py -3 launcher.
- Inkscape with Poppler/Cairo PDF import, page selection, plain SVG and EMF export. Matching 64-bit installations are recommended.

Conversion tests passed on Windows with Python 3.10.12 and 3.13.14 and Inkscape 1.3 (x64). Python 3.9 is the minimum API level. Other builds require verification. No additional Python packages are required.

At startup, the application displays the Python and Inkscape versions and checks the available command-line options. It prefers `--pages` and uses `--pdf-page` on older builds that advertise it. Poppler/Cairo import remains mandatory. Legacy option selection has been tested with simulated help output only.

For page counting, the converter looks for the Poppler GLib and GObject DLLs beside inkscape.exe. If they cannot be loaded, the program can use Poppler's optional pdfinfo.exe on PATH. If neither method works, repair the Inkscape installation or match its architecture to Python. Restart after correcting a setup error.

Inkscape is detected through PATH, Windows App Paths and common installation folders. To select a specific installation, set INKSCAPE_EXE to the full path of inkscape.exe. An invalid override must be corrected or removed.

Run `python -B converter.py --diagnose` from the Standard directory to check the command-line environment without converting a PDF. Run `python -B check.py` for actual SVG and EMF conversion tests and `python -B -m unittest test_compat` for compatibility checks.

## Getting started

1. Extract the program into a folder you can write to.
2. Double-click **Run.cmd**.
3. Use **Add PDFs** or **Add folder** to select the input files. You can also drag one or more PDFs onto Run.cmd.
4. Select the output format, pages, and cropping preferences.
5. Click **Convert**.
6. Click **Open Output** to access the converted files.

## Conversion and output behavior

- By default, the program exports both SVG and EMF from page 1, preserves the original page dimensions, and skips existing output files. Enable **Overwrite** to replace existing files.
- Enter a single page number, such as 2, to export that page using the original filename. Enter a range or list, such as 1,3-5, or enter all to export multiple pages with suffixes such as _p001 and _p003.
- All converted files are saved directly in the **Output** folder, regardless of the location of the source PDF. Duplicate output names within the same batch receive suffixes such as (2) and (3).
- Each input PDF contributes an equal share to the progress bar. A value of 100% indicates that the batch has finished processing. The completion message indicates saved and skipped files, or failed PDFs.
- The .runtime folder stores temporary files, an isolated Inkscape profile, and recent-file data for the conversion session.
- **Crop margins** uses the Inkscape drawing bounding box. A white rectangle covering the whole page may prevent cropping. For Matplotlib figures, exporting with transparent=True may help.
- The Poppler/Cairo importer generally converts text to vector paths. Consequently, text may no longer be editable as text. Embedded bitmap graphics remain raster graphics.
- The PDF is imported using --pdf-poppler and --pages. The resulting plain SVG is then used to generate the EMF, ensuring both formats share the same canvas. Check clipping and transparency effects when working with EMF.

## Command-line interface

Run these commands in PowerShell from the project directory.

```powershell
python -B converter.py "tests\Mạch RLC.pdf" -f svg -p 2 --crop
python -B converter.py "D:\Paper\Figures" -f both -p all
python -B converter.py "A.pdf" "B.pdf" -f emf --overwrite
python -B check.py
```

Use python -B converter.py --help to view all available options.

## Optional Windows File Explorer integration

Run.cmd works without registering a context menu. The following commands allow you to preview, install, or remove the optional context menu for the current Windows user.

```powershell
python -B explorer.py preview
python -B explorer.py install
python -B explorer.py remove
```

The install command modifies the current user's Windows Registry outside the project directory. Remove the menu before relocating the program.

The **PDF to SVG / EMF...** context menu opens the graphical interface for a PDF. On Windows 11, it may appear under **Show more options**. For batch conversion, use Add PDFs or drag multiple files onto Run.cmd.

## Quality assurance

The tests folder includes a two-page Matplotlib PDF named Mạch RLC.pdf, containing sinusoidal plots with different frequencies and mathematical labels. The converted examples without page suffixes represent the uncropped first page. The two pairs with page suffixes have cropped margins.

The sample.py script generates the test PDF using Matplotlib. Run it from the project directory with MPLCONFIGDIR set to .runtime. Matplotlib is only required for regenerating this sample.

The check.py script uses copies of the sample to verify page selection, batch processing, overwrite handling, vector structure, margin cropping, and progress reporting.

### Microsoft Word validation

An optional PowerShell script tests the insertion of SVG and EMF figures into Microsoft Word and the subsequent export of Word documents to PDF. It requires the desktop version of Microsoft Word. Word may create temporary data in the Windows user profile.

```powershell
powershell.exe -NoProfile -File .\tests\WordCheck.ps1
```

The script inserts each SVG and EMF in the tests folder into a separate document at a width of 5 inches, saves the DOCX and PDF files under tests/Word-..., and lists embedded raster images if pdfimages is available.

Compare the resulting PDFs with the source at high zoom (e.g., 800%), paying attention to mathematical subscripts, Greek symbols, thin lines, and dashed lines. A bitmap covering the entire figure warrants further examination. The absence of raster images alone does not guarantee perfect visual fidelity.

To extend the validation, convert vector PDFs from LaTeX/TikZ and MATLAB, copy the resulting files from Output into tests, and run the Word validation script again.

The automated conversion tests have passed. End-to-end Word validation remains to be completed.

## Project structure

| File or folder | Purpose |
| --- | --- |
| Run.cmd | Application launcher |
| app.pyw | Graphical interface |
| converter.py | Conversion engine and command-line interface |
| explorer.py | Optional Explorer context menu registration |
| check.py | Automated conversion tests |
| tests/ | Test figures and Word validation script |
| Output/ | Converted SVG and EMF files |
| .runtime/ | Local application runtime data |

## License and disclaimer

Copyright (c) 2026 Bao-Huy Nguyen.

The project's own source code is licensed under the GNU General Public License, version 3 (GPL-3.0-only). See the [LICENSE](../LICENSE) and [third-party notices](../THIRD-PARTY-NOTICES.md). Third-party components retain their respective licenses.

This software is provided free of charge as a convenience tool for academic and research activities, without any warranty, to the extent permitted by applicable law. Users are responsible for verifying the accuracy and suitability of converted files, especially mathematical notation, fine lines, clipping and transparency. The GPL's warranty disclaimer and limitation of liability (sections 15 and 16) apply. No support or maintenance commitment is implied.
