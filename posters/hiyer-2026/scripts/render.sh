#!/bin/bash
# Renders the .pptx itself with LibreOffice (Liberation Sans stands in for Arial, with the same widths) to a PDF,
# then rasterises the PDF with PyMuPDF.
# usage: scripts/render.sh [poster.pptx] [preview dpi]   (from the poster's folder)
# Needs libreoffice-impress (`sudo apt-get update && sudo apt-get install libreoffice-impress`) and `pip install pymupdf`.
set -euo pipefail
cd "$(dirname "$0")/.."
PPTX="${1:-HIYER_poster_Vertical_Cloud_Lab.pptx}"
DPI="${2:-40}"
TMP=$(mktemp -d)
cp "$PPTX" "$TMP/poster.pptx"
(cd "$TMP" && timeout 600 soffice --headless --convert-to pdf poster.pptx >/dev/null 2>&1)
cp "$TMP/poster.pdf" "${PPTX%.pptx}.pdf"
python3 - "$TMP/poster.pdf" "$DPI" <<'EOF'
import sys, pymupdf
doc = pymupdf.open(sys.argv[1]); page = doc[0]
print(f'PDF page: {page.rect.width / 72:.2f} x {page.rect.height / 72:.2f} in')
page.get_pixmap(dpi=int(sys.argv[2])).save('preview.png')
page.get_pixmap(dpi=100).save('/tmp/poster_100dpi.png')
EOF
rm -rf "$TMP"
echo "wrote ${PPTX%.pptx}.pdf and preview.png"
