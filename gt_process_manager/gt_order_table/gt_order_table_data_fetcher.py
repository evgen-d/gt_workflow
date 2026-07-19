# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_order_table_data_fetcher.py - contains class GtOrderExcelFetcher that is used for extracting order information from gt_order_table.
Makes using GtOrderTableManager and GtOrderTableReader a bit easier.
"""

import json
import os.path as path

from gt_process_manager.gt_basic.gt_order import GtOrder
from gt_process_manager.gt_order_table.gt_file_manager import GTFileManager
from gt_process_manager.gt_order_table.gt_order_table_reader import GtOrderTableReader


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
class GtOrderExcelFetcher:
    """GtOrderExcelFetcher that is used for extracting order information from gt_order_table using fetch_order() method."""

    def __init__(self, table_manager: GTFileManager, table_reader: GtOrderTableReader):
        self.table_manager: GTFileManager = table_manager  # class for checking if local order table is in the right place and updated
        self.table_reader: GtOrderTableReader = table_reader    # class for parsing Excel file into pandas dataframe

    def fetch_order_locally(self, search_value: str, column: str = 'GT Order Number') -> [GtOrder]:
        """
        Function is used for getting order from local instance of the gt_order_table.
        ('local' here means inside /data/local_gt_order_table/,
            'onedrive file' is also technically local btw, but it is stored in onedrive folder_filepath
            and any changes will be uploaded, so better to work with the 'local' copy)

        Args:
            column: str - which column to search value in
            search_value: str - GT order id, for example 'GT21PAT0031'

        Returns:
            GtBasicOrder - class contains order info, for example status, supplier, supplier id, client id, etc.
        """
        return self.table_reader.get_order_from_df(search_value, column)

    def update_from_onedrive_and_fetch_order_locally(self, search_value: str, column: str = 'GT Order Number') -> [GtOrder]:
        """
        Same as fetch_order_locally(), but uses table_manager to update 'local' table first.

        Args:
            column: str - which column to search value in
            search_value: str - GT order id, for example 'GT21PAT0031'

        Returns:
            GtBasicOrder - class contains order info, for example status, supplier, supplier id, client id, etc.

        """
        if not self.table_manager.local_file_updated:
            self.table_manager.get()
            return self.table_reader.get_order_from_df(search_value, column)
        else:
            return self.table_reader.get_order_from_df(search_value, column)

    def fetch_order_by(self, search_value: str, column: str = 'GT Order Number') -> [GtOrder]:
        """
        Function returns order data from the 'local' Excel order file,
            or from a copy of Excel file from OneDrive folder_filepath.
        Local and Onedrive folders are set in GtOrderTableManager object - self.table_manager

        Args:
            column: str - which column to search value in
            search_value: str - GT order id to look data for, for example 'GT21PAT0031'

        Returns:
            GtBasicOrder - class contains order info, for example status, supplier, supplier id, client id, etc.

        """
        try:
            return self.update_from_onedrive_and_fetch_order_locally(search_value, column)
            # found_orders = self.fetch_order_locally(search_value, column)
            # return found_orders if len(found_orders) else self.update_from_onedrive_and_fetch_order_locally(search_value, column)
        except FileNotFoundError:
            print('Updating local GT order file error')


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
def get_config_and_create_excel_fetcher() -> GtOrderExcelFetcher:
    with open('gt_config.json', 'r', encoding='utf-8') as fp:
        config = json.load(fp)
    onedrive_gt_order_filepath = config['onedrive']['one_drive_gt_order_table_filepath']
    local_gt_order_filepath = path.abspath(path.join(config['LOCAL']['local_gt_order_table_folder'], config['LOCAL']['local_gt_order_table_filename']))

    return create_excel_fetcher(onedrive_gt_order_table_filepath=onedrive_gt_order_filepath, local_gt_order_table_filepath=local_gt_order_filepath)


def create_excel_fetcher(onedrive_gt_order_table_filepath: str, local_gt_order_table_filepath: str, init_from_onedrive_copy: bool = False) -> GtOrderExcelFetcher:
    """
    A quick way to create a GtOrderExcelFetcher
    Args:
        onedrive_gt_order_table_filepath: path to local order_table_filepath
        local_gt_order_table_filepath: path to remote_order_table_filepath
        init_from_onedrive_copy: if True, will skip trying to init from local and creates new copy of onedrive folder first

    Returns:

    """
    # FIXME pass sheet names and skip rows as a list or object
    manager = GTFileManager(remote_filepath=onedrive_gt_order_table_filepath, local_filepath=local_gt_order_table_filepath)
    reader = GtOrderTableReader()
    if init_from_onedrive_copy:
        manager.get()
    try:
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОTЗ 2020", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2021", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2022", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2023", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2024", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2025", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2026", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2027", skip_rows=8)

    except FileNotFoundError:
        manager.get()
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОTЗ 2020", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2021", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2022", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2023", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2024", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2025", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2026", skip_rows=8)
        reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=local_gt_order_table_filepath,
                                                 sheet_name="ОТЗ 2027", skip_rows=8)

    return GtOrderExcelFetcher(manager, reader)


if __name__ == '__main__':
    pass
