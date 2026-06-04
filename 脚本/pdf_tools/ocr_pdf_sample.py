from pathlib import Path
import subprocess

import pypdfium2 as pdfium


BASE = Path("/Volumes/Lexar2T/鲸锐体育/学习资料")
OUT = Path("/Volumes/Lexar2T/AI协作/暂存/鲸锐体育AI学习杂志PPT")
TESSDATA = Path("/Volumes/Lexar2T/AI协作/脚本/pdf_tools/tessdata")


def sample_pages(total: int) -> list[int]:
    pages = set(range(1, min(total, 8) + 1))
    for ratio in (0.2, 0.35, 0.5, 0.65, 0.8, 0.92):
        pages.add(max(1, min(total, round(total * ratio))))
    pages.update(range(max(1, total - 3), total + 1))
    return sorted(pages)


def ocr_image(image_path: Path) -> str:
    result = subprocess.run(
        [
            "tesseract",
            str(image_path),
            "stdout",
            "-l",
            "chi_sim+eng",
            "--tessdata-dir",
            str(TESSDATA),
            "--psm",
            "6",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def main() -> None:
    img_dir = OUT / "ocr_images"
    img_dir.mkdir(parents=True, exist_ok=True)

    for pdf_path in sorted(BASE.glob("*.pdf")):
        doc = pdfium.PdfDocument(str(pdf_path))
        pages = sample_pages(len(doc))
        chunks = [f"# {pdf_path.name}", f"pages: {len(doc)}", f"sample: {pages}"]
        print(f"--- {pdf_path.name} pages={len(doc)} sample={pages}")

        safe_stem = "".join(c if c.isalnum() else "_" for c in pdf_path.stem)[:40]
        for page_no in pages:
            page = doc[page_no - 1]
            bitmap = page.render(scale=1.6).to_pil()
            image_path = img_dir / f"{safe_stem}_p{page_no:03d}.png"
            bitmap.save(image_path)
            text = ocr_image(image_path)
            chunks.append(f"\n\n--- PAGE {page_no} ---\n{text}")
            preview = " ".join(text.split())[:220]
            print(f"p{page_no:03d}: {preview}")

        out_path = OUT / f"{pdf_path.stem}.ocr-sample.txt"
        out_path.write_text("\n".join(chunks), encoding="utf-8")


if __name__ == "__main__":
    main()
