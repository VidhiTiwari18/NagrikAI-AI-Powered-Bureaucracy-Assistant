
from threading import Lock

reader = None
reader_lock = Lock()


def get_reader():
    """
    Initialize the OCR model only when required.
    Reuse the initialized model for subsequent requests.
    """

    global reader

    if reader is None:
        with reader_lock:
            if reader is None:
                import easyocr

                reader = easyocr.Reader(["en"], gpu=False)

    return reader


def extract_text(image_path: str) -> str:
    """
    Extract text from an image using EasyOCR.
    """

    ocr_reader = get_reader()

    result = ocr_reader.readtext(image_path)

    extracted_text = "\n".join(
        [item[1] for item in result]
    )

    return extracted_text
