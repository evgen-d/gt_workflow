# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
doc_manager.py - script that makes commercial documents
"""

import argparse
from os import path

from gt_process_manager.gt_excel_printer.gt_doc_to_print_list import GtDocsToPrintList
from gt_process_manager.gt_excel_printer.gt_summary_printer import SummaryPrinter

__version__ = "1.2"

# ▌│█║▌║▌║▌│█║▌║▌║ MAIN ║▌║▌║█│▌║▌║▌║█│▌
if __name__ == "__main__":
    msg = "(=^･ω･^) orders2summary - a script that makes summary table from orders table"
    parser = argparse.ArgumentParser(prog="orders2summary", description=msg, epilog="please enjoy ฅ^•ﻌ•^ฅ")
    args = parser.parse_args()

    doc_list = GtDocsToPrintList()
    doc_list.read_company_registry_from_json()
    path_to_input_xlsx_file = path.abspath(path.join(path.dirname(__file__), "../input", "orders.xlsx"))
    path_to_output_folder = path.abspath(path.join(path.dirname(__file__), "../output"))
    doc_list.get_orders_from_file(path_to_input_xlsx_file, ignore_missing_registry_info=True)

    # --------------------------------------------
    summary_printer = SummaryPrinter()
    ret_msg = summary_printer.print_summary_table(docs=doc_list, output_folder=path_to_output_folder)

    print(f"{ret_msg}\nAll done!")
