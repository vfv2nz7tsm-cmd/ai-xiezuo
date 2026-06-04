from pathlib import Path

import pdfplumber


BASE = Path("/Volumes/Lexar2T/鲸锐体育/学习资料")
OUT = Path("/Volumes/Lexar2T/AI协作/暂存/鲸锐体育AI学习杂志PPT")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf_path in sorted(BASE.glob("*.pdf")):
        print(f"--- {pdf_path.name}")
        texts: list[str] = []
        with pdfplumber.open(str(pdf_path)) as pdf:
            print(f"pages {len(pdf.pages)}")
            for page_no, page in enumerate(pdf.pages, 1):
                text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
                if text.strip():
                    texts.append(f"\n\n--- PAGE {page_no} ---\n{text}")

        full_text = "".join(texts)
        out_path = OUT / f"{pdf_path.stem}.txt"
        out_path.write_text(full_text, encoding="utf-8")
        preview = full_text[:1800].replace("\n", " ")
        print(preview)


if __name__ == "__main__":
    main()
