from pathlib import Path

from src.encoding.config_reader import read_config
from src.recover.metadata1_remover import Metadata1Remover
from src.recover.remove_padding import PaddingRemover
from src.recover.rs_decode import RSDecoder

if __name__ == "__main__":
    input_file = Path(input("file to decode:"))

    configs = read_config("configs/configs.yaml")

    padding_remover = PaddingRemover(configs, input_file)
    removed_padding_path, file_without_padding = padding_remover.run()

    decoder = RSDecoder(
        configs,
        file_without_padding,
    )
    decoded_file_path = decoder.run()

    metadata1_remover = Metadata1Remover(decoded_file_path)
    metadata1_remover.run()
