"""
★・・・・・・・・・・・・★ excel_prettify ★・・・・・・・・・・・・★

    File contains functions for formatting cells, headers,
replacing links with images, inserting formulas, renaming sheets and
headers, etc.

    All this stuff combined can be run by single function prettify_raw_xls().

    Use this for excel files created by data processor classes.

★・・・・・・・★  (つ•̀ᴥ•́)つ*:･ﾟ✧ Ilya, 2022  ★・・・・・・・★
"""

import csv
from os import path

import openpyxl
from openpyxl.styles import PatternFill, Border, Side, Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet as Worksheet


class ExcelPrettifier:
    """Class for making raw, unremarkable excel file and makes it look less scary"""

    NORMAL_CELL_BORDER_STYLE = Side(style="thin", color="000000")
    HEADER_ROW_HEIGHT = 50
    HEADER_ROW_FONT = Font(color="000000", bold=True)
    HEADER_ROW_FILL = PatternFill(fill_type="solid", fgColor="BFBFBF")
    HEADER_ROW_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)

    def __init__(self):
        self.root_folder_filepath = path.abspath(path.join(path.dirname(__file__), "../../"))
        self.column_cfg_csv_filepath = path.join(self.root_folder_filepath, "config", "columns_cfg.csv")
        self.column_dict = self.csv_to_cfg_dict(csv_filepath=self.column_cfg_csv_filepath)

    @staticmethod
    def csv_to_cfg_dict(csv_filepath: str) -> dict:
        """
        Function reads .csv file and returns dict of dicts for each row,
        where top level dict key is a first column value.

        For example, for .csv like this:
        ----------------------------
        name,age,department,salary
        Bob,30,sales,3000
        Alice,20,r&d,5000
        ----------------------------

        output will be:
        {
            'Bob': {'name': 'Bob',
                    'age': 30,
                    'department': 'sales',
                    'salary': 3000},
            'Alice': {'name': 'Alice',
                    'age': 20,
                    'department': 'r&d',
                    'salary': 5000},
        }

        Args:
            csv_filepath (str): full filepath to the .csv file.

        Returns:
            dict: dict built from .csv file.

        """
        ret_dict = {}

        # reading .csv file
        with open(csv_filepath, "r", encoding="utf-8") as csv_file:
            input_file = csv.DictReader(csv_file, delimiter=",")
            first_column_name = input_file.fieldnames[0]  # this will be keys for ret_dict
            for row in input_file:
                ret_dict[row[first_column_name]] = row

        # replacing boolean values
        for record in ret_dict.values():
            for key, value in record.items():
                if value == "true":
                    record[key] = True
                elif value == "false":
                    record[key] = False
                else:
                    pass

        return ret_dict

    def format_cells(self, worksheet: Worksheet, header_row_index: int = 1):
        """
        This function formats regular table cells (i.e. columns that are below header row) according to column dict cfg.

        Args:
            worksheet (Worksheet): worksheet to process.
            header_row_index (int, optional): in which row headers are. Defaults to 1.

        """
        for col in worksheet.iter_cols():
            column_name = col[header_row_index - 1].value
            # width
            col_width = self.column_dict[column_name]["width"]
            col_letter = get_column_letter(col[0].column)
            worksheet.column_dimensions[col_letter].width = col_width
            # format
            for cell in col:
                if cell.row > header_row_index:
                    cell.number_format = self.column_dict[column_name]["format"]
                    cell.alignment = Alignment(horizontal="center", vertical="center",
                                               wrap_text=self.column_dict[column_name]["wrap_text"])
                    cell.border = Border(
                        left=self.NORMAL_CELL_BORDER_STYLE,
                        top=self.NORMAL_CELL_BORDER_STYLE,
                        right=self.NORMAL_CELL_BORDER_STYLE,
                        bottom=self.NORMAL_CELL_BORDER_STYLE,
                    )

    def format_column_headers(self, worksheet: Worksheet, header_row_index: int = 1):
        """
        Function replaces column headers on the worksheet with a translation from column_dict
        and formats them accordingly.

        Args:
            worksheet (Worksheet): worksheet to process.
            header_row_index (int, optional): in which row headers are. Defaults to 1.

        """
        # adjusting header row height
        worksheet.row_dimensions[header_row_index].height = self.HEADER_ROW_HEIGHT
        for col in worksheet.iter_cols():
            cell = col[header_row_index - 1]
            # formatting
            cell.font = self.HEADER_ROW_FONT
            cell.fill = self.HEADER_ROW_FILL
            cell.alignment = self.HEADER_ROW_ALIGNMENT
            cell.border = Border(
                left=self.NORMAL_CELL_BORDER_STYLE,
                top=self.NORMAL_CELL_BORDER_STYLE,
                right=self.NORMAL_CELL_BORDER_STYLE,
                bottom=self.NORMAL_CELL_BORDER_STYLE,
            )

    def prepare_prettified_xlsx(self, workbook: openpyxl.Workbook,
                                header_row_index: int = 1) -> openpyxl.Workbook:
        """
        This function format cells, headers, inserts images, adjust rows height, etc. according to sheet_dict and column_dict.

        Args:
            workbook (openpyxl.Workbook): workbook to process
            header_row_index (int, optional): _description_. Defaults to 1.

        """
        for sheet in workbook.worksheets:
            self.format_cells(worksheet=sheet, header_row_index=header_row_index)
            self.format_column_headers(worksheet=sheet, header_row_index=header_row_index)

        return workbook


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
