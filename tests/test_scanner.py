"""Unit tests for OCR Scanner."""

import pytest
import numpy as np
import cv2
from pathlib import Path
from src.scanner import OCRScanner
import tempfile
import json


@pytest.fixture
def scanner():
    """Create a scanner instance for testing."""
    return OCRScanner()


@pytest.fixture
def sample_image():
    """Create a simple test image with text."""
    # Create a white image
    img = np.ones((200, 400, 3), dtype=np.uint8) * 255

    # Add some text
    text = "Test OCR"
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(img, text, (50, 100), font, 2, (0, 0, 0), 3)

    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        cv2.imwrite(tmp.name, img)
        yield tmp.name

    # Cleanup
    Path(tmp.name).unlink()


class TestOCRScanner:
    """Test cases for OCRScanner class."""

    def test_scanner_initialization(self):
        """Test scanner initializes correctly."""
        scanner = OCRScanner(lang='eng')
        assert scanner.lang == 'eng'
        assert scanner.config == ''

    def test_scanner_with_config(self):
        """Test scanner with custom config."""
        config = '--psm 6'
        scanner = OCRScanner(config=config)
        assert scanner.config == config

    def test_preprocess_image(self, scanner):
        """Test image preprocessing."""
        # Create a simple grayscale image
        img = np.ones((100, 100), dtype=np.uint8) * 128

        processed = scanner.preprocess_image(img)

        assert processed is not None
        assert processed.shape == img.shape
        assert processed.dtype == np.uint8

    def test_preprocess_color_image(self, scanner):
        """Test preprocessing of color images."""
        # Create a color image
        img = np.ones((100, 100, 3), dtype=np.uint8) * 128

        processed = scanner.preprocess_image(img)

        assert processed is not None
        assert len(processed.shape) == 2  # Should be grayscale

    def test_scan_image_success(self, scanner, sample_image):
        """Test successful image scanning."""
        result = scanner.scan_image(sample_image)

        assert result['success'] is True
        assert 'text' in result
        assert 'confidence' in result
        assert result['image_path'] == sample_image
        assert isinstance(result['confidence'], (int, float))

    def test_scan_image_invalid_path(self, scanner):
        """Test scanning with invalid image path."""
        result = scanner.scan_image('nonexistent_image.png')

        assert result['success'] is False
        assert 'error' in result
        assert result['text'] == ''
        assert result['confidence'] == 0

    def test_scan_without_preprocessing(self, scanner, sample_image):
        """Test scanning without preprocessing."""
        result = scanner.scan_image(sample_image, preprocess=False)

        assert result['success'] is True
        assert 'text' in result

    def test_scan_batch(self, scanner, sample_image):
        """Test batch scanning."""
        # Create multiple test images
        images = [sample_image, sample_image]

        results = scanner.scan_batch(images)

        assert len(results) == 2
        assert all(r['success'] for r in results)

    def test_scan_batch_mixed_results(self, scanner, sample_image):
        """Test batch scanning with valid and invalid images."""
        images = [sample_image, 'nonexistent.png']

        results = scanner.scan_batch(images)

        assert len(results) == 2
        assert results[0]['success'] is True
        assert results[1]['success'] is False

    def test_export_text(self, scanner, sample_image):
        """Test exporting results as text."""
        result = scanner.scan_image(sample_image)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp:
            output_path = tmp.name

        try:
            scanner.export_result(result, output_path, format='txt')

            assert Path(output_path).exists()

            with open(output_path, 'r') as f:
                content = f.read()
                assert content == result['text']
        finally:
            Path(output_path).unlink()

    def test_export_json(self, scanner, sample_image):
        """Test exporting results as JSON."""
        result = scanner.scan_image(sample_image)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            output_path = tmp.name

        try:
            scanner.export_result(result, output_path, format='json')

            assert Path(output_path).exists()

            with open(output_path, 'r') as f:
                data = json.load(f)
                assert 'text' in data
                assert 'confidence' in data
                assert 'detailed_data' not in data  # Should be excluded
        finally:
            Path(output_path).unlink()

    def test_export_invalid_format(self, scanner, sample_image):
        """Test exporting with invalid format."""
        result = scanner.scan_image(sample_image)

        with pytest.raises(ValueError):
            scanner.export_result(result, 'output.txt', format='invalid')

    def test_result_structure(self, scanner, sample_image):
        """Test that result has expected structure."""
        result = scanner.scan_image(sample_image)

        expected_keys = ['success', 'text', 'confidence', 'image_path', 'word_count']
        for key in expected_keys:
            assert key in result

    def test_confidence_range(self, scanner, sample_image):
        """Test that confidence is within valid range."""
        result = scanner.scan_image(sample_image)

        if result['success']:
            assert 0 <= result['confidence'] <= 100

    def test_word_count(self, scanner, sample_image):
        """Test word count calculation."""
        result = scanner.scan_image(sample_image)

        if result['success'] and result['text']:
            expected_count = len(result['text'].split())
            assert result['word_count'] == expected_count
