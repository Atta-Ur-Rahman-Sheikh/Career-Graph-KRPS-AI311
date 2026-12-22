"""Build the final two-column IEEEtran paper using Tectonic."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    docs = Path(__file__).resolve().parents[1] / "docs"
    if not shutil.which("tectonic"):
        raise SystemExit("Install Tectonic or compile docs/ieee/main.tex using pdfLaTeX.")
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run(
            ["tectonic", "--outdir", temp, "main.tex"], cwd=docs / "ieee", check=True
        )
        target = docs / "CareerGraph-report.pdf"
        shutil.copyfile(Path(temp) / "main.pdf", target)
        print(target)


if __name__ == "__main__":
    main()
