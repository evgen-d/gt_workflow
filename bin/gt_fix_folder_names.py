# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_folder_lint.py - script that checks correctness of order subfolders
"""

import argparse
import csv

from os import path
from gt_process_manager.gt_files.gt_file_manager import rename_folders


def get_rename_dict():
    ret_dict = dict()
    replace_dict_path = path.abspath(path.join(path.dirname(__file__), '..\\config\\replace_dict.csv'))
    with open(replace_dict_path, 'r', encoding='utf-8') as fp:
        reader = csv.DictReader(fp)
        for row in reader:
            ret_dict[row['folder']] = row['rename_to']
    return ret_dict


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "PDF processor"
    msg = "(=^･ω･^) " + script_name + " - a script that fixes folder names"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)
    parser.add_argument('input', help="Directory where to look for files")
    args = parser.parse_args()

    print(f'Renaming folders in "{args.input}"')

    rename_dict = get_rename_dict()
    rename_folders(folder_path=args.input, rename_dict=rename_dict)
