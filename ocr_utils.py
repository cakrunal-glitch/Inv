from PIL import Image, ImageOps
import pytesseract
import easyocr
import io

reader = easyocr.Reader(['en'], gpu=False)

def ocr_tesseract(image_bytes, lang='eng', psm=3):
    try:
        img = Image.open(io.BytesIO(image_bytes))
    except Exception:
        # maybe already bytes from file on disk
        img = Image.open(image_bytes)
    img = ImageOps.grayscale(img)
    text = pytesseract.image_to_string(img, lang=lang, config=f'--psm {psm}')
    return text

def ocr_easyocr(image_bytes):
    try:
        bounds = reader.readtext(image_bytes)
        lines = [b[1] for b in bounds]
        return '\n'.join(lines)
    except Exception as e:
        return ''
