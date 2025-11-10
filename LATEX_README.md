# LaTeX Compilation Guide

This directory contains LaTeX source files for the ECC project report and presentation.

## Files

- `report.tex` - Main project report (6-8 pages)
- `slides.tex` - Beamer presentation slides (12 slides)
- `bibliography.bib` - BibTeX references
- `LATEX_README.md` - This file

## Prerequisites

Install a TeX distribution:

### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install texlive-full texlive-latex-extra texlive-bibtex-extra
```

### macOS (with Homebrew)
```bash
brew install --cask mactex
# Or use BasicTeX for a smaller installation:
brew install --cask basictex
sudo tlmgr install collection-latexrecommended
```

### Windows
Download and install [MiKTeX](https://miktex.org/download) or [TeX Live](https://tug.org/texlive/).

## Compiling the Report

### Method 1: Using pdflatex (recommended)

```bash
# Compile the report
pdflatex report.tex
bibtex report
pdflatex report.tex
pdflatex report.tex

# Output: report.pdf
```

The multiple runs are needed to:
1. First run: Generate auxiliary files
2. BibTeX: Process citations
3. Second run: Include bibliography
4. Third run: Resolve all references

### Method 2: Using latexmk (automated)

```bash
# Install latexmk (usually included in TeX distributions)
latexmk -pdf report.tex

# Output: report.pdf
```

### Method 3: Overleaf (online)

1. Go to [Overleaf.com](https://www.overleaf.com/)
2. Create a new project → Upload Project
3. Upload `report.tex`, `bibliography.bib`
4. Click "Recompile" to generate PDF

## Compiling the Slides

```bash
# Compile the presentation
pdflatex slides.tex
pdflatex slides.tex

# Output: slides.pdf
```

Slides don't need BibTeX unless you add citations (currently no \cite commands in slides.tex).

### Viewing with Notes

To generate slides with speaker notes visible:

```bash
# Edit slides.tex and add before \begin{document}:
# \setbeameroption{show notes}

pdflatex slides.tex
pdflatex slides.tex
```

## Adding Plots to Slides

The slides have placeholders for plots from `bench_analysis.ipynb`. To insert them:

1. **Export plots from Jupyter**:
   - Open `bench_analysis.ipynb`
   - Run all cells to generate plots
   - Right-click each plot → "Save image as..." → PNG or PDF
   - Save as: `plot_sign_vs_verify.png`, `plot_rsa_scaling.png`, etc.

2. **Place images in same directory as `slides.tex`**

3. **Update slides.tex**:
   Replace the placeholder text with:
   ```latex
   \includegraphics[width=0.8\textwidth]{plot_sign_vs_verify.png}
   ```

Example for Slide 8 (Sign vs Verify):
```latex
\begin{frame}{Visualization: Sign vs Verify}
\begin{center}
\includegraphics[width=0.85\textwidth]{plot_sign_vs_verify.png}
\end{center}

\vspace{1em}
\textbf{Observations}:
...
\end{frame}
```

## Common Issues

### Missing Packages

If compilation fails with "File X.sty not found":

```bash
# Ubuntu/Debian
sudo apt-get install texlive-latex-extra texlive-fonts-recommended

# macOS (with TeX Live)
sudo tlmgr install <package-name>
```

### Bibliography Not Showing

Ensure you run in this order:
```bash
pdflatex report.tex   # First pass
bibtex report         # Process .bib file
pdflatex report.tex   # Second pass (includes bib)
pdflatex report.tex   # Third pass (resolves refs)
```

### Plots Not Appearing in Slides

1. Check that image files are in the same directory as `slides.tex`
2. Ensure filename extensions match (`.png`, `.pdf`, `.jpg`)
3. Try compiling with `pdflatex -shell-escape slides.tex` if using external graphics

## Customization

### Change Author/Title

Edit the header in `report.tex` or `slides.tex`:

```latex
\title{Your Custom Title}
\author{Your Name \\ Your Department \\ Your University}
\date{November 2025}
```

### Adjust Page Margins (Report)

In `report.tex`, change:
```latex
\usepackage[margin=1in]{geometry}
```

### Change Slide Theme (Presentation)

In `slides.tex`, replace:
```latex
\usetheme{Madrid}
\usecolortheme{default}
```

Popular themes: `Boadilla`, `AnnArbor`, `CambridgeUS`, `Warsaw`

## Generating Handouts (Slides)

To create a handout version (multiple slides per page, no animations):

```bash
# Edit slides.tex, change documentclass line to:
# \documentclass[handout, aspectratio=169]{beamer}

pdflatex slides.tex
```

## Quick Compilation Scripts

### Bash script for report (Linux/macOS)

```bash
#!/bin/bash
# compile_report.sh
pdflatex report.tex && \
bibtex report && \
pdflatex report.tex && \
pdflatex report.tex && \
echo "✓ report.pdf generated successfully"
```

Make executable: `chmod +x compile_report.sh`

### Bash script for slides

```bash
#!/bin/bash
# compile_slides.sh
pdflatex slides.tex && \
pdflatex slides.tex && \
echo "✓ slides.pdf generated successfully"
```

## Clean Build Artifacts

```bash
# Remove auxiliary files
rm -f *.aux *.log *.bbl *.blg *.toc *.out *.nav *.snm *.fls *.fdb_latexmk

# Keep only source (.tex, .bib) and output (.pdf) files
```

Or use latexmk:
```bash
latexmk -c     # Clean auxiliary files
latexmk -C     # Clean all including PDF
```

## File Structure

After compilation, you should have:

```
crypto/
├── report.tex              # Main report source
├── slides.tex              # Presentation source
├── bibliography.bib        # References
├── LATEX_README.md         # This file
├── report.pdf              # Compiled report (generated)
├── slides.pdf              # Compiled slides (generated)
├── plot_*.png              # Exported plots (optional)
└── *.aux, *.log, etc.      # Build artifacts (can delete)
```

## Presentation Tips

### For the 12-minute presentation:

1. **Practice timing**: Aim for ~1 minute per slide
2. **Use notes**: Press 'S' in PDF viewers to see speaker notes
3. **Highlight key numbers**: 28×, 80×, 185× speedups
4. **Prepare demo**: Have `btc_keys.py` ready to run live
5. **Anticipate questions**: Implementation details, security trade-offs, post-quantum

### Slide Navigation

During presentation (in most PDF viewers):
- `→` or `Space`: Next slide
- `←`: Previous slide
- `Esc` or `q`: Exit fullscreen
- `B`: Blank screen (pause)

## Additional Resources

- **LaTeX Tutorial**: [Overleaf Documentation](https://www.overleaf.com/learn)
- **Beamer Guide**: [CTAN Beamer Documentation](https://ctan.org/pkg/beamer)
- **BibTeX Reference**: [BibTeX Format](https://www.bibtex.org/Format/)

## Support

If you encounter issues:
1. Check the `.log` file for error messages
2. Search for the error on [TeX StackExchange](https://tex.stackexchange.com/)
3. Verify all required packages are installed

---

**Last updated**: November 9, 2025
