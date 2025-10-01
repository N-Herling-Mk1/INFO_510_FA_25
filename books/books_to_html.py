import os
import fitz  # PyMuPDF
import html
from pathlib import Path

def sanitize_name(s):
    return "".join(c if c.isalnum() or c in ('_', '-') else "_" for c in s)

def convert_pdf_to_html_with_images(pdf_path, output_dir=None):
    """
    Convert PDF text + embedded images per page into an HTML file with images.
    """
    doc = fitz.open(pdf_path)
    base = pdf_path.stem
    clean = sanitize_name(base)
    if output_dir is None:
        output_dir = pdf_path.parent

    # Prepare image output subfolder
    img_folder = output_dir / f"{clean}_imgs"
    img_folder.mkdir(exist_ok=True)

    html_path = output_dir / f"{clean}.html"

    html_lines = []
    html_lines.append("<!DOCTYPE html>")
    html_lines.append("<html><head><meta charset='utf-8'>")
    html_lines.append(f"<title>{base}</title>")
    # Some basic style
    html_lines.append("""<style>
        body { font-family: sans-serif; margin: 1em; }
        .page { margin-bottom: 3em; border-bottom: 1px solid #ccc; padding-bottom: 2em; }
        .page h2 { margin-top: 1em; }
        .imgs { margin: 1em 0; }
        .imgs img { max-width: 100%; margin: 0.5em 0; }
    </style>""")
    html_lines.append("</head><body>")
    html_lines.append(f"<h1>{base}</h1>")

    for i in range(len(doc)):
        page = doc[i]
        html_lines.append(f"<div class='page' id='page_{i+1}'>")
        html_lines.append(f"<h2>Page {i+1}</h2>")

        # Extract text of page
        text = page.get_text("text")
        # Escape HTML special chars
        text = html.escape(text)
        # Replace line breaks with <br>
        text = text.replace("\n", "<br>\n")
        html_lines.append(f"<div class='text'>{text}</div>")

        # Extract images from the page
        image_list = page.get_images(full=True)
        if image_list:
            html_lines.append("<div class='imgs'>")
            for img_index, img_info in enumerate(image_list):
                xref = img_info[0]
                base_image = doc.extract_image(xref)
                img_bytes = base_image["image"]
                ext = base_image["ext"]
                img_filename = f"{clean}_p{i+1}_img{img_index+1}.{ext}"
                img_path = img_folder / img_filename
                with open(img_path, "wb") as imgf:
                    imgf.write(img_bytes)
                html_lines.append(f"<img src='{img_folder.name}/{img_filename}' alt='Image {img_index+1}'>")
            html_lines.append("</div>")

        html_lines.append("</div>")  # end .page

    html_lines.append("</body></html>")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html_lines))

    print(f"HTML file written: {html_path}")
    print(f"Images in folder: {img_folder}")

def main():
    # Directory where script + PDFs reside
    directory = Path(__file__).parent
    pdf_names = [
        "Bayesian Data Analysis.pdf",
        "Luis-Sucar_2020_Probabilistic graph models.pdf"
    ]
    for name in pdf_names:
        pdf_path = directory / name
        if pdf_path.exists():
            convert_pdf_to_html_with_images(pdf_path)
        else:
            print("PDF not found:", pdf_path)

if __name__ == "__main__":
    from pathlib import Path
    main()
