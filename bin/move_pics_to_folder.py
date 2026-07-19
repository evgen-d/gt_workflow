# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
move_pics_to_folder.py - script that identifies and to specific folders
"""

import argparse
import json
from os import path

from gt_process_manager.gt_files.gt_file_manager import move_pictures
from gt_process_manager.gt_order_table.gt_order_table_data_fetcher import create_excel_fetcher

# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "Document Move Script"
    msg = "(=^･ω･^) " + script_name + " - a script that moves pictures to required folder"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)
    parser.add_argument('input', help="Directory where to look for pictures")
    args = parser.parse_args()

    directory_path = args.input

    with open(path.abspath(path.join(path.dirname(__file__), '../user_config', 'gt_config.json')), 'r',
              encoding='utf-8') as fp:
        config = json.load(fp)
    client_folder_filepath = config['onedrive']['one_drive_order_folder']
    suppliers_special_dict = config['supplier_special_folders']
    onedrive_gt_order_filepath = config['onedrive']['one_drive_gt_order_table_filepath']
    local_gt_order_filepath = path.abspath(path.join(config['local']['local_gt_order_table_folder'],
                                                     config['local']['local_gt_order_table_filename']))

    order_info_fetcher = create_excel_fetcher(onedrive_gt_order_table_filepath=onedrive_gt_order_filepath,
                                              local_gt_order_table_filepath=local_gt_order_filepath,
                                              init_from_onedrive_copy=True)

    move_pictures(input_folder=directory_path,
                  target_root_folder=client_folder_filepath,
                  suppliers_special_dict=suppliers_special_dict,
                  order_info_fetcher=order_info_fetcher)
