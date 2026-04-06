import asyncio
import shutil
import logging
from pathlib import Path
import argparse

# Налаштовуємо логування
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)

# Семафор: обмежує кількість одночасних задач (наприклад 100)
semaphore = asyncio.Semaphore(100)

async def copy_file(file_path: Path, output_dir: Path):
    """Копіює файл до теки за розширенням"""
    async with semaphore:
        try:
            ext = file_path.suffix[1:] if file_path.suffix else "no_extension"
            target_folder = output_dir / ext
            target_folder.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, target_folder / file_path.name)
            logging.info(f"Copied: {file_path} -> {target_folder}")
        except Exception as e:
            logging.error(f"Error copying {file_path}: {e}")

async def read_folder(source_dir: Path, output_dir: Path):
    """Рекурсивно читає папки та створює асинхронні задачі копіювання"""
    tasks = []
    for file_path in source_dir.rglob('*'):
        if file_path.is_file():
            # Створюємо задачу через create_task (рекомендовано)
            tasks.append(asyncio.create_task(copy_file(file_path, output_dir)))

    await asyncio.gather(*tasks)  # Виконуємо усі задачі одночасно
    logging.info("✅ Готово!")

def main():
    parser = argparse.ArgumentParser(description="Async file sorter by extension")
    parser.add_argument("source", help="Вихідна папка")
    parser.add_argument("output", help="Папка призначення")
    args = parser.parse_args()

    source_dir = Path(args.source)
    output_dir = Path(args.output)

    if not source_dir.exists():
        logging.error("❌ Вихідна папка не існує!")
        return

    asyncio.run(read_folder(source_dir, output_dir))

if __name__ == "__main__":
    main()