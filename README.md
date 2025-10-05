# OCR Scanner

A Python-based image scanning and OCR (Optical Character Recognition) application that extracts text from images using Tesseract OCR.

## Features

- Extract text from images (PNG, JPG, JPEG, TIFF, BMP)
- Automatic image preprocessing for better OCR accuracy
- Support for multiple output formats (text, JSON)
- Batch processing for multiple images
- Command-line interface for easy usage
- Confidence scores for OCR results

## Prerequisites

- Python 3.7 or higher
- Tesseract OCR installed on your system

### Installing Tesseract

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download installer from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/ocr-scanner.git
cd ocr-scanner
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install the package:
```bash
pip install -e .
```

## Usage

### Command Line Interface

Process a single image:
```bash
ocr-scan image.png
```

Process with specific output format:
```bash
ocr-scan image.png --format json
```

Save output to file:
```bash
ocr-scan image.png --output result.txt
```

Process multiple images:
```bash
ocr-scan image1.png image2.jpg image3.png
```

### Python API

```python
from src.scanner import OCRScanner

# Initialize scanner
scanner = OCRScanner()

# Process an image
result = scanner.scan_image('path/to/image.png')
print(result['text'])
print(f"Confidence: {result['confidence']}")

# Batch processing
results = scanner.scan_batch(['image1.png', 'image2.png'])
```

## Project Structure

```
ocr-scanner/
├── src/
│   ├── __init__.py
│   ├── scanner.py      # Core OCR functionality
│   └── cli.py          # Command-line interface
├── tests/
│   └── test_scanner.py # Unit tests
├── examples/
│   └── sample_usage.py # Example usage
├── requirements.txt     # Dependencies
├── setup.py            # Package setup
└── README.md
```

## Development

Run tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest --cov=src tests/
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project for any purpose.

## Acknowledgments

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [pytesseract](https://github.com/madmaze/pytesseract)
- [OpenCV](https://opencv.org/)
