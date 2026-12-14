import io
import os
import re
import tempfile
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
import fitz

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024  # 25 MB

CYRILLIC = {
    "а":"a", "б":"b", "в":"v", "г":"g", "д":"d", "е":"e",
    "ё":"yo", "ж":"j", "з":"z", "и":"i", "й":"y", "к":"k",
    "л":"l", "м":"m", "н":"n", "о":"o", "п":"p", "р":"r",
    "с":"s", "т":"t", "у":"u", "ф":"f", "х":"x", "ц":"ts",
    "ч":"ç", "ш":"ş", "щ":"şç", "ъ":"", "ы":"i", "ь":"",
    "э":"e", "ю":"yu", "я":"ya", "ў":"ö", "қ":"q", "ғ":"ğ",
    "ҳ":"h"
}

def transliterate(text):
    result = []
    for i, char in enumerate(text):
        lower = char.lower()

        if lower == "е":
            # Common Uzbek spelling: word-initial "Е" -> "Ye".
            previous = text[i - 1] if i > 0 else ""
            converted = "ye" if i == 0 or (previous and not previous.isalnum()) else "e"
        else:
            converted = CYRILLIC.get(lower, char)

        if char.isupper() and converted != char and converted:
            converted = converted[0].upper() + converted[1:]
        result.append(converted)

    return "".join(result)

def find_font():
    candidates = [
        os.environ.get("PDF_FONT"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None

def convert_pdf_bytes(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    if doc.is_encrypted:
        doc.close()
        raise ValueError("Parol bilan himoyalangan PDF fayllar hozircha qo‘llab-quvvatlanmaydi.")
    if len(doc) > 300:
        doc.close()
        raise ValueError("PDF 300 sahifadan oshmasligi kerak.")

    font_path = find_font()
    converted_count = 0

    for page in doc:
        spans_to_replace = []
        page_dict = page.get_text("dict")

        for block in page_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    original = span.get("text", "")
                    if not any("\u0400" <= c <= "\u04FF" for c in original):
                        continue
                    new_text = transliterate(original)
                    if new_text != original:
                        spans_to_replace.append({
                            "rect": fitz.Rect(span["bbox"]),
                            "text": new_text,
                            "size": float(span.get("size", 10)),
                            "color": span.get("color", 0),
                        })

        # Remove the old selectable text, then place the transliterated text.
        for item in spans_to_replace:
            page.add_redact_annot(item["rect"], fill=(1, 1, 1), cross_out=False)

        if spans_to_replace:
            page.apply_redactions(images=0, graphics=0, text=0)

        for item in spans_to_replace:
            color_int = item["color"]
            color = (
                ((color_int >> 16) & 255) / 255,
                ((color_int >> 8) & 255) / 255,
                (color_int & 255) / 255
            )
            rect = item["rect"]
            size = item["size"]
            inserted = False

            while size >= 4:
                kwargs = {
                    "rect": rect,
                    "buffer": item["text"],
                    "fontsize": size,
                    "color": color,
                    "align": fitz.TEXT_ALIGN_LEFT,
                    "overlay": True,
                }
                if font_path:
                    kwargs["fontfile"] = font_path
                    kwargs["fontname"] = "customfont"
                else:
                    kwargs["fontname"] = "helv"

                remaining = page.insert_textbox(**kwargs)
                if remaining >= 0:
                    inserted = True
                    break
                size -= 0.5

            # Count even if a particularly narrow original text box could not fit.
            converted_count += 1

    output = io.BytesIO()
    doc.save(output, garbage=4, deflate=True)
    doc.close()
    output.seek(0)
    return output, converted_count

@app.errorhandler(413)
def too_large(_error):
    return render_template("index.html", error="Fayl hajmi 25 MB dan oshmasligi kerak."), 413

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        uploaded = request.files.get("pdf_file")
        if not uploaded or not uploaded.filename:
            return render_template("index.html", error="Avval PDF faylni tanlang."), 400
        if not uploaded.filename.lower().endswith(".pdf"):
            return render_template("index.html", error="Faqat PDF formatidagi fayl qabul qilinadi."), 400

        try:
            raw = uploaded.read()
            if not raw.startswith(b"%PDF"):
                raise ValueError("Yuklangan fayl haqiqiy PDF emas.")
            converted, count = convert_pdf_bytes(raw)
            safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", uploaded.filename.rsplit(".", 1)[0])
            output_name = f"{safe_name}_LOTIN.pdf"
            response = send_file(
                converted,
                mimetype="application/pdf",
                as_attachment=True,
                download_name=output_name
            )
            response.headers["X-Converted-Spans"] = str(count)
            return response
        except Exception as exc:
            return render_template("index.html", error=f"Konvertatsiya amalga oshmadi: {exc}"), 400

    return render_template("index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
