import ast
import json
from pathlib import Path

from src.logging.logger import get_logger

logger = get_logger(__name__)


class DelimiterAdder:
    def __init__(self, config: dict, file_path: Path):
        """Initialize the Metadata2Adder with configuration and file path."""
        self.config = config
        self.file_path = Path(file_path)

        if not self.file_path.exists():
            raise FileNotFoundError(f"{self.file_path} does not exist")

        self.delimiter = self._parse_delimiter(self.config.get("delimiter", b""))

        self.encoded_suffix = self.config.get("encoded_file_suffix", "")

    def _parse_delimiter(self, value):
        """Parse the delimiter value for metadata."""
        if isinstance(value, (bytes, bytearray)):
            return bytes(value)

        if isinstance(value, str):
            text = value.strip()
            try:
                parsed = ast.literal_eval(text)
                if isinstance(parsed, (bytes, bytearray)):
                    return bytes(parsed)
            except Exception:
                pass
            return text.encode("utf-8")

        raise TypeError(f"Unsupported delimiter type: {type(value)}")

    def add_delimiter(self):
        logger.info(f"Appending delimiter to {self.file_path}")

        try:
            # Open the file in append mode and write the delimiter
            with open(self.file_path, "ab") as f:
                f.write(self.delimiter)
                logger.info(f"Successfully appended delimiter to {self.file_path}")
        except IOError as e:
            logger.error(f"Failed to append delimiter to {self.file_path}: {e}")
            raise

        return self.file_path

    def _ensure_encoded_suffix(self):
        """Ensure the file has the correct encoded suffix."""
        if self.encoded_suffix and str(self.file_path).endswith(self.encoded_suffix):
            return self.file_path

        if not self.encoded_suffix:
            return self.file_path

        new_path = self.file_path.with_name(self.file_path.name + self.encoded_suffix)
        self.file_path.rename(new_path)
        self.file_path = new_path
        return new_path

    def run(self):
        """Run the process of appending delimiter and ensuring the suffix."""
        self.add_delimiter()
        final_path = self._ensure_encoded_suffix()
        return final_path
