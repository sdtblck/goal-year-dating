"""Write the text of a PDF to a text file, one page marker per page."""

import sys
from pathlib import Path

from pypdf import PdfReader


def main() -> None:
    reader = PdfReader(sys.argv[1])
    Path(sys.argv[2]).write_text("\n".join(f"\n=== page {i + 1} ===\n{p.extract_text() or ''}" for i, p in enumerate(reader.pages)))
    print(len(reader.pages), "pages")


if __name__ == "__main__":
    main()
