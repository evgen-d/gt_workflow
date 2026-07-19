import unittest
import pandas as pd
import pandas._testing
from typing import Type

import os.path as path

from gt_process_manager.gt_order_table.gt_order_table_reader import GtOrderTableReader
from gt_process_manager.gt_basic.gt_order import GtBasicOrder

# to make fixtures use this in python console:
# from tests.test_GtOrderTableReader import prep_fixtures_csv
# prep_fixtures_csv()

# pandas output setup
pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1000)


class TestGtOrderTableReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_local_order_table_path = path.abspath(path.join(__file__, f'../../../../tests/order_reader_test_files/short_test_order_table.xlsx'))
        cls.reader = GtOrderTableReader()
        cls.reader.add_to_dataframe_from_excel_sheet(local_order_table_filepath=cls.test_local_order_table_path, sheet_name="Test", skip_rows=2)

    def test_short_db_read(self):
        print(self.reader.df)
        fixture_df = pd.DataFrame([
            ['SnV', 'OTS', 'AC', 'SGTC20210101A', 'GT21PAT0001', 'ES12-21', 'Shipped', 'TGBU5820970', 'SGTC20210101A', 'SGTC20210101A'],
            ['SnV', 'OTS', 'AC', 'SGTC20210101B', 'GT21PAT0002', 'ES13-21', 'Shipped', 'TRHU8211797', 'SGTC20210101B', 'SGTC20210101B'],
            ['SnV', 'YISILUN', 'WELDING MACHINE', 'YSL2020924001', 'GT21PAT0003', '', 'Shipped', 'MSKU8936943', 'YSL2020924001', 'YSL2020924001'],
            ['SnV', 'YISILUN', 'WELDING MACHINE', 'YSL20201230001', 'GT21PAT0004', '', 'Shipped', 'TGBU5820970', 'YSL20201230001', 'YSL20201230001'],
            ['SnV', 'YANZHI', 'PNEUMATICS TOOLS', 'RS005/21', 'GT21PAT0005', 'YN5-21', 'Shipped', 'MSKU9309070', 'RS005/21', 'RS005/21'],
            ['SnV', 'MEIXIN', 'WELDING MASK', 'JM210113P5', 'GT21PAT0006', 'MX2-21P', 'Shipped', 'TNZU4011667', 'JM210113P5', 'JM210113P5'],
            ['SnV', 'OO POWER (HUSTIL)', 'TILLERS', 'OORU2101701', 'GT21PAT0007', '', 'Shipped', 'HASU5135509', 'OORU2101701', 'OORU2101701'],
            ['SnV', 'LASTON', 'WELDING MACHINE', 'PO2009017A', 'GT21PAT0008', 'LSW1-21', 'Shipped', 'TCNU6960730', 'PO2009017A', 'PO2009017A'],
            ['SnV', 'LASTON', 'WELDING MACHINE', 'PO2009018A', 'GT21PAT0009', 'LSW2-21', 'Shipped', 'HASU5076345', 'PO2009018A', 'PO2009018A'],
            ['SnV', 'LASTON', 'WELDING MACHINE', 'PO2009020A', 'GT21PAT0010', 'LSW3-21', 'Shipped', 'MIEU2020036', 'PO2009020A', 'PO2009020A'],
            # testing merged container
            ['SnV', 'MERGED_CONTAINER', 'THINGS', 'MC1', 'GT21PAT0011', 'MC1-22', 'Shipped', 'AAAU2020036', 'MC1', 'MC1'],
            ['SnV', 'MERGED_CONTAINER', 'THINGS', 'MC2', 'GT21PAT0012', 'MC2-22', 'Shipped', 'AAAU2020036', 'MC2', 'MC2'],
            ['SnV', 'MERGED_CONTAINER', 'THINGS', 'MC3', 'GT21PAT0013', 'MC3-22', 'Shipped', 'AAAU2020036', 'MC3', 'MC3'],
            # testing complex 'Supplier Order Number
            ['SnV', 'COMPLEX_PI', 'STUFF', 'PI: Z00001\nCI: X00001', 'GT21PAT0014', 'C20-1', 'Shipped', 'MIAU0022111', 'Z00001', 'X00001'],
            ['SnV', 'COMPLEX_PI', 'STUFF', 'PI: Z00002, CI: X00002', 'GT21PAT0015', 'C20-2', 'Shipped', 'MIAU0022112', 'Z00002', 'X00002'],
            ['SnV', 'COMPLEX_PI', 'STUFF', 'PI: Z00003;\nCI: X00003', 'GT21PAT0016', 'C20-3', 'Shipped', 'MIAU0022113', 'Z00003', 'X00003'],
            ['SnV', 'COMPLEX_PI', 'STUFF', 'PI: Z00004,\nCI: X00004', 'GT21PAT0017', 'C20-4', 'Shipped', 'MIAU0022114', 'Z00004', 'X00004'],
            ['SnV', 'COMPLEX_PI', 'STUFF', 'PI: Z00005, CI: X00005, PL: Z00005', 'GT21PAT0018', 'C20-5', 'Shipped', 'MIAU0022115', 'Z00005', 'X00005'],
            # testing gt_orders variations
            ['SnV', 'GT1', 'VALUES', 'TG001', 'GT21PAT0597KZ', '', 'Shipped', 'TG00001', 'TG001', 'TG001'],
            ['SnV', 'GT2', 'VALUES', 'TG002', 'GT21PAT0039-1', '', 'Shipped', 'TG00002', 'TG002', 'TG002'],
            ['SnV', 'GT3', 'VALUES', 'TG003', 'GT20PAT0453EK-3', '', 'Shipped', 'TG00003', 'TG003', 'TG003'],
            ['SnV', 'GT4', 'VALUES', 'TG004', 'GT21PAT0480KHAB', '', 'Shipped', 'TG00004', 'TG004', 'TG004'],
            ['SnV', 'GT5', 'VALUES', 'TG005', 'GT21PATSP0001', '', 'Shipped', 'TG00005', 'TG005', 'TG005'],
            ['SnV', 'GT6', 'VALUES', 'TG006', 'GT21PATSP0002-1', '', 'Shipped', 'TG00006', 'TG006', 'TG006'],
            ['SnV', 'GT7', 'VALUES', 'TG007', 'GT20ESCO0003', '', 'Shipped', 'TG00007', 'TG007', 'TG007'],
            # merged order
            ['ESCO', 'GENIN (HAOYING)', 'ELECTRIC TRIMMER+SP', 'GN20PAT258', 'GT20ESCO0002', '', 'Shipped', 'CSNU8090865', 'GN20PAT258', 'GN20PAT258'],
            ['ESCO', 'POTERE', 'WATER PUMP', '20HY517', 'GT20ESCO0002', '', 'Shipped', 'CSNU8090865', '20HY517', '20HY517'],
            ['ESCO', 'E-STAR (TIANHUI, \nANDA, LANGYUAN)', 'TRIMMER HEAD; SAW BLADE; NYLON LINE', 'ZY20P078', 'GT20ESCO0002', '', 'Shipped', 'CSNU8090865', 'ZY20P078', 'ZY20P078'],
            ['ESCO', 'FANGCHENG', 'GUIDE BAR', 'FC-1104-20', 'GT20ESCO0002', '', 'Shipped', 'CSNU8090865', 'FC-1104-20', 'FC-1104-20'],
            ['ESCO', 'BEDISI', 'SAW CHAIN', 'CK2020-1', 'GT20ESCO0002', '', 'Shipped', 'CSNU8090865', 'CK2020-1', 'CK2020-1'],
            ['SnV', 'MERGED_SUPPLIER', 'ITEMS', 'MS001', 'GT21PAT1000', '', 'Shipped', None, 'MS001', 'MS001'],
            ['SnV', 'MERGED_SUPPLIER', 'ITEMS', 'MS002', 'GT21PAT1001', '', 'Shipped', None, 'MS002', 'MS002'],
            ['SnV', 'MERGED_ITEMS', 'ITEMS', 'MI001', 'GT21PAT1002', '', 'Shipped', None, 'MI001', 'MI001'],
            ['SnV', 'MERGED_ITEMS', 'ITEMS', 'MI002', 'GT21PAT1003', '', 'Shipped', None, 'MI002', 'MI002'],
            ['SnV', 'MERGED_SUPPLIER_NO', 'ITEMS', 'MSN001', 'GT21PAT1004', '', 'Shipped', None, 'MSN001', 'MSN001'],
            ['SnV', 'MERGED_SUPPLIER_NO', 'ITEMS', 'MSN001', 'GT21PAT1005', '', 'Shipped', None, 'MSN001', 'MSN001'],
            ['SnV', 'MERGED_GT_NO', 'ITEMS', 'MGT001', 'GT21PAT1006', '', 'Shipped', None, 'MGT001', 'MGT001'],
            ['SnV', 'MERGED_GT_NO', 'ITEMS', 'MGT002', 'GT21PAT1006', '', 'Shipped', None, 'MGT002', 'MGT002'],
            # misc
            ['SnV', 'NUMERIC_SUPPLIER_NO', 'OBJECTS', '20200513', 'GT20PAT0058', 'СH2-20', 'Shipped', None, '20200513', '20200513'],
        ],
            columns=['CLIENT', 'SUPPLIER', 'PRODUCT', 'SUPPLIER ORDER #', 'GTG ORDER #', 'CLIENT ORDER #', 'STATUS', 'CONTAINER #',
                     'SUPPLIER PI NUMBER', 'SUPPLIER CI NUMBER'])
        # assert_frame_equal(fixture_df, self.reader.df)
        pandas._testing.assert_series_equal(fixture_df['CLIENT'], self.reader.df['CLIENT'])
        pandas._testing.assert_series_equal(fixture_df['SUPPLIER'], self.reader.df['SUPPLIER'])
        pandas._testing.assert_series_equal(fixture_df['PRODUCT'], self.reader.df['PRODUCT'])
        pandas._testing.assert_series_equal(fixture_df['SUPPLIER ORDER #'], self.reader.df['SUPPLIER ORDER #'])
        pandas._testing.assert_series_equal(fixture_df['GTG ORDER #'], self.reader.df['GTG ORDER #'])
        pandas._testing.assert_series_equal(fixture_df['CLIENT ORDER #'], self.reader.df['CLIENT ORDER #'])
        pandas._testing.assert_series_equal(fixture_df['STATUS'], self.reader.df['STATUS'])
        pandas._testing.assert_series_equal(fixture_df['CONTAINER #'], self.reader.df['CONTAINER #'])
        pandas._testing.assert_series_equal(fixture_df['SUPPLIER PI NUMBER'], self.reader.df['SUPPLIER PI NUMBER'])
        pandas._testing.assert_series_equal(fixture_df['SUPPLIER CI NUMBER'], self.reader.df['SUPPLIER CI NUMBER'])

    def test_get_order_1(self):
        orders = self.reader.get_order_from_df('GT21PAT0011', 'GTG ORDER #')
        fixture_orders = [GtBasicOrder(gt_order_id='GT21PAT0011', supplier_name='MERGED_CONTAINER', supplier_order_id='MC1', client_order_id='MC1-22',
                                       base_name='MERGED_CONTAINER_MC1_GT21PAT0011_MC1-22', container_no='AAAU2020036')]
        self.assertEqual(fixture_orders, orders)

    def test_get_order_2(self):
        orders = self.reader.get_order_from_df('TGBU5820970', 'CONTAINER #')
        fixture_orders = [GtBasicOrder(gt_order_id='GT21PAT0001', supplier_name='OTS', supplier_order_id='SGTC20210101A', client_order_id='ES12-21',
                                       base_name='OTS_SGTC20210101A_GT21PAT0001_ES12-21', container_no='TGBU5820970'),
                          GtBasicOrder(gt_order_id='GT21PAT0004', supplier_name='YISILUN', supplier_order_id='YSL20201230001',
                                       base_name='YISILUN_YSL20201230001_GT21PAT0004', container_no='TGBU5820970')]
        self.assertEqual(fixture_orders, orders)

    def test_get_order_3(self):
        """one of orders from merged cell, please notice, there is no container number"""
        orders = self.reader.get_order_from_df('ZY20P078', 'SUPPLIER ORDER #')
        fixture_orders = [GtBasicOrder(gt_order_id='GT20ESCO0002', supplier_name='E-STAR (TIANHUI, ANDA, LANGYUAN)', supplier_order_id='ZY20P078',
                                       base_name='E-STAR (TIANHUI, ANDA, LANGYUAN)_ZY20P078_GT20ESCO0002', container_no='CSNU8090865')]
        self.assertEqual(fixture_orders, orders)

    def test_get_order_4(self):
        """Testing wrong value"""
        orders = self.reader.get_order_from_df(search_value='0000', column='CONTAINER #')
        fixture_orders = []
        self.assertEqual(fixture_orders, orders)

    def test_get_order_5(self):
        """Testing wrong column"""
        with self.assertRaises(KeyError):
            orders = self.reader.get_order_from_df(search_value='GT21PAT0001', column='GT Number')


if __name__ == '__main__':
    unittest.main()
