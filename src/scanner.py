"""Core OCR scanning functionality."""

import cv2
import pytesseract
from PIL import Image
import numpy as np
from typing import Dict, List, Optional, Union
from pathlib import Path
import json


class OCRScanner:
    """Main OCR scanner class for extracting text from images."""

    def __init__(self, lang: str = 'eng', config: str = ''):
        """
        Initialize the OCR scanner.

        Args:
            lang: Tesseract language (default: 'eng')
            config: Additional Tesseract configuration string
        """
        self.lang = lang
        self.config = config

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR accuracy.

        Args:
            image: Input image as numpy array

        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Apply bilateral filter to reduce noise while keeping edges sharp
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)

        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            11,
            2
        )

        return thresh

    def scan_image(self, image_path: Union[str, Path], preprocess: bool = True) -> Dict:
        """
        Extract text from a single image.

        Args:
            image_path: Path to the image file
            preprocess: Whether to apply preprocessing (default: True)

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")

            # Preprocess if requested
            if preprocess:
                processed_image = self.preprocess_image(image)
            else:
                processed_image = image

            # Extract text and data
            text = pytesseract.image_to_string(
                processed_image,
                lang=self.lang,
                config=self.config
            )

            # Get detailed data with confidence scores
            data = pytesseract.image_to_data(
                processed_image,
                lang=self.lang,
                config=self.config,
                output_type=pytesseract.Output.DICT
            )

            # Calculate average confidence (excluding -1 values)
            confidences = [c for c in data['conf'] if c != -1]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0

            return {
                'success': True,
                'text': text.strip(),
                'confidence': round(avg_confidence, 2),
                'image_path': str(image_path),
                'word_count': len(text.split()),
                'detailed_data': data
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'image_path': str(image_path),
                'text': '',
                'confidence': 0
            }

    def scan_batch(self, image_paths: List[Union[str, Path]], preprocess: bool = True) -> List[Dict]:
        """
        Extract text from multiple images.

        Args:
            image_paths: List of paths to image files
            preprocess: Whether to apply preprocessing (default: True)

        Returns:
            List of dictionaries containing results for each image
        """
        results = []
        for path in image_paths:
            result = self.scan_image(path, preprocess=preprocess)
            results.append(result)
        return results

    def scan_region(self, image_path: Union[str, Path], region: tuple, preprocess: bool = True) -> Dict:
        """
        Extract text from a specific region of an image.

        Args:
            image_path: Path to the image file
            region: Tuple of (x, y, width, height) defining the region
            preprocess: Whether to apply preprocessing (default: True)

        Returns:
            Dictionary containing extracted text and metadata
        """
        try:
            image = cv2.imread(str(image_path))
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")

            x, y, w, h = region
            cropped = image[y:y+h, x:x+w]

            # Save cropped image temporarily
            temp_path = Path(image_path).parent / f"temp_{Path(image_path).name}"
            cv2.imwrite(str(temp_path), cropped)

            # Scan the cropped image
            result = self.scan_image(temp_path, preprocess=preprocess)

            # Clean up
            temp_path.unlink()

            return result

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'image_path': str(image_path),
                'text': '',
                'confidence': 0
            }

    def export_result(self, result: Dict, output_path: Union[str, Path], format: str = 'txt'):
        """
        Export OCR result to a file.

        Args:
            result: Result dictionary from scan_image
            output_path: Path for the output file
            format: Output format ('txt' or 'json')
        """
        output_path = Path(output_path)

        if format == 'txt':
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(result['text'])
        elif format == 'json':
            # Remove detailed_data for cleaner JSON output
            export_data = {k: v for k, v in result.items() if k != 'detailed_data'}
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"Unsupported format: {format}")
