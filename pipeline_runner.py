"""CLI wrapper so the TypeScript WhatsApp bot can invoke the pipeline."""
import sys
import asyncio
import pipeline

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python pipeline_runner.py <image_path> <category> <style> <product_name>")
        sys.exit(1)

    image_path = sys.argv[1]
    category   = sys.argv[2]
    style      = sys.argv[3]
    product_name = sys.argv[4]

    output_path = asyncio.run(
        pipeline.run(
            image_file_path=image_path,
            category=category,
            style=style,
            product_name=product_name,
        )
    )
    # Print ONLY the output path on stdout so the TS bot can capture it
    print(output_path)
