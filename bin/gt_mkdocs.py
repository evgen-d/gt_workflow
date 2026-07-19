# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
doc_manager.py - script that makes commercial documents
"""

import argparse
from os import path

from gt_process_manager.gt_excel_printer.gt_doc_to_print_list import GtDocsToPrintList
from gt_process_manager.gt_excel_printer.gt_excel_printer import ExcelFilePrinter
from gt_process_manager.gt_excel_printer.gt_pdf_printer import PDFFilePrinter, ExcelReSaver

__version__ = "1.3"

# ▌│█║▌║▌║▌│█║▌║▌║ MAIN ║▌║▌║█│▌║▌║▌║█│▌
if __name__ == "__main__":
    msg = "(=^･ω･^) doc_manager - a script that does the real work"
    parser = argparse.ArgumentParser(prog="doc_manager", description=msg, epilog="please enjoy ฅ^•ﻌ•^ฅ")
    parser.add_argument('-cl', '--client_stamp', action='store_true',
                        help='if selected, it will stamp client docs and print it as pdf aswell')
    parser.add_argument('-ns', '--no_stamps', action='store_true',
                        help='if selected, there will be no stamps at all')
    parser.add_argument('-co', '--client_only', action='store_true',
                        help='if selected, it will make client docs only, regardless the info in the input file')
    parser.add_argument('-cn', '--chinese_docs', action='store_true',
                        help='if selected, will make PI, CI and PL using chinese names and chinese template')
    args = parser.parse_args()

    print_client_pdf = insert_i2b_buyer_stamp = args.client_stamp

    if args.no_stamps:
        insert_f2i_buyer_stamp = False
        insert_f2i_seller_stamp = False
        insert_i2b_buyer_stamp = False
        insert_i2b_seller_stamp = False
    else:
        insert_f2i_buyer_stamp = True
        insert_f2i_seller_stamp = True
        insert_i2b_seller_stamp = True

    if args.client_only:
        print_f2i_docs = False
        print_i2b_docs = True
    else:
        print_f2i_docs = print_i2b_docs = True

    if args.chinese_docs:
        print_f2i_docs = True
        print_i2b_docs = False

    doc_list = GtDocsToPrintList()
    doc_list.read_company_registry_from_json()
    path_to_input_xlsx_file = path.abspath(path.join(path.dirname(__file__), "../input", "orders.xlsx"))
    path_to_output_folder = path.abspath(path.join(path.dirname(__file__), "../output"))
    doc_list.get_orders_from_file(path_to_input_xlsx_file)

    # --------------------------------------------
    printer = ExcelFilePrinter()
    printed_documents_list = printer.print_documents(docs=doc_list, output_folder=path_to_output_folder,
                                                     print_f2i_docs=print_f2i_docs,
                                                     insert_f2i_buyer_stamp=insert_f2i_buyer_stamp,
                                                     insert_f2i_seller_stamp=insert_f2i_seller_stamp,
                                                     print_i2b_docs=print_i2b_docs,
                                                     insert_i2b_buyer_stamp=insert_i2b_buyer_stamp,
                                                     insert_i2b_seller_stamp=insert_i2b_seller_stamp,
                                                     cn_lang=args.chinese_docs)

    # --------------------------------------------
    if print_client_pdf:
        documents_to_make_pdf_for_list = [file for file in printed_documents_list]
    else:
        documents_to_make_pdf_for_list = [file for file in printed_documents_list if not file.endswith("_.xlsx")]
    pdf_printer = PDFFilePrinter()
    printed_pdf_documents_list = pdf_printer.print_documents(documents_to_make_pdf_for_list, "../../../output")

    # --------------------------------------------
    re_save_printer = ExcelReSaver()
    re_save_printer.re_save_documents(printed_documents_list, "../../../output")

    print("\nAll done!")
