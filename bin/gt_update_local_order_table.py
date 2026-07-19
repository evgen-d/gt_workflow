# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_update_local_order_table.py - script that updates local gt_order_table from OneDrive copy.
"""

import argparse
import json
import os.path as path

from gt_process_manager.gt_order_table.gt_file_manager import GTFileManager

# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "Update Local Order Table Script"
    msg = "(=^･ω･^) " + script_name + " - a script makes copy of the GTG Orders.xlsx from Onedrive to provided directory"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)
    parser.add_argument('input', help="directory which pull order file into")
    args = parser.parse_args()

    directory_path = args.input

    with open(path.abspath(path.join(path.dirname(__file__), '../user_config', 'gt_config.json')), 'r',
              encoding='utf-8') as fp:
        config = json.load(fp)

    path_to_onedrive_order_file = config['onedrive']['one_drive_gt_order_table_filepath']
    destination_path = path.abspath(path.join(directory_path, config['local']['local_gt_order_table_filename']))

    table_manager = GTFileManager(remote_filepath=path_to_onedrive_order_file, local_filepath=destination_path)
    table_manager.get()
