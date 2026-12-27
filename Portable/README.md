# PDF2SVGoEMFconverter — Portable for Windows x64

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
- Centralized output folder.

## Portable edition

Extract the entire ZIP to a short, writable local folder such as C:\Tools\PDF2Vector. Keep all files together. Do not run the application from the ZIP.

Double-click **PDF2SVGoEMF.exe**, or drag PDF files onto it. The launcher uses Windows .NET Framework 4.x. **Run.cmd** is an alternative launcher that also displays diagnostic messages. No separate installation of Python or Inkscape is needed. This edition does not register an Explorer menu.

The bundled Inkscape 1.3 distribution includes Python 3.10.12 and Tkinter. Its license files and credits are in Inkscape/share/inkscape/doc and the Python license is in Inkscape/lib/python3.10/LICENSE.txt. Keep these notices with the package. Upstream projects: https://inkscape.org/release/inkscape-1.3/ and https://www.python.org/downloads/release/python-31012/.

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
.\Inkscape\bin\python.exe -E -s -B converter.py "tests\Mạch RLC.pdf" -f svg -p 2 --crop
.\Inkscape\bin\python.exe -E -s -B converter.py "D:\Paper\Figures" -f both -p all
.\Inkscape\bin\python.exe -E -s -B converter.py "A.pdf" "B.pdf" -f emf --overwrite
.\Inkscape\bin\python.exe -E -s -B check.py
```

Use .\Inkscape\bin\python.exe -E -s -B converter.py --help to view all available options.

## Testing

The included two-page PDF in tests contains mathematical notation and fine lines. Run check.py as shown above for automated conversion checks. For visual validation in Word, insert the exported graphics, export to PDF and compare the result with the source at high zoom.

## Sharing

Send the original portable ZIP. Output and .runtime may contain your converted figures and recent file paths after use. These are excluded from the distribution archive.

## License and disclaimer

Copyright (c) 2026 Bao-Huy Nguyen.

The project's own source code is licensed under the GNU General Public License, version 3 (GPL-3.0-only). See `LICENSE` and `THIRD-PARTY-NOTICES.md` in the repository root or alongside the application files in the updated portable distribution. Third-party components retain their respective licenses.

This software is provided free of charge as a convenience tool for academic and research activities, without any warranty, to the extent permitted by applicable law. Users are responsible for verifying the accuracy and suitability of converted files, especially mathematical notation, fine lines, clipping and transparency. The GPL's warranty disclaimer and limitation of liability (sections 15 and 16) apply. No support or maintenance commitment is implied.
