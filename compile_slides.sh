#!/bin/bash
# compile_slides.sh - Compile the Beamer presentation

set -e  # Exit on error

echo "Compiling ECC Presentation Slides..."
echo "====================================="

# First pass
echo "[1/2] Running pdflatex (first pass)..."
pdflatex -interaction=nonstopmode slides.tex > /dev/null 2>&1 || {
    echo "Error in first pdflatex run. Check slides.log for details."
    exit 1
}

# Second pass (resolve references)
echo "[2/2] Running pdflatex (second pass)..."
pdflatex -interaction=nonstopmode slides.tex > /dev/null 2>&1 || {
    echo "Error in second pdflatex run. Check slides.log for details."
    exit 1
}

echo ""
echo "✓ Success! slides.pdf generated"
echo ""
echo "Output file: slides.pdf"
ls -lh slides.pdf 2>/dev/null || echo "File size: $(du -h slides.pdf | cut -f1)"

# Optional: Clean up auxiliary files
read -p "Clean up auxiliary files? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -f *.aux *.log *.nav *.out *.snm *.toc
    echo "✓ Cleaned auxiliary files"
fi
