# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_folder_lint.py - script that checks correctness of order subfolders
"""

import argparse
import json
from os import path

from gt_process_manager.gt_files.gt_file_manager import check_order_folder


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "PDF processor"
    msg = "(=^･ω･^) " + script_name + " - a script that checks folder names"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)

    with open(path.abspath(path.join(path.dirname(__file__), '../config', 'gt_config.json')), 'r', encoding='utf-8') as fp:
        config = json.load(fp)
    client_folder_filepath = config['onedrive']['one_drive_order_folder']
    # client_folder_filepath = 'E:\\Python Projects\\gt_workflow\\gt_process_manager\\gt_files\\tests\\test_client_folder'
    ret_text = check_order_folder(target_root_folder=client_folder_filepath)

    with open('../utils/folder_check.txt', 'w', encoding='utf-8') as fb:
        fb.write(ret_text)

