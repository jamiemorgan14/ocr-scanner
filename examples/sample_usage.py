"""Example usage of the OCR Scanner."""

from src.scanner import OCRScanner
from pathlib import Path


def main():
    # Initialize the scanner
    scanner = OCRScanner(lang='eng')

    print("OCR Scanner - Example Usage\n")
    print("=" * 60)

    # Example 1: Single image processing
    print("\nExample 1: Processing a single image")
    print("-" * 60)

    # Replace with your actual image path
    image_path = "path/to/your/image.png"

    if Path(image_path).exists():
        result = scanner.scan_image(image_path)

        if result['success']:
            print(f"Image: {result['image_path']}")
            print(f"Confidence: {result['confidence']}%")
            print(f"Word count: {result['word_count']}")
            print(f"\nExtracted text:")
            print(result['text'])
        else:
            print(f"Error: {result['error']}")
    else:
        print(f"Image not found: {image_path}")

    # Example 2: Batch processing
    print("\n\nExample 2: Batch processing multiple images")
    print("-" * 60)

    image_paths = [
        "path/to/image1.png",
        "path/to/image2.jpg",
        "path/to/image3.png"
    ]

    # Filter to only existing images
    existing_images = [p for p in image_paths if Path(p).exists()]

    if existing_images:
        results = scanner.scan_batch(existing_images)

        for result in results:
            if result['success']:
                print(f"\n✓ {Path(result['image_path']).name}: {result['word_count']} words, "
                      f"{result['confidence']}% confidence")
            else:
                print(f"\n✗ {Path(result['image_path']).name}: {result['error']}")
    else:
        print("No images found for batch processing")

    # Example 3: Export results
    print("\n\nExample 3: Exporting results to files")
    print("-" * 60)

    if Path(image_path).exists():
        result = scanner.scan_image(image_path)

        if result['success']:
            # Export as text
            scanner.export_result(result, "output.txt", format='txt')
            print("✓ Text exported to output.txt")

            # Export as JSON
            scanner.export_result(result, "output.json", format='json')
            print("✓ JSON exported to output.json")

    # Example 4: Processing without preprocessing
    print("\n\nExample 4: Processing without preprocessing")
    print("-" * 60)

    if Path(image_path).exists():
        result_no_prep = scanner.scan_image(image_path, preprocess=False)
        result_with_prep = scanner.scan_image(image_path, preprocess=True)

        if result_no_prep['success'] and result_with_prep['success']:
            print(f"Without preprocessing: {result_no_prep['confidence']}% confidence")
            print(f"With preprocessing: {result_with_prep['confidence']}% confidence")

    # Example 5: Different languages
    print("\n\nExample 5: Using different languages")
    print("-" * 60)

    # For Spanish text (requires 'spa' language pack installed)
    spanish_scanner = OCRScanner(lang='spa')
    print("✓ Spanish scanner initialized")

    # For multiple languages
    multi_lang_scanner = OCRScanner(lang='eng+fra')
    print("✓ Multi-language scanner initialized (English + French)")

    print("\n" + "=" * 60)
    print("Examples completed!")


if __name__ == "__main__":
    main()
