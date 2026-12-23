#!/bin/sh
# Open the Word report in Microsoft Word (macOS), update the table of contents
# and page numbers, save, and export the PDF next to it.
#   sh report/tools/export_pdf.sh
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
NAME="GROUP13-COMPRESSING SOUND BY THROWING AWAY FOURIER COEFFICIENTS"
DOCX="$ROOT/submission/$NAME.docx"
PDF="$ROOT/submission/$NAME.pdf"
osascript <<OSA
tell application "Microsoft Word"
  activate
  open POSIX file "$DOCX"
  if (count of tables of contents of document 1) > 0 then update table of contents 1 of document 1
  save document 1
  save as document 1 file name "$PDF" file format format PDF
  close document 1 saving no
end tell
OSA
echo "$PDF"
