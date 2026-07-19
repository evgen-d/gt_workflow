# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
run_process_pdf.py - script that processes pdf files in a given folder_filepath.
It mines pdf, recognizes type, renames the file and places it into /processed folder_filepath in the provided directory.
"""

import argparse
import json
import os

from gt_process_manager.gt_order_table.gt_order_table_data_fetcher import create_excel_fetcher
from gt_process_manager.gt_pdf_processor.gt_pdf_processor import PDFProcessor


def prep_pdf_processor() -> PDFProcessor:
    # initializing tools for reading from the order file
    with open(os.path.abspath(os.path.join(os.path.dirname(__file__), '../user_config', 'gt_config.json')), 'r',
              encoding='utf-8') as fp:
        config = json.load(fp)

    onedrive_gt_order_filepath = config['onedrive']['one_drive_gt_order_table_filepath']
    local_gt_order_filepath = os.path.abspath(os.path.join(config['local']['local_gt_order_table_folder'], config['local']['local_gt_order_table_filename']))
    passwords = config['pdf']['passwords']

    order_info_fetcher = create_excel_fetcher(onedrive_gt_order_table_filepath=onedrive_gt_order_filepath,
                                              local_gt_order_table_filepath=local_gt_order_filepath, init_from_onedrive_copy=True)

    # starting doing actual work
    return PDFProcessor(order_info_fetcher, password_list=passwords)


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    script_name = "PDF processor"
    msg = "(=^･ω･^) " + script_name + " - a script that identifies, renames and process .pdf files"
    parser = argparse.ArgumentParser(prog=script_name, description=msg)
    parser.add_argument('input', help="Directory where to look for files")
    args = parser.parse_args()

    directory_path = args.input

    # setting up gt_pdf_processor
    pdf_processor = prep_pdf_processor()

    # starting doing actual work
    report = pdf_processor.process_pdf_list(directory_path=directory_path, output_directory_name='processed')

    # output
    print(report.__str__())
