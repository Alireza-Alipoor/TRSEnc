import mmap
import os
from pathlib import Path

from src.logging.logger import get_logger

logger = get_logger(__name__)


class PaddingRemover:
    def __init__(self, configs: dict, file_path: Path):
        self.file_path = file_path
        self.padding_size = configs["decoding"]["padding_size"]
        self.original_file_size = configs["decoding"]["original_size"]

    def remove_padding(self):
        """
        Removes the prepended padding and any appended junk data.
        Saves the padding to a separate file and overwrites the original
        file with the cleaned original content.
        """
        temp_path = None
        try:
            total_size = os.path.getsize(self.file_path)
            logger.info(
                f"Total file size: {total_size / (1024**3):.2f} GB. "
                f"Removing first {self.padding_size / (1024**3):.2f} GB of padding. "
                f"Expected original content size: {self.original_file_size / (1024**3):.2f} GB."
            )

            # Ensure the file is large enough to contain both padding and the original data
            if total_size < self.padding_size + self.original_file_size:
                raise ValueError(
                    f"File is too small: {total_size} bytes, but need at least "
                    f"{self.padding_size + self.original_file_size} bytes."
                )

            # Paths for temporary and output files
            temp_path = self.file_path.with_suffix(".tmp")
            removed_padding_path = self.file_path.with_suffix(".removed_padding")

            # 1. Save the padding prefix
            with open(removed_padding_path, "wb") as padding_file:
                with open(self.file_path, "rb") as original_file:
                    padding_file.write(original_file.read(self.padding_size))
            logger.info(f"Saved padding to: {removed_padding_path}")

            # 2. Extract the original content (skip padding, take exactly original_file_size bytes)
            with open(temp_path, "wb") as temp_file:
                temp_file.truncate(self.original_file_size)  # pre-allocate

            with (
                open(self.file_path, "rb") as original_file,
                open(temp_path, "r+b") as temp_file,
            ):
                with mmap.mmap(
                    original_file.fileno(), 0, access=mmap.ACCESS_READ
                ) as original_mmap:
                    with mmap.mmap(
                        temp_file.fileno(), 0, access=mmap.ACCESS_WRITE
                    ) as temp_mmap:
                        # Copy exactly original_file_size bytes starting after padding
                        start = self.padding_size
                        end = start + self.original_file_size
                        temp_mmap[:] = original_mmap[start:end]

            # 3. Replace original file with cleaned content
            os.replace(temp_path, self.file_path)
            logger.info(
                f"Successfully cleaned file. New size: {self.file_path.stat().st_size / (1024**3):.2f} GB"
            )

            return removed_padding_path, self.file_path

        except Exception as e:
            logger.error(f"Error removing padding from file {self.file_path}: {str(e)}")
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise

    def run(self):
        """Run the padding removal process and save the removed padding."""
        return self.remove_padding()
