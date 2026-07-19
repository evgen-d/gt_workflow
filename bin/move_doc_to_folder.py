# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
move_doc_to_folder.py - script that identifies and copies files to the specific folder
"""

import argparse
import json
from os import path

from gt_process_manager.gt_files.gt_file_manager import move_files

# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "Document Move Script"
    msg = "(=^･ω･^) " + script_name + " - a script that moves documents to required folder"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)
    parser.add_argument('input', help="Directory where to look for files")
    args = parser.parse_args()

    directory_path = args.input

    with open(path.abspath(path.join(path.dirname(__file__), '../user_config', 'gt_config.json')), 'r',
              encoding='utf-8') as fp:
        config = json.load(fp)
    client_folder_filepath = config['onedrive']['one_drive_order_folder']
    suppliers_special_dict = config['supplier_special_folders']

    move_files(input_folder=directory_path, target_root_folder=client_folder_filepath, suppliers_special_dict=suppliers_special_dict)
