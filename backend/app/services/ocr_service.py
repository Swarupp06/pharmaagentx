import pytesseract
from PIL import Image
import io
import cv2
import numpy as np

# If Tesseract not detected automatically, uncomment below:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_prescription(image_bytes: bytes) -> str:
    # Convert bytes to PIL image
    image = Image.open(io.BytesIO(image_bytes))

    # Convert to OpenCV format
    open_cv_image = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)

    # Improve contrast
    gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

    # OCR extraction
    text = pytesseract.image_to_string(gray)

    return text