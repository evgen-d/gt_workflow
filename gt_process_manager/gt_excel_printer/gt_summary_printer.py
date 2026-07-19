# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2023
"""
gt_summary_printer.py - this file contains SummaryPrinter class that makes "Summary" type of table
"""

from abc import ABC
from os import path as path

import pandas as pd
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

from gt_process_manager.gt_basic.gt_order import GtOrder
from gt_process_manager.gt_excel_printer.excel_prettify import ExcelPrettifier
from gt_process_manager.gt_excel_printer.gt_doc_to_print_list import GtDocsToPrintList


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class SummaryPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class SummaryPrinter(ABC):
    _DEFAULT_TEXT_HEIGHT = 16

    def __init__(self):
        pass

    @staticmethod
    def make_order_df(docs: GtDocsToPrintList) -> pd.DataFrame:
        order_list: list[dict] = list()
        for doc in docs.document_list:
            order: GtOrder = doc.base_order

            model_qty_str = ""
            product_list = list()
            for item in order.item_list:
                model_qty_str += f"{item.model} \\ {str(item.quantity_pcs)}\n"
                product_list.append(item.name)
            product_str = "\n".join(list(set(product_list)))

            model_qty_str = model_qty_str.rstrip()
            product_str = product_str.rstrip()

            try:
                difference_str = order.pi_delivery_date - order.ci_delivery_date if order.ci_delivery_date is not None else None
            except TypeError as e:
                raise TypeError(
                    f"{e} for order {order.gt_order_id}: '{order.pi_delivery_date}' and '{order.ci_delivery_date}'")

            new_order = {
                'SUPPLIER': order.supplier_name,
                'SUPPLIER ORDER #': order.supplier_order_id,
                'GTG ORDER #': order.gt_order_id,
                'CLIENT ORDER #': order.client_order_id,
                'PRODUCT': product_str,
                'MODEL+QTY': model_qty_str,
                'TOTAL': order.return_total_price(),
                'CURRENCY': order.currency,
                'STATUS': None,
                'PI DATE': order.pi_date,
                'ETC': order.pi_delivery_date,  # Fixme
                'INSPECTIONS DATE': order.ci_delivery_date,  # Fixme
                'DIFFERENCE': difference_str,
                'IS OVERDUE?': None,
                'AGENT': None,
                'LOADING DATE': None,
                'SHIPMENT DOCS': None,
                'ED': None,
                'TELEX': None,
                'PAYMENTS DUE': None,
                'COMMENT #1': None,
                'COMMENT #2': None
            }

            order_list.append(new_order)

        order_df = pd.DataFrame(order_list)
        return order_df

    def print_summary_table(self, docs: GtDocsToPrintList, output_folder: str) -> [str]:
        ret_msg = "No orders were printed"
        output_excel_filepath = path.abspath(path.join(output_folder, 'summary.xlsx'))

        order_df = self.make_order_df(docs=docs)

        # Create an empty openpyxl Workbook. We will populate it by iteratively adding the dataframe's rows.
        wb = Workbook()
        ws = wb.active  # to get the actual Worksheet object

        # dataframe_to_rows allows to iterate over a dataframe with an interface
        # compatible with openpyxl. Each df row will be added to the worksheet.
        for r in dataframe_to_rows(order_df, index=False, header=True):
            ws.append(r)

        # format and prettify
        prettifier = ExcelPrettifier()
        wb = prettifier.prepare_prettified_xlsx(workbook=wb, header_row_index=1)

        # export the workbook as an excel file.
        wb.save(output_excel_filepath)

        ret_msg = f"Printed {len(order_df)} orders into '{output_excel_filepath}'"

        return ret_msg


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
