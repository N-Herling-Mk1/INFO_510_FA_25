import os
import re
import json
import fitz  # PyMuPDF

# Configuration
LECTURE_DIR = "."
MASTER_HTML_FILE = "master_INFO_510_Lectures.html"
PROCESSED_TRACKER = ".processed.json"
IMAGES_DIR_NAME = "lecture_images"  # folder prefix for storing images per lecture

def load_processed():
    if os.path.exists(PROCESSED_TRACKER):
        with open(PROCESSED_TRACKER, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()

def save_processed(processed):
    with open(PROCESSED_TRACKER, "w", encoding="utf-8") as f:
        json.dump(sorted(list(processed)), f, indent=2, ensure_ascii=False)

def get_sorted_pdf_files():
    files = [f for f in os.listdir(LECTURE_DIR) if f.lower().endswith(".pdf")]
    files.sort(key=lambda f: int(re.match(r"(\d+)_", f).group(1)) if re.match(r"(\d+)_", f) else -1)
    return files

def create_master_html_if_missing():
    if not os.path.exists(MASTER_HTML_FILE):
        print(f"Creating new master HTML file: {MASTER_HTML_FILE}")
        with open(MASTER_HTML_FILE, "w", encoding="utf-8") as f:
            f.write("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>INFO 510 Lectures</title>
<style>
  body {
    font-family: Arial, sans-serif;
    margin: 40px;
    line-height: 1.5;
  }
  h1 {
    border-bottom: 2px solid #333;
    padding-bottom: 10px;
  }
  h2 {
    border-bottom: 1px solid #ccc;
    padding-bottom: 8px;
  }
  h3 {
    color: #555;
    margin-top: 30px;
  }
  img {
    max-width: 90%;
    margin: 10px 0;
    border: 1px solid #ccc;
    display: block;
  }
  hr {
    margin: 40px 0;
  }
  pre {
    white-space: pre-wrap;
    font-family: Consolas, monospace;
    background: #f9f9f9;
    padding: 10px;
    border-radius: 3px;
    border: 1px solid #ddd;
  }
</style>
</head>
<body>
<h1>INFO 510 Lectures</h1>
<!-- Lectures will be appended below -->
""")

def extract_text_and_images_per_page(pdf_path, output_image_base_dir, lecture_title):
    os.makedirs(output_image_base_dir, exist_ok=True)
    doc = fitz.open(pdf_path)

    html_parts = []
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)

        # Extract text for this page
        text = page.get_text("text")
        html_parts.append(f"<h3>Page {page_num + 1}</h3>")
        html_parts.append(f"<pre>{text}</pre>")

        # Extract images on this page
        image_list = page.get_images(full=True)
        for img_index, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            image_filename = f"img_page{page_num + 1}_{img_index}.{image_ext}"
            image_path = os.path.join(output_image_base_dir, image_filename)

            with open(image_path, "wb") as img_file:
                img_file.write(image_bytes)

            # Insert image tag inline with alt and data-page attribute
            img_rel_path = os.path.join(
                os.path.basename(output_image_base_dir), image_filename
            ).replace("\\", "/")
            html_parts.append(
                f'<img src="{img_rel_path}" alt="Image from {lecture_title} page {page_num + 1}" data-page="{page_num + 1}">'
            )

    return "\n".join(html_parts)

def append_to_master(lecture_title, html_content):
    create_master_html_if_missing()
    with open(MASTER_HTML_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n<!-- {lecture_title} -->\n")
        f.write(f"<h2>{lecture_title}</h2>\n")
        f.write(html_content)
        f.write("<hr>\n")  # separator between lectures

def process_lecture(pdf_filename):
    pdf_path = os.path.join(LECTURE_DIR, pdf_filename)
    lecture_title = pdf_filename.replace("_", " ").replace(".pdf", "")

    lecture_image_dir_name = f"{IMAGES_DIR_NAME}_{lecture_title.replace(' ', '_')}"
    lecture_image_dir = os.path.join(LECTURE_DIR, lecture_image_dir_name)

    print(f"Processing {pdf_filename} ...")
    combined_html = extract_text_and_images_per_page(pdf_path, lecture_image_dir, lecture_title)
    append_to_master(lecture_title, combined_html)

def main():
    print("📚 Lecture HTML Builder with Inline Image Extraction")
    print("Scanning directory for new PDFs...\n")

    processed = load_processed()
    files = get_sorted_pdf_files()

    new_files = [f for f in files if f not in processed]

    if not new_files:
        print("✅ No new lectures to process.")
        return

    create_master_html_if_missing()

    for filename in new_files:
        print(f"➕ Processing: {filename}")
        try:
            process_lecture(filename)
            processed.add(filename)
            print(f"✅ Added to master HTML: {filename}\n")
        except Exception as e:
            print(f"❌ Failed to process {filename}: {e}")

    save_processed(processed)
    print("\n🎉 Update complete! Master HTML updated.\n")

if __name__ == "__main__":
    main()
