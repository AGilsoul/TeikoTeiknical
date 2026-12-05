# This file is used for text file IO

from pathlib import Path

def write_str_to_file(filename: str, str_to_write: str):
    """_summary_

    Args:
        filename (str): _description_
        str_to_write (str): _description_
    """
    path = Path(f'out/{filename}')
    with open(path, 'w', encoding='utf-8') as file:
        file.write(str_to_write)
    return