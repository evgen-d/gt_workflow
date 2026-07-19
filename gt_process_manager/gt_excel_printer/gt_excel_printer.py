# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_excel_printer.py - this file classes to print commercial documents as .xlsx files.
"""

import textwrap
from abc import ABC, abstractmethod
from collections import OrderedDict
from copy import copy
from os import path

import num2words
import openpyxl
from openpyxl.cell.cell import Cell as Cell
from openpyxl.drawing.image import Image
from openpyxl.worksheet.worksheet import Worksheet as Worksheet

from gt_process_manager.gt_basic.gt_order import GtItem, GtOrder
from gt_process_manager.gt_excel_printer.gt_doc_to_print_list import GtComDocumentToPrint, GtSubDocToPrint, \
    GtDocsToPrintList, GtComStatus


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class ExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class ExcelSheetPrinter(ABC):
    _DEFAULT_TEXT_HEIGHT = 16
    _LINE_TO_HEIGHT_FACTOR = 23

    def __init__(self, ws: Worksheet):
        self.worksheet = ws
        self._path_to_contract_text_cn = path.abspath(
            path.join(path.dirname(__file__), "../../data/contract_terms_cn.txt"))
        self._path_to_stamp_images_folder = path.abspath(path.join(path.dirname(__file__), "../../data/stamps"))

        with open(self._path_to_contract_text_cn, 'r', encoding='utf-8') as fb:
            self.standard_contract_text_cn = fb.read()

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @staticmethod
    def return_length_of_bank_info_with_spacing_between(seller_bank_info: dict, buyer_bank_info: dict) -> int:
        return len(seller_bank_info) + len(buyer_bank_info) + 1

    @staticmethod
    def make_price_in_words(price: float, currency: str) -> str:
        total_in_words = ''
        if currency == "USD":
            subcurrency_name = 'CENTS'
            total_in_words = num2words.num2words(price, to='currency', lang='en', separator=' +', currency='USD')
            total_in_words = total_in_words.replace(',', '').replace(' and', '').replace('+', 'and').replace(' and zero cents', '') + " only"
            total_in_words = total_in_words.replace('dollars', currency).replace('cents', subcurrency_name)
        elif currency == "CNY":
            subcurrency_1st_level_name = 'JIAO'
            subcurrency_2nd_level_name = 'FEN'
            parts = divmod(price, 1)
            int_part = parts[0]
            total_in_words = num2words.num2words(int_part, lang='en') + ' ' + currency
            float_part_numbers = str(price).split('.')[1]
            if float_part_numbers != '0':  # if float part is 0 - no need to do anything
                if float_part_numbers[0] != '0' or float_part_numbers[1] != '0':
                    total_in_words += f' and {num2words.num2words(int(float_part_numbers[0]), lang="en")} {subcurrency_1st_level_name}'
                try:
                    if float_part_numbers[1] != '0':
                        total_in_words += f' {num2words.num2words(int(float_part_numbers[1]), lang="en")} {subcurrency_2nd_level_name}'
                except IndexError:
                    pass  # means there are probably no [1] here (for price like '100.1'

            total_in_words += ' only'
        return total_in_words

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_order_static_content_dict(self, doc: GtSubDocToPrint, cn_lang: bool = False) -> dict:
        """
        Makes static lines that will be pasted into Excel Sheet.
        
        Args:
            doc:
            cn_lang:

        Returns:

        """
        total_amount_price = round(float(doc.base_order.return_total_price())/100, 2)
        order_static_content_dict = {
            "$seller_company_name": doc.side_who_sells.full_name.upper() if not cn_lang else doc.side_who_sells.full_name_cn.upper(),
            "$seller_company_info": doc.return_seller_company_info_line().upper(),
            # "$seller_company_name_cn": order.side_who_sells.full_name_cn.upper(),
            "$buyer_company_name": f"TO: {doc.side_who_buys.full_name.upper() if not cn_lang else doc.side_who_buys.full_name_cn.upper()}",
            "$buyer_address": f"ADD: {doc.side_who_buys.address_line.upper() if not cn_lang else doc.side_who_buys.address_line_cn.upper()}",
            "$preamble": doc.return_preamble(cn_lang=cn_lang).upper(),
            "$shipment_terms": f"SHIPMENT TERMS: {doc.base_order.shipment_terms.upper()}, CHINA",
            "$total_amount_pcs": doc.base_order.return_total_amount_pcs(),
            "$total_amount_price": total_amount_price,
            "$total_amount_words": self.make_price_in_words(price=total_amount_price, currency=doc.base_order.currency).upper(),
            "$unit_price_title": f"UNIT PRICE, {doc.base_order.currency.upper()}",
            "$total_price_title": f"TOTAL PRICE, {doc.base_order.currency.upper()}",
            "$total_value_title": f"TOTAL VALUE, {doc.base_order.currency.upper()}:"
        }
        return order_static_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @abstractmethod
    def expand_order_static_content_dict(self, order_static_content_dict: dict, order: GtSubDocToPrint) -> dict:
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @abstractmethod
    def insert_products(self, starting_cell: Cell, item_list: list):
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @abstractmethod
    def make_header_dict_i2b(self, order: GtSubDocToPrint) -> dict:
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @abstractmethod
    def make_header_dict_f2i(self, order: GtSubDocToPrint) -> dict:
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    # noinspection PyUnresolvedReferences,PyDunderSlots
    @staticmethod
    def copy_cell_style(dest_cell: Cell, source_cell: Cell):
        dest_cell.font = copy(source_cell.font)
        dest_cell.border = copy(source_cell.border)
        dest_cell.fill = copy(source_cell.fill)
        dest_cell.number_format = copy(source_cell.number_format)
        dest_cell.protection = copy(source_cell.protection)
        dest_cell.alignment = copy(source_cell.alignment)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def copy_row_style(self, dest_row_index: int, source_row_index: int):
        self.worksheet.row_dimensions[dest_row_index].height = self.worksheet.row_dimensions[source_row_index].height
        for dest_cell in self.worksheet[dest_row_index]:
            source_cell = self.worksheet.cell(row=source_row_index, column=dest_cell.column)
            self.copy_cell_style(dest_cell, source_cell)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_n_rows_of_same_style(self, start_row_index: int, amount_of_rows_to_insert: int):
        if amount_of_rows_to_insert > 1:
            self.worksheet.insert_rows(start_row_index + 1, amount_of_rows_to_insert - 1)
            for i in range(amount_of_rows_to_insert):
                self.copy_row_style(start_row_index + i, start_row_index)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def print_sheet(self, doc: GtSubDocToPrint,
                    header_type: str,
                    insert_buyer_stamp: bool = False,
                    insert_seller_stamp: bool = False,
                    cn_lang: bool = False):
        """
        Fills sheet with content.
        Two types of content insertion: "dynamic" and "static".
            "dynamic" uses formula to add one ore more lines, adding rows, merging cells
            "static" uses simple assigning cell.value to a value from order_content_dict
        """

        # anchor cells for dynamic content
        total_cells = []  # here we store cells with $total values - sheet can have several of them
        prod_starting_cell = None
        header_starting_cell = None
        contract_terms_cell = None
        bank_info_starting_cell = None
        buyer_stamp_cell = None
        seller_stamp_cell = None

        # filling order content_dict with data from the order
        order_static_content_dict = self.make_order_static_content_dict(doc, cn_lang=cn_lang)
        order_static_content_dict = self.expand_order_static_content_dict(order_static_content_dict, doc)

        # searching for anchor cells
        for row in self.worksheet.iter_rows():
            for cell in row:
                if cell.value:
                    if isinstance(cell.value, str):
                        if cell.value.startswith('$'):
                            if cell.value == "$prod_start_position":
                                prod_starting_cell = cell
                            if cell.value == "$header_start_position":
                                header_starting_cell = cell
                            if cell.value == "$total":
                                total_cells.append(cell)
                            if cell.value == "$cont_terms":
                                contract_terms_cell = cell
                            if cell.value == "$bank_info_start_position":
                                bank_info_starting_cell = cell
                            if cell.value == "$buyer_stamp":
                                buyer_stamp_cell = cell
                            if cell.value == "$seller_stamp":
                                seller_stamp_cell = cell
                            if cell.value in order_static_content_dict.keys():
                                # filling anchor cells with static data
                                cell.value = order_static_content_dict[cell.value]

        # filling anchor cells with dynamic data
        # header
        if prod_starting_cell:
            self.insert_n_rows_of_same_style(prod_starting_cell.row, len(doc.base_order.item_list))
            self.insert_products(prod_starting_cell, doc.base_order.item_list)
        if header_starting_cell:
            self.insert_header(header_starting_cell, doc, header_type=header_type)
        # inserting formulas for $total cells
        if len(total_cells) > 0:
            for cell_ in total_cells:
                self.insert_total_formula_for_range_above(cell_, len(doc.base_order.item_list))
        # inserting contract terms (with merging cells)
        if contract_terms_cell:
            self.insert_cont_terms(contract_terms_cell, doc.base_order.contract_terms, cn_lang=cn_lang)
        # inserting bank info (dynamic length)
        if bank_info_starting_cell:
            self.make_space_and_insert_bank_info_for_buyer_and_seller(bank_info_starting_cell, doc)
        # inserting buyer stamp
        if buyer_stamp_cell:
            if insert_buyer_stamp:
                buyer_stamp_cell.value = None
                buyer_stamp_cell = self.worksheet.cell(buyer_stamp_cell.row, buyer_stamp_cell.column)
                self.insert_stamp(buyer_stamp_cell, doc.side_who_buys.short_title)
            buyer_stamp_cell.value = None
        # inserting seller stamp
        if seller_stamp_cell:
            if insert_seller_stamp:
                seller_stamp_cell.value = None
                seller_stamp_cell = self.worksheet.cell(seller_stamp_cell.row, seller_stamp_cell.column)
                self.insert_stamp(seller_stamp_cell, doc.side_who_sells.short_title)
            seller_stamp_cell.value = None

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_header(self, starting_cell: Cell, order: GtSubDocToPrint, header_type: str):
        if header_type == "f2i":
            header_content_dict = self.make_header_dict_f2i(order)
        elif header_type == "i2b":
            header_content_dict = self.make_header_dict_i2b(order)
        else:
            raise
        cell_offset = 0
        for key, value in header_content_dict.items():
            self.worksheet.cell(column=starting_cell.column, row=starting_cell.row + cell_offset).value = key
            self.worksheet.cell(column=starting_cell.column + 1, row=starting_cell.row + cell_offset).value = value
            cell_offset += 1

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_total_formula_for_range_above(self, starting_cell: Cell, range_above: int):
        col_letter = openpyxl.utils.cell.get_column_letter(starting_cell.column)
        starting_cell.number_format = self.worksheet.cell(column=starting_cell.column, row=starting_cell.row-range_above).number_format
        starting_cell.value = f"=SUM({col_letter}{starting_cell.row - range_above}:{col_letter}{starting_cell.row - 1})"

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_cont_terms(self, starting_cell: Cell, terms: str, cn_lang: bool = False):
        # adding big PROSTYNYA of text for cn version
        if cn_lang:
            starting_cell.value = terms + '\n' + self.standard_contract_text_cn
        else:
            starting_cell.value = terms

        starting_cell.alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top", horizontal="left")
        self.worksheet.merge_cells(start_row=starting_cell.row, start_column=starting_cell.column,
                                   end_row=starting_cell.row + 2, end_column=starting_cell.column + 5)

        lines_in_contract_text = starting_cell.value.count('\n')
        self.worksheet.row_dimensions[starting_cell.row].height = self._LINE_TO_HEIGHT_FACTOR * lines_in_contract_text

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_bank_info(self, starting_cell: Cell, bank_info_lines: list):
        cell_offset = 0
        for line in bank_info_lines:
            self.worksheet.cell(column=starting_cell.column, row=starting_cell.row + cell_offset).value = line.upper()
            cell_offset += 1

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_bank_info_for_buyer_and_seller(self, starting_cell: Cell, seller_bank_info: list, buyer_bank_info: list):
        bank_info_spacing = 1  # space between bank info blocks

        seller_nak_info_title_cell = starting_cell
        seller_nak_info_title_cell.value = "THE SELLER BANK'S INFO:"
        seller_bank_info_starting_cell = self.worksheet.cell(starting_cell.row, starting_cell.column + 2)
        self.insert_bank_info(seller_bank_info_starting_cell, seller_bank_info)
        self.worksheet.merge_cells(f"{openpyxl.utils.cell.get_column_letter(starting_cell.column)}{starting_cell.row}:"
                                   f"{openpyxl.utils.cell.get_column_letter(starting_cell.column+1)}{starting_cell.row + len(seller_bank_info)-1}")

        buyer_bank_info_title_cell = self.worksheet.cell(starting_cell.row + len(seller_bank_info) + bank_info_spacing, starting_cell.column)
        buyer_bank_info_title_cell.value = "THE BUYER BANK'S INFO:"
        seller_bank_info_starting_cell = self.worksheet.cell(starting_cell.row + len(seller_bank_info) + bank_info_spacing, starting_cell.column + 2)
        self.insert_bank_info(seller_bank_info_starting_cell, buyer_bank_info)
        self.worksheet.merge_cells(f"{openpyxl.utils.cell.get_column_letter(starting_cell.column)}{starting_cell.row + len(seller_bank_info) + bank_info_spacing}:"
                                   f"{openpyxl.utils.cell.get_column_letter(starting_cell.column+1)}{starting_cell.row + len(seller_bank_info) + bank_info_spacing + len(buyer_bank_info)-1}")

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_space_and_insert_bank_info_for_buyer_and_seller(self, starting_cell: Cell, doc: GtSubDocToPrint):
        seller_bank_info = []
        buyer_bank_info = []
        if doc.base_order.currency == "USD":
            if doc.side_who_sells.bank_info_usd:
                seller_bank_info = doc.side_who_sells.bank_info_usd
            else:
                raise KeyError(f"Company '{doc.side_who_sells.short_title}' has no USD account")
            if doc.side_who_buys.bank_info_usd:
                buyer_bank_info = doc.side_who_buys.bank_info_usd
            else:
                raise KeyError(f"Company '{doc.side_who_buys.short_title}' has no USD account")
        elif doc.base_order.currency == "CNY":
            if doc.side_who_sells.bank_info_cny:
                seller_bank_info = doc.side_who_sells.bank_info_cny
            else:
                raise KeyError(f"Company '{doc.side_who_sells.short_title}' has no CNY account")
            if doc.side_who_buys.bank_info_cny:
                buyer_bank_info = doc.side_who_buys.bank_info_cny
            else:
                raise KeyError(f"Company '{doc.side_who_buys.short_title}' has no CNY account")

        self.insert_n_rows_of_same_style(starting_cell.row, self.return_length_of_bank_info_with_spacing_between(seller_bank_info, buyer_bank_info))
        self.insert_bank_info_for_buyer_and_seller(starting_cell, seller_bank_info, buyer_bank_info)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_stamp(self, starting_cell: Cell, company_id: str):
        starting_cell.value = None
        image_file_path = path.abspath(path.join(__file__, self._path_to_stamp_images_folder, f"{company_id}.png"))
        stamp_image = Image(image_file_path)
        self.worksheet.add_image(stamp_image, f"{openpyxl.utils.cell.get_column_letter(starting_cell.column)}{starting_cell.row}")

    def calculate_row_height_offset(self, column_width: float, text: str) -> float:
        # we assume that 1 symbol equals 1 unit of width, i.e 21 width line can fit 21 symbols without warp
        # let's calculate how many newlines will excel append
        wrapper = textwrap.TextWrapper(width=int(column_width)-1)
        word_list = wrapper.wrap(text=text)
        lines = len(word_list)
        return lines * self._DEFAULT_TEXT_HEIGHT


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class PiScCIExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class PiScCiExcelSheetPrinter(ExcelSheetPrinter, ABC):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    # # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_products(self, starting_cell: Cell, item_list: list):
        # getting start position
        start_row_index = starting_cell.row
        default_row_height = self.worksheet.row_dimensions[start_row_index].height
        name_col_width = self.worksheet.column_dimensions[openpyxl.utils.cell.get_column_letter(5)].width

        product: GtItem
        for index, product in enumerate(item_list):
            self.worksheet.row_dimensions[start_row_index+index].height = default_row_height + self.calculate_row_height_offset(name_col_width, product.name)
            self.worksheet.cell(column=1, row=start_row_index + index).value = index + 1
            self.worksheet.cell(column=2, row=start_row_index + index).value = product.hs_code
            self.worksheet.cell(column=3, row=start_row_index + index).value = product.article
            self.worksheet.cell(column=4, row=start_row_index + index).value = product.trademark
            self.worksheet.cell(column=5, row=start_row_index + index).value = product.name
            self.worksheet.cell(column=6, row=start_row_index + index).value = product.model
            self.worksheet.cell(column=7, row=start_row_index + index).value = product.quantity_pcs
            self.worksheet.cell(column=8, row=start_row_index + index).value = round(float(product.item_price)/100, 2)
            self.worksheet.cell(column=9, row=start_row_index + index).value = round(float(product.item_total_price)/100, 2)

    # # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @abstractmethod
    def make_header_dict_i2b(self, order: GtSubDocToPrint) -> dict:
        pass

    @abstractmethod
    def make_header_dict_f2i(self, order: GtSubDocToPrint) -> dict:
        pass


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class PiExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class PiExcelSheetPrinter(PiScCiExcelSheetPrinter):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_i2b(self, doc: GtSubDocToPrint) -> dict:
        header_content_dict = OrderedDict([
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.gt_order_id),
            ("CONTRACT DATE", doc.base_order.contract_date),
            ("CONTRACT NUMBER", doc.base_order.contract_number),
        ])
        if doc.base_order.client_order_id:
            header_content_dict["S&V ORDER NUMBER"] = doc.base_order.client_order_id
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_f2i(self, doc: GtSubDocToPrint) -> dict:
        header_content_dict = OrderedDict([
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.pi_number),
            ("GTG ORDER NUMBER", doc.base_order.gt_order_id),
        ])
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def expand_order_static_content_dict(self, order_static_content_dict: dict, doc: GtSubDocToPrint) -> dict:
        order_static_content_dict["$doc_name"] = "PROFORMA INVOICE"
        order_static_content_dict["$delivery_date"] = doc.base_order.pi_delivery_date
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class CiExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class CiExcelSheetPrinter(PiScCiExcelSheetPrinter):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_i2b(self, doc: GtSubDocToPrint) -> dict:
        header_content_dict = OrderedDict([
            ("C/I DATE", doc.base_order.ci_date.strftime("%d %B %Y")),
            ("C/I NUMBER", doc.base_order.gt_order_id),
            ("CONTRACT DATE", doc.base_order.contract_date),
            ("CONTRACT NUMBER", doc.base_order.contract_number),
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.gt_order_id),
        ])
        if doc.base_order.client_order_id:
            header_content_dict["S&V ORDER NUMBER"] = doc.base_order.client_order_id
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_f2i(self, doc: GtSubDocToPrint) -> dict:
        header_content_dict = OrderedDict([
            ("C/I DATE", doc.base_order.ci_date.strftime("%d %B %Y")),
            ("C/I NUMBER", doc.base_order.ci_number),
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.pi_number),
            ("GTG ORDER NUMBER", doc.base_order.gt_order_id),
        ])
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def expand_order_static_content_dict(self, order_static_content_dict: dict, doc: GtSubDocToPrint) -> dict:
        order_static_content_dict["$doc_name"] = "COMMERCIAL INVOICE"
        order_static_content_dict["$delivery_date"] = doc.base_order.ci_delivery_date
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class BasicScExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class BasicScExcelSheetPrinter(PiScCiExcelSheetPrinter, ABC):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_i2b(self, doc: GtSubDocToPrint) -> dict:
        sc_date = doc.base_order.ci_date.strftime("%d %B %Y") if doc.base_order.ci_date is not None else doc.base_order.pi_date.strftime("%d %B %Y")
        header_content_dict = OrderedDict([
            ("S/C DATE", sc_date),
            ("S/C NUMBER", doc.base_order.gt_order_id),
            ("CONTRACT DATE", doc.base_order.contract_date),
            ("CONTRACT NUMBER", doc.base_order.contract_number),
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.gt_order_id),
        ])
        if doc.base_order.client_order_id:
            header_content_dict["S&V ORDER NUMBER"] = doc.base_order.client_order_id
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_f2i(self, doc: GtSubDocToPrint) -> dict:
        sc_date = doc.base_order.ci_date.strftime("%d %B %Y") if doc.base_order.ci_date is not None else doc.base_order.pi_date.strftime("%d %B %Y")
        sc_number = doc.base_order.ci_number if doc.base_order.ci_number is not None else doc.base_order.pi_number
        header_content_dict = OrderedDict([
            ("S/C DATE", sc_date),
            ("S/C NUMBER", sc_number),
            ("P/I DATE", doc.base_order.pi_date.strftime("%d %B %Y")),
            ("P/I NUMBER", doc.base_order.pi_number),
            ("GTG ORDER NUMBER", doc.base_order.gt_order_id),
        ])
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def expand_order_static_content_dict(self, order_static_content_dict: dict, doc: GtSubDocToPrint) -> dict:
        order_static_content_dict["$doc_name"] = "SALES CONFIRMATION"
        order_static_content_dict["$delivery_date"] = doc.base_order.ci_delivery_date if doc.base_order.ci_delivery_date is not None else doc.base_order.pi_delivery_date
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class SConfirmExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class SConfirmExcelSheetPrinter(BasicScExcelSheetPrinter):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    def expand_order_static_content_dict(self, order_static_content_dict: dict, doc: GtSubDocToPrint) -> dict:
        order_static_content_dict["$doc_name"] = "SALES CONFIRMATION"
        order_static_content_dict["$delivery_date"] = doc.base_order.ci_delivery_date if doc.base_order.ci_delivery_date is not None else doc.base_order.pi_delivery_date
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class SContractExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class SContractExcelSheetPrinter(BasicScExcelSheetPrinter):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    def expand_order_static_content_dict(self, order_static_content_dict: dict, doc: GtSubDocToPrint) -> dict:
        order_static_content_dict["$doc_name"] = "SALES CONTRACT"
        order_static_content_dict["$delivery_date"] = doc.base_order.ci_delivery_date if doc.base_order.ci_delivery_date is not None else doc.base_order.pi_delivery_date
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class PlExcelSheetPrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class PlExcelSheetPrinter(ExcelSheetPrinter):
    def __init__(self, ws: Worksheet):
        super().__init__(ws)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def insert_products(self, starting_cell: Cell, item_list: list):
        # getting start position
        start_row_index = starting_cell.row
        default_row_height = self.worksheet.row_dimensions[start_row_index].height
        name_col_width = self.worksheet.column_dimensions[openpyxl.utils.cell.get_column_letter(5)].width

        product: GtItem
        for index, product in enumerate(item_list):
            self.worksheet.row_dimensions[start_row_index+index].height = default_row_height + self.calculate_row_height_offset(name_col_width, product.name)
            self.worksheet.cell(column=1, row=start_row_index + index).value = index + 1
            self.worksheet.cell(column=2, row=start_row_index + index).value = product.hs_code
            self.worksheet.cell(column=3, row=start_row_index + index).value = product.article
            self.worksheet.cell(column=4, row=start_row_index + index).value = product.trademark
            self.worksheet.cell(column=5, row=start_row_index + index).value = product.name
            self.worksheet.cell(column=6, row=start_row_index + index).value = product.model
            self.worksheet.cell(column=7, row=start_row_index + index).value = product.quantity_pcs
            self.worksheet.cell(column=8, row=start_row_index + index).value = product.quantity_ctns
            self.worksheet.cell(column=9, row=start_row_index + index).value = round(float(product.weight_gross_kg)/100, 2)
            self.worksheet.cell(column=10, row=start_row_index + index).value = round(float(product.weight_net_kg)/100, 2)
            self.worksheet.cell(column=11, row=start_row_index + index).value = round(float(product.volume_m3)/100, 2)

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_i2b(self, doc: GtSubDocToPrint) -> dict:
        header_content_dict = OrderedDict([
            ("P/L DATE", doc.base_order.ci_date.strftime("%d %B %Y")),
            ("C/I NUMBER", doc.base_order.gt_order_id),
            ("CONTRACT DATE", doc.base_order.contract_date),
            ("CONTRACT NUMBER", doc.base_order.contract_number),
            ("CONTAINER NUMBER", doc.base_order.container_no),
            ("SEAL NUMBER", doc.base_order.seal_no),
        ])
        if doc.base_order.client_order_id:
            header_content_dict["S&V ORDER NUMBER"] = doc.base_order.client_order_id
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def make_header_dict_f2i(self, doc: GtSubDocToPrint):
        header_content_dict = OrderedDict([
            ("P/L DATE", doc.base_order.ci_date.strftime("%d %B %Y")),
            ("C/I NUMBER", doc.base_order.ci_number),
            ("CONTAINER NUMBER", doc.base_order.container_no),
            ("SEAL NUMBER", doc.base_order.seal_no),
            ("GTG ORDER NUMBER", doc.base_order.gt_order_id),
        ])
        return header_content_dict

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def expand_order_static_content_dict(self, order_static_content_dict: dict, order: GtOrder) -> dict:
        order_static_content_dict["$doc_name"] = "PACKING LIST"
        return order_static_content_dict


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class ExcelFilePrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class ExcelFilePrinter:
    def __init__(self):
        self._path_to_template_folder = "../../../data/templates"
        self.path_to_template_xlsx_file = path.abspath(path.join(__file__, self._path_to_template_folder, "template.xlsx"))

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @staticmethod
    def move_sheet_by_name(wb: openpyxl.Workbook, sheet_name, to_loc=None):
        sheets = wb._sheets
        # if no from_loc given, assume last sheet
        from_loc = sheets.index(wb[sheet_name])
        if from_loc is None:
            from_loc = len(sheets) - 1
        # if no to_loc given, assume first
        if to_loc is None:
            to_loc = 0
        sheet = sheets.pop(from_loc)
        sheets.insert(to_loc, sheet)

    # # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    # @staticmethod
    # def make_intermediary_to_buyer_order(doc: GtSubDocToPrint) -> GtOrder:
    #     new_order: GtOrder = doc.base_order
    #     new_order.side_who_buys = doc.base_order.buyer_name
    #     new_order.side_who_sells = doc.base_order.intermediary_name
    #
    #     return new_order

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def print_document(self,
                       doc: GtSubDocToPrint,
                       output_folder: str,
                       header_type: str,
                       add_space_to_filename: bool = False,
                       insert_buyer_stamp: bool = False,
                       insert_seller_stamp: bool = False,
                       cn_lang: bool = False) -> str:
        # prepare data
        make_pi = False
        make_sc = False
        make_ci = False
        make_pl = False

        # checking what lists to make
        if doc.base_order.pi_number and doc.base_order.pi_date and doc.base_order.pi_delivery_date:
            make_pi = True
        if doc.base_order.pi_number and doc.base_order.pi_date and doc.base_order.pi_delivery_date and not cn_lang:
            make_sc = True
        if doc.base_order.ci_number and doc.base_order.ci_date and doc.base_order.ci_delivery_date:
            make_ci = True
        if doc.base_order.container_no and doc.base_order.seal_no:
            make_pl = True
        if make_ci and not cn_lang:
            make_sc = True

        # extra check
        if make_pl and not make_ci:
            raise AttributeError("Error: Can't make PL without CI")
        if make_ci and not make_pi:
            raise AttributeError("Can't make CI without PI")

        # open template file
        wb = openpyxl.load_workbook(self.path_to_template_xlsx_file)
        # saving template for use as SC and CI
        pi_ci_sc_template = wb["PI_SC_CI_template"]
        pl_template = wb["PL_template"]

        # making sheets
        if make_pi:
            pi_sheet = wb.copy_worksheet(pi_ci_sc_template)
            pi_sheet.title = "PROFORMA INVOICE"
            sheet_printer = PiExcelSheetPrinter(pi_sheet)
            sheet_printer.print_sheet(doc, insert_buyer_stamp=insert_buyer_stamp,
                                      insert_seller_stamp=insert_seller_stamp, header_type=header_type, cn_lang=cn_lang)
            self.move_sheet_by_name(wb, "PROFORMA INVOICE", 0)
        if make_ci:
            ci_sheet = wb.copy_worksheet(pi_ci_sc_template)
            ci_sheet.title = "COMMERCIAL INVOICE"
            sheet_printer = CiExcelSheetPrinter(ci_sheet)
            sheet_printer.print_sheet(doc, insert_buyer_stamp=insert_buyer_stamp,
                                      insert_seller_stamp=insert_seller_stamp, header_type=header_type, cn_lang=cn_lang)
            self.move_sheet_by_name(wb, "COMMERCIAL INVOICE", 1)
        if make_pl:
            pl_sheet = wb.copy_worksheet(pl_template)
            pl_sheet.title = "PACKING LIST"
            pl_sheet.print_area = pl_template.print_area
            sheet_printer = PlExcelSheetPrinter(pl_sheet)
            sheet_printer.print_sheet(doc, insert_buyer_stamp=insert_buyer_stamp,
                                      insert_seller_stamp=insert_seller_stamp, header_type=header_type, cn_lang=cn_lang)
            self.move_sheet_by_name(wb, "PACKING LIST", 2)
        if make_sc:
            sc_sheet = wb.copy_worksheet(pi_ci_sc_template)
            if doc.base_order.currency == "CNY":
                sc_sheet.title = "SALES CONFIRMATION"
                sheet_printer = SConfirmExcelSheetPrinter(sc_sheet)
            else:
                sc_sheet.title = "SALES CONTRACT"
                sheet_printer = SContractExcelSheetPrinter(sc_sheet)
            sheet_printer.print_sheet(doc, insert_buyer_stamp=insert_buyer_stamp,
                                      insert_seller_stamp=insert_seller_stamp, header_type=header_type, cn_lang=cn_lang)
            self.move_sheet_by_name(wb, sc_sheet.title, 1)

        # delete template sheets
        wb.remove(pi_ci_sc_template)
        wb.remove(pl_template)

        # save
        is_usd_document = True if doc.base_order.currency == "USD" else False
        filename = doc.make_file_name(make_pi, make_sc, make_ci, make_pl, add_space_to_filename, is_usd_document=is_usd_document)
        path_to_output_xlsx_file = path.abspath(path.join(__file__, output_folder, filename))
        wb.save(path_to_output_xlsx_file)
        wb.close()

        return filename

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    def print_documents(self, docs: GtDocsToPrintList, output_folder: str,
                        print_f2i_docs: bool = True,
                        insert_f2i_seller_stamp: bool = True,
                        insert_f2i_buyer_stamp: bool = True,
                        print_i2b_docs: bool = True,
                        insert_i2b_seller_stamp: bool = True,
                        insert_i2b_buyer_stamp: bool = False,
                        cn_lang: bool = False) -> [str]:

        doc: GtComDocumentToPrint
        print("\nPrinting .xlsx files:")
        printed_documents_list: [str] = []
        to_do_docs = [_doc for _doc in docs.document_list if _doc.status == GtComStatus.NOT_DONE]
        for index, doc in enumerate(to_do_docs):
            if doc.status == GtComStatus.NOT_DONE:
                print(f"({index+1}/{len(to_do_docs)}) Making {doc.base_order.base_name}")

                if print_f2i_docs:
                    order_to_print_f2i = GtSubDocToPrint(doc, doc.seller, doc.intermediary)
                    printed_documents_list.append(
                        self.print_document(order_to_print_f2i, output_folder,
                                            insert_seller_stamp=insert_f2i_seller_stamp,
                                            insert_buyer_stamp=insert_f2i_buyer_stamp,
                                            header_type="f2i",
                                            cn_lang=cn_lang))  # only for f2i docs!

                if print_i2b_docs:
                    order_to_print_i2b = GtSubDocToPrint(doc, doc.intermediary, doc.buyer)
                    printed_documents_list.append(
                        self.print_document(order_to_print_i2b, output_folder,
                                            insert_seller_stamp=insert_i2b_seller_stamp,
                                            insert_buyer_stamp=insert_i2b_buyer_stamp,
                                            add_space_to_filename=True,
                                            header_type="i2b"))

        return printed_documents_list


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
