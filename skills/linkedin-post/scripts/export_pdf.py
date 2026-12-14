"""Export a single PPTX in an isolated LibreOffice profile."""

import os
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape


def export(deck):
    fonts = Path(__file__).resolve().parents[1] / "assets/fonts"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        config = folder / "fonts.conf"
        config.write_text(f"""<?xml version="1.0"?>
<fontconfig><dir>{escape(str(fonts))}</dir><cachedir>{escape(tmp)}</cachedir>
<include>/etc/fonts/fonts.conf</include></fontconfig>""")
        result = subprocess.run(
            [
                "soffice",
                "-env:UserInstallation=" + (folder / "office").as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(deck.parent),
                str(deck),
            ],
            env={**os.environ, "FONTCONFIG_FILE": str(config)},
            text=True,
            capture_output=True,
            check=False,
            timeout=120,
        )
        pdf = deck.with_suffix(".pdf")
        if result.returncode or not pdf.is_file():
            raise RuntimeError("LibreOffice export failed. " + result.stdout + result.stderr)
        return pdf
