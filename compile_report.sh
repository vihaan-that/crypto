#!/bin/bash
# compile_report.sh - Compile the LaTeX report with bibliography

set -e  # Exit on error

echo "Compiling ECC Project Report..."
echo "================================"

# First pass
echo "[1/4] Running pdflatex (first pass)..."
pdflatex -interaction=nonstopmode report.tex > /dev/null 2>&1 || {
    echo "Error in first pdflatex run. Check report.log for details."
    exit 1
}

# Process bibliography
if [ -f "report.aux" ]; then
    echo "[2/4] Running bibtex..."
    bibtex report > /dev/null 2>&1 || {
        echo "Warning: bibtex had issues. Continuing anyway..."
    }
else
    echo "[2/4] Skipping bibtex (no .aux file)"
fi

# Second pass (include bibliography)
echo "[3/4] Running pdflatex (second pass)..."
pdflatex -interaction=nonstopmode report.tex > /dev/null 2>&1 || {
    echo "Error in second pdflatex run. Check report.log for details."
    exit 1
}

# Third pass (resolve references)
echo "[4/4] Running pdflatex (third pass)..."
pdflatex -interaction=nonstopmode report.tex > /dev/null 2>&1 || {
    echo "Error in third pdflatex run. Check report.log for details."
    exit 1
}

echo ""
echo "✓ Success! report.pdf generated"
echo ""
echo "Output file: report.pdf"
ls -lh report.pdf 2>/dev/null || echo "File size: $(du -h report.pdf | cut -f1)"

# Optional: Clean up auxiliary files
read -p "Clean up auxiliary files? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -f *.aux *.log *.bbl *.blg *.toc *.out
    echo "✓ Cleaned auxiliary files"
fi
