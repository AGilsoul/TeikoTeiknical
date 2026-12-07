# This file is used for text file IO

from pathlib import Path

def write_str_to_file(filename: str, str_to_write: str):
    """Writes a string to an output file in the out directory.

    Args:
        filename (str): Output file name.
        str_to_write (str): The string to write.
    """
    path = Path(f'out/{filename}')
    with open(path, 'w', encoding='utf-8') as file:
        file.write(str_to_write)
    return