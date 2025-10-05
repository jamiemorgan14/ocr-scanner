"""Command-line interface for OCR Scanner."""

import click
from pathlib import Path
from .scanner import OCRScanner
import sys


@click.command()
@click.argument('images', nargs=-1, type=click.Path(exists=True), required=True)
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--format', '-f', type=click.Choice(['text', 'json']), default='text',
              help='Output format (text or json)')
@click.option('--lang', '-l', default='eng', help='Tesseract language (default: eng)')
@click.option('--no-preprocess', is_flag=True, help='Disable image preprocessing')
@click.option('--verbose', '-v', is_flag=True, help='Show detailed output')
def main(images, output, format, lang, no_preprocess, verbose):
    """
    OCR Scanner - Extract text from images using Tesseract OCR.

    IMAGES: One or more image files to process
    """
    scanner = OCRScanner(lang=lang)
    preprocess = not no_preprocess

    # Process images
    if len(images) == 1:
        result = scanner.scan_image(images[0], preprocess=preprocess)
        results = [result]
    else:
        results = scanner.scan_batch(list(images), preprocess=preprocess)

    # Display or save results
    for i, result in enumerate(results):
        if verbose:
            click.echo(f"\n{'='*60}")
            click.echo(f"Image: {result['image_path']}")
            click.echo(f"{'='*60}")

        if result['success']:
            if verbose:
                click.echo(f"Status: ✓ Success")
                click.echo(f"Confidence: {result['confidence']}%")
                click.echo(f"Word count: {result['word_count']}")
                click.echo(f"\nExtracted Text:")
                click.echo(f"{'-'*60}")

            if not output:
                click.echo(result['text'])

            if verbose:
                click.echo(f"{'-'*60}\n")
        else:
            click.echo(f"✗ Error processing {result['image_path']}: {result['error']}", err=True)
            if not verbose:
                sys.exit(1)

    # Save to file if output specified
    if output:
        if len(results) == 1:
            # Single file output
            if format == 'json':
                scanner.export_result(results[0], output, format='json')
            else:
                scanner.export_result(results[0], output, format='txt')
            click.echo(f"✓ Results saved to {output}")
        else:
            # Multiple files - save each separately
            output_path = Path(output)
            for i, result in enumerate(results):
                if result['success']:
                    ext = '.json' if format == 'json' else '.txt'
                    file_path = output_path.parent / f"{output_path.stem}_{i}{ext}"
                    if format == 'json':
                        scanner.export_result(result, file_path, format='json')
                    else:
                        scanner.export_result(result, file_path, format='txt')
            click.echo(f"✓ Results saved to {output_path.parent}/")

    # Summary for multiple files
    if len(results) > 1 and verbose:
        successful = sum(1 for r in results if r['success'])
        click.echo(f"\nSummary: {successful}/{len(results)} images processed successfully")


if __name__ == '__main__':
    main()
