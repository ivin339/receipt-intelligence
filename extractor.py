import json, torch, re
import pytesseract
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance
from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

MODEL_DIR = Path("./cord-model")
MAX_LEN   = 512
device    = torch.device("cuda" if torch.cuda.is_available() else "cpu")

processor = LayoutLMv3Processor.from_pretrained(MODEL_DIR, apply_ocr=False)
model     = LayoutLMv3ForTokenClassification.from_pretrained(MODEL_DIR).to(device)
model.eval()

with open(MODEL_DIR / "label_maps.json") as f:
    maps     = json.load(f)
    id2label = {int(k): v for k, v in maps["id2label"].items()}


def preprocess_image(image: Image.Image) -> Image.Image:
    """Enhance image for better OCR — sharpness + contrast."""
    image = image.convert("RGB")
    image = ImageEnhance.Contrast(image).enhance(2.0)
    image = ImageEnhance.Sharpness(image).enhance(2.0)
    return image


def ocr_image(image: Image.Image):
    """Run tesseract → (words, normalized_bboxes)."""
    img_w, img_h = image.size
    data = pytesseract.image_to_data(
        image,
        output_type=pytesseract.Output.DICT,
        config="--psm 6"
    )
    words, bboxes = [], []
    for i, word in enumerate(data["text"]):
        word = word.strip()
        if not word:
            continue
        # Lowered to 20 — catches prices like 46,000 that were dropped before
        if int(data["conf"][i]) < 20:
            continue
        x, y, w, h = data["left"][i], data["top"][i], data["width"][i], data["height"][i]
        box = [
            int(1000 * x / img_w),
            int(1000 * y / img_h),
            int(1000 * (x + w) / img_w),
            int(1000 * (y + h) / img_h),
        ]
        box = [min(max(c, 0), 1000) for c in box]
        box[2] = max(box[2], box[0] + 1)
        box[3] = max(box[3], box[1] + 1)
        words.append(word)
        bboxes.append(box)
    return words, bboxes


def postprocess(fields: dict) -> dict:
    """
    Clean up extracted fields:
    - TOTAL_PRICE: extract only numeric values (strip label noise like SUBTTL, PB1)
    - MENU_PRICE:  join fragmented numbers like '261 ,000' → '261,000'
    """
    result = {}

    for field, value in fields.items():
        if field == "TOTAL_PRICE":
            # Extract all number patterns: 304,326 or 261,000 or 77,866
            nums = re.findall(r'\d[\d,\.]*\d', value)
            if nums:
                # Take the largest number as the total
                def to_int(s):
                    try: return int(s.replace(",", "").replace(".", ""))
                    except: return 0
                result["TOTAL_PRICE"] = max(nums, key=to_int)
        elif field == "MENU_PRICE":
            # Fix split numbers: '261 ,000' → '261,000'
            cleaned = re.sub(r'(\d+)\s+,(\d+)', r'\1,\2', value)
            result["MENU_PRICE"] = cleaned
        else:
            result[field] = value

    return result


def extract(image: Image.Image) -> dict:
    """Full pipeline: PIL image → preprocess → OCR → LayoutLMv3 → clean JSON."""
    image = preprocess_image(image)
    words, bboxes = ocr_image(image)

    if not words:
        return {"error": "No text found in image"}

    enc = processor(
        image, words, boxes=bboxes,
        truncation=True, padding="max_length",
        max_length=MAX_LEN, return_tensors="pt",
    ).to(device)

    with torch.no_grad():
        logits = model(**enc).logits

    pred_ids = logits.argmax(-1).squeeze().tolist()
    word_ids  = enc.word_ids()

    seen, word_preds, word_toks = set(), {}, {}
    for tok_i, w_i in enumerate(word_ids):
        if w_i is None or w_i in seen:
            continue
        seen.add(w_i)
        word_preds[w_i] = id2label.get(pred_ids[tok_i], "O")
        word_toks[w_i]  = words[w_i] if w_i < len(words) else ""

    fields = {}
    for w_i, label in word_preds.items():
        if label == "O":
            continue
        field = label.split("-", 1)[1]
        fields.setdefault(field, []).append(word_toks[w_i])

    raw = {k: " ".join(v) for k, v in fields.items()}
    return postprocess(raw)