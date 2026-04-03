import asyncio
import shutil
import logging
from pathlib import Path
import argparse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)

async def copy_file(file_path: Path, output_dir: Path):
    try:
        ext = file_path.suffix[1:] if file_path.suffix else "no_extension"
        target_folder = output_dir / ext
        target_folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file_path, target_folder / file_path.name)
        logging.info(f"Copied: {file_path} -> {target_folder}")
    except Exception as e:
        logging.error(f"Error copying {file_path}: {e}")

async def read_folder(source_dir: Path, output_dir: Path):
    tasks = []
    for file_path in source_dir.rglob('*'):
        if file_path.is_file():
            tasks.append(copy_file(file_path, output_dir))
    await asyncio.gather(*tasks)

def main():
    parser = argparse.ArgumentParser(description="Async file sorter by extension")
    parser.add_argument("source", help="Вихідна папка")
    parser.add_argument("output", help="Папка призначення")
    args = parser.parse_args()

    source_dir = Path(args.source)
    output_dir = Path(args.output)

    if not source_dir.exists():
        logging.error("Source folder does not exist!")
        return

    asyncio.run(read_folder(source_dir, output_dir))
    logging.info("Готово!")

if __name__ == "__main__":
    main()