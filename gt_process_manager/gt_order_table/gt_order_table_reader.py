# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_order_table_reader.py - contains class GtOrderTableReader which reads Excel file,
    stores it as a pandas dataframe and fetches order data

allowed:
    "SUPPLIER ORDER #": can have several values for CI and PI, format is:
        Valid Values:
            'number': FS210901'
            'PI: number' ('PI: 21HY386')
            'PI: number, CI: number' ('PI: TPT2021070208 CI: TPT20211019S12')
            'PI: number\nCI: number' ('PI: 21HY088\nCI: 21HYA218')
            'PI: number,\nCI: number' ('PI: 21HY088\nCI: 21HYA218')
            'PI: number, CI: number, PL: number' ('PI: 21HY088, CI: 21HYA218, PL: 21HYP213') - PL will be dropped
        Invalid Values:
            'CI: number' - no PI, row will be dropped

not allowed:
    1) Merged container cells - if several orders are in the same container - write same CONTAINER # several times


"""

import re
from itertools import islice

import openpyxl
import pandas as pd
from openpyxl.utils import range_boundaries
from openpyxl.worksheet.worksheet import Worksheet

from gt_process_manager.gt_basic.gt_order import GtOrder


class DuplicateOrderNumberFoundException(Exception):
    def __init__(self, order_no):
        super().__init__(f'Multiple orders with ID {order_no} has been found')


class OrderNumberNotFoundException(Exception):
    def __init__(self, order_no):
        super().__init__(f'Order with ID {order_no} has not been found')


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
# our broken order file gives 'ValueError: Max value is 14'
# this monkey_patching is needed to avoid this error
# FIXME this is kinda wrong - better to fix excel file
def new_set(self, instance, value):
    if ((self.allow_none and value is not None)
            or not self.allow_none):
        value = openpyxl.descriptors.base._convert(self.expected_type, value)
        if value > self.max:
            pass
            # raise ValueError('Max value is {0}'.format(self.max))
    super(openpyxl.descriptors.base.Max, self).__set__(instance, value)


openpyxl.descriptors.base.Max.__set__ = new_set


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
class GtOrderTableReader:
    """This class reads Excel file, stores it as a pandas dataframe and fetches order data"""

    def __init__(self):
        self.df: pd.DataFrame = pd.DataFrame()

    def _check_duplicate_gt_order_numbers(self):
        """functions checks if dataframe has duplicating """

    @staticmethod
    def _parse_supplier_order_id_value(supplier_cell_text: str) -> (str, str):
        """
        Sometimes in 'SUPPLIER ORDER #' there can be a value like this:
        'PI: 21HY386', 'FS210901', 'PI: TPT2021070208 CI: TPT20211019S12', 'PI: 21HY088\nCI: 21HYA218'
        So we have to divide CI number and PI number to its respected cells.

        Args:
            supplier_cell_text: str - 'SUPPLIER ORDER #' value

        Returns:
            (str, str) - tuple of (pi number, ci number), or (pi number, None) or (None, ci number)

        """
        # if no shenanigans, SUPPLIER CI and PI name = value of the SUPPLIER Order ID
        # this is true for 95% of orders
        if not ('CI:' in supplier_cell_text) and not ('PI:' in supplier_cell_text):
            return supplier_cell_text, supplier_cell_text

        pi_search_result = re.search(r'PI: (\w*)', supplier_cell_text)
        ci_search_result = re.search(r'CI: (\w*)', supplier_cell_text)

        pi_value = pi_search_result.group(1) if pi_search_result else None
        ci_value = ci_search_result.group(1) if ci_search_result else None

        return pi_value, ci_value

    @staticmethod
    def _filter_gt_order(gt_order: str) -> str:
        """
        This function checks if values of GTG ORDER # doesn't contain any weirdness.
        Args:
            gt_order: GTG ORDER #

        Returns:
            gt_order if no problems, or None
        """
        if not any(string in gt_order for string in ['PI:', 'CI:']):
            if re.findall(r"(GT\d{2}(?:PAT|PATSP|ESCO)\d{4}(?:SP|KZ|KHAB|EK|EKB|DV|BR|RP|)(?:-|)\d?)", gt_order):
                return gt_order

    def _clean_up_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """
       This function cleans data that was extracted from Excel.

        Args:
            df: pd.DataFrame - dataframe to clean

        Returns:
            pd.DataFrame - cleaned df

        """

        df.dropna(subset=['SUPPLIER', 'PRODUCT', 'SUPPLIER ORDER #', 'GTG ORDER #'], inplace=True)

        df['CLIENT ORDER #'] = df['CLIENT ORDER #'].fillna(value='')  # TODO replace to None

        df = df.astype({'MANAGER': str, 'SUPPLIER': str, 'PRODUCT': str, 'SUPPLIER ORDER #': str})

        # Stripping extra spaces
        cols_to_strip = ['SUPPLIER', 'SUPPLIER ORDER #', 'GTG ORDER #', 'CLIENT ORDER #', 'CONTAINER #']
        df[cols_to_strip] = df[cols_to_strip].apply(lambda x: x.str.strip())

        # df = df.filter(regex=r"(GT\d{2}(?:PAT|PATSP)\d{4}(?:SP|KZ|KHAB|EK|EKB|DV|BR|RP|)(?:-|)\d?)")
        # df = df.drop(df[df['GTG ORDER #']].index, inplace=True)
        df['GTG ORDER #'] = df['GTG ORDER #'].apply(self._filter_gt_order)

        # dealing with complex "SUPPLIER ORDER #", can have order without CI number, but can not do without PI
        df['SUPPLIER PI NUMBER'], df['SUPPLIER CI NUMBER'] = zip(*df['SUPPLIER ORDER #'].apply(self._parse_supplier_order_id_value))

        # dropping rows with None after previous two functions
        df.dropna(subset=['SUPPLIER PI NUMBER', 'GTG ORDER #'], inplace=True)
        return df

    @staticmethod
    def _unmerge_cells(sheet: Worksheet) -> Worksheet:
        """
        Function unmerges all merged cells on sheet and fills it with value of the top right cell.
        Args:
            sheet: sheet to process

        Returns:

        """
        for cell_group in list(sheet.merged_cells.ranges):
            min_col, min_row, max_col, max_row = range_boundaries(str(cell_group))
            top_left_cell_value = sheet.cell(row=min_row, column=min_col).value
            sheet.unmerge_cells(str(cell_group))
            for row in sheet.iter_rows(min_col=min_col, min_row=min_row, max_col=max_col, max_row=max_row):
                for cell in row:
                    cell.value = top_left_cell_value
        return sheet

    def _read_dataframe_from_excel_sheet(self, local_order_table_filepath: str, sheet_name: str, skip_rows: int = 8) -> pd.DataFrame:
        """
        This function untangles the mess which gt_order_table is.
            1) unmerges merged cells,
            2) deletes duplicating rows,
            3) converts to df

        Args:
            local_order_table_filepath: str - path to Excel file to read
            sheet_name: str - Excel sheet name
            skip_rows: int - in case we need to skip n first rows

        Returns:
            DataFrame with Excel file content

        """
        workbook = openpyxl.load_workbook(local_order_table_filepath, data_only=True)
        sheet = workbook[sheet_name]

        # unmerging cells
        sheet = self._unmerge_cells(sheet)

        # removing duplicating columns from sheet (some column names are repeating in excel)
        dup_columns_name = 'GTG ORDER #'
        dup_columns_indexes: list[int] = list()
        for idx, column_cell in enumerate(sheet.iter_cols(1, sheet.max_column)):  # iterate column cell
            if column_cell[skip_rows].value == dup_columns_name:
                dup_columns_indexes.append(idx)

        for idx in dup_columns_indexes[1:]:
            sheet.delete_cols(idx + 1, 1)

        # removing extra rows with legend info from the top of the table
        sheet.delete_rows(0, skip_rows)

        # slicing data
        data = sheet.values
        cols = next(data)[1:]
        data = list(data)
        idx = [r[0] for r in data]
        data = (islice(r, 1, None) for r in data)

        new_df = pd.DataFrame(data, index=idx, columns=cols)
        workbook.close()  # don't forget to close!
        return new_df

    def add_to_dataframe_from_excel_sheet(self, local_order_table_filepath: str, sheet_name: str, skip_rows: int = 8):
        """
        This function reads Excel file into pandas dataframe, cleans it and stores it

        Args:
            local_order_table_filepath: str - path to Excel file to read
            sheet_name: str - Excel sheet name
            skip_rows: int - if need to skip n first rows

        Returns:

        """
        new_df = self._read_dataframe_from_excel_sheet(local_order_table_filepath=local_order_table_filepath, sheet_name=sheet_name, skip_rows=skip_rows)
        new_df = new_df[['MANAGER', 'SUPPLIER', 'PRODUCT', 'SUPPLIER ORDER #', 'GTG ORDER #', 'CLIENT ORDER #', 'STATUS', 'CONTAINER #']]
        new_df = self._clean_up_df(new_df)
        self.df = pd.concat([self.df, new_df], ignore_index=True)

    def get_order_from_df(self, search_value: str, column: str) -> [GtOrder]:
        """
        Searches gt_order_id in 'GTG ORDER #' column of self.df and returns row data as GtBasicOrder object

        Args:
            column: str - a column in which search value in
            search_value: str - order id to search, e.g. 'GT21PAT0001'

        Returns:
            GtBasicOrder or None
        """
        return_list: [GtOrder] = []

        search_result = self.df.loc[self.df[column] == search_value]
        search_result = search_result.fillna(value='')
        search_result_dict = search_result.to_dict('index')

        for row in search_result_dict.values():
            for key in row.keys():
                row[key] = row[key].replace('\n', '') if row[key] else None
            new_order = GtOrder(gt_order_id=row['GTG ORDER #'],
                                supplier_order_id=row['SUPPLIER PI NUMBER'],
                                client_order_id=row['CLIENT ORDER #'],
                                supplier_name=row['SUPPLIER'],
                                container_no=row['CONTAINER #'])
            return_list.append(new_order)
        return return_list


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
