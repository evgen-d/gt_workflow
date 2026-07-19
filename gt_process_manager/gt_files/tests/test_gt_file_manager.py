import json
import unittest
from gt_process_manager.gt_files.gt_file_manager import get_destination_subfolder_name, get_gt_order_id, get_year_from_gt_order_id, get_supplier_name_from_gt_order_id, get_file_destination


class TestGtFileManager(unittest.TestCase):
    target_root_folder = 'test_client_folder'

    @classmethod
    def setUp(cls) -> None:
        with open('../../../config/supplier_special_folders.json', 'r', encoding='utf-8') as fp:
            cls.suppliers_special_dict = json.load(fp)

    def test_get_destination_folder_relative_path_0(self):
        filename = 'PAYMENT_XINGYUE_XYZYH200423_GT20PAT0056_XY3-20_NOPE.pdf'
        self.assertEqual(None, get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_1(self):
        filename = 'PAYMENT_XINGYUE_XYZYH200423_GT20PAT0056_XY3-20_AL.pdf'
        self.assertEqual('Payment\\From client', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_2(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT21PAT0213_JN1-21_SC_CA.pdf'
        self.assertEqual('Payment\\From client', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_3(self):
        filename = 'BALANCE_PAYMENT_OTS_SGTC20210303C_GT21PAT0050_ES19-21_OTS_AL.pdf'
        self.assertEqual('Payment\\From client', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_4(self):
        filename = 'PAYMENT_YANZHI_RS001-22_GT21PAT0332_YN1-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf'
        self.assertEqual('Payment\\From client', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_5(self):
        filename = 'PAYMENT_XINGYUE_XYZYH210902-4XY22_GT21PAT0495DV_XY4-22DV_JINGTAI_FN.pdf'
        self.assertEqual('Payment\\From client', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_6(self):
        filename = 'PAYMENT_LASTON_PO2009071A_GT20PAT0293_LS16-21_LASTON_SC.pdf'
        self.assertEqual('Payment\\To supplier', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_7(self):
        filename = 'PREPAYMENT_KENDE_KD-PI2021-16A027_GT21PAT0188_KD4-21_SC_DA.pdf'
        self.assertEqual('Payment\\To supplier', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_8(self):
        filename = 'PREPAYMENT_ZHANLI_ZLWM001_GT20PAT0178_BOC.pdf'
        self.assertEqual('Payment\\To supplier', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_9(self):
        filename = 'UNKNOWN_PAYMENT_WEIMA_TEST1_GT22PAT0065_WEIMA_BOS.pdf'
        self.assertEqual('Payment\\To supplier', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_10(self):
        filename = 'TZWD_20ZPA05_GT21PAT0246_BL.pdf'
        self.assertEqual('Supplier docs', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_11(self):
        filename = 'BELTEN_BT20201202_GT20PAT0452_BT3.1-21D_TL_BL.pdf'
        self.assertEqual('Supplier docs', get_destination_subfolder_name(filename=filename))

    def test_get_destination_folder_relative_path_12(self):
        filename = 'ABKS_QTT20210504_GT21PAT0195_AB25-21_ED.pdf'
        self.assertEqual('Supplier docs', get_destination_subfolder_name(filename=filename))

    def test_get_gt_order_num_0(self):
        filename = 'PAYMENT_XINGYUE_XYZYH200423_GA23PAT0056_XY3-20_NOPE.pdf'
        self.assertEqual(None, get_gt_order_id(filename=filename))

    def test_get_gt_order_num_1(self):
        filename = 'ABKS_QTT20210504_GT21PAT0195_AB25-21_ED.pdf'
        self.assertEqual('GT21PAT0195', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_2(self):
        filename = 'ABKS_QTT20210504_GT21PAT0195KZ_AB25-21_ED.pdf'
        self.assertEqual('GT21PAT0195KZ', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_3(self):
        filename = 'PAYMENT_XINGYUE_XYZYH210902-4XY22_GT21PAT0495DV_XY4-22DV_JINGTAI_FN.pdf'
        self.assertEqual('GT21PAT0495DV', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_4(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT21PAT0213_JN1-21_SC_CA.pdf'
        self.assertEqual('GT21PAT0213', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_5(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT20PAT0453KZ-3_JN1-21_SC_CA.pdf'
        self.assertEqual('GT20PAT0453KZ-3', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_6(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT21PATSP0001_JN1-21_SC_CA.pdf'
        self.assertEqual('GT21PATSP0001', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_7(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT21PAT0480KHAB_JN1-21_SC_CA.pdf'
        self.assertEqual('GT21PAT0480KHAB', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_8(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT20ESCO0003_JN1-21_SC_CA.pdf'
        self.assertEqual('GT20ESCO0003', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_9(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT22PAT0065_JN1-21_SC_CA.pdf'
        self.assertEqual('GT22PAT0065', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_10(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT23PAT0065_JN1-21_SC_CA.pdf'
        self.assertEqual('GT23PAT0065', get_gt_order_id(filename=filename))

    def test_get_gt_order_num_11(self):
        filename = 'PAYMENT_JINGTAI_JN1-21_GT24PAT0065_JN1-21_SC_CA.pdf'
        self.assertEqual('GT24PAT0065', get_gt_order_id(filename=filename))

    def test_get_year_from_gt_order_id(self):
        self.assertEqual('2021', get_year_from_gt_order_id(gt_order_id='GT21PATSP0001'))
        self.assertEqual('2021', get_year_from_gt_order_id(gt_order_id='GT21PAT0195'))
        self.assertEqual('2020', get_year_from_gt_order_id(gt_order_id='GT20PAT0056'))
        self.assertEqual('2023', get_year_from_gt_order_id(gt_order_id='GT23PAT0065'))
        self.assertEqual('2022', get_year_from_gt_order_id(gt_order_id='GT22PAT0065'))
        self.assertEqual('2020', get_year_from_gt_order_id(gt_order_id='GT20PAT0453KZ-3'))

    def test_get_supplier_name_from_gt_order_id(self):
        self.assertEqual('JINGTAI', get_supplier_name_from_gt_order_id('PAYMENT_JINGTAI_JN1-21_GT22PAT0065_JN1-21_SC_CA.pdf', 'GT22PAT0065'))
        self.assertEqual('LASTON', get_supplier_name_from_gt_order_id('(±)LASTON_RUS018-21004B_GT21PAT0578_LSW7.2-21_ED.pdf', 'GT21PAT0578'))
        self.assertEqual('TIGTOP', get_supplier_name_from_gt_order_id('BALANCE_PAYMENT_TIGTOP_TPT20210728P04_GT21PAT0349_GRC1-22_LUXI_TN', 'GT21PAT0349'))
        self.assertEqual('NEW CHANCE', get_supplier_name_from_gt_order_id('(±)NEW CHANCE_RUS018-21004B_GT21PAT0479_NC5.1-21_ED.pdf', 'GT21PAT0479'))
        self.assertEqual('ABKS', get_supplier_name_from_gt_order_id('ABKS_TZQTV20201125_GT20PAT0443_AB11-21_ED.pdf', 'GT20PAT0443'))
        self.assertEqual('Z-MONDAY', get_supplier_name_from_gt_order_id('Z-MONDAY_XLL210616C_GT21PAT0266_ED.pdf', 'GT21PAT0266'))
        self.assertEqual('E-STAR (TIANHUI, ANDA, LANGYUAN)', get_supplier_name_from_gt_order_id('E-STAR (TIANHUI, ANDA, LANGYUAN)_ZY20P078_GT20ESCO0002_ED.pdf', 'GT20ESCO0002'))
        self.assertEqual('OO POWER (HUSTIL)', get_supplier_name_from_gt_order_id('OO POWER (HUSTIL)_OORU2002709_GT20PAT0013_ED.pdf', 'GT20PAT0013'))
        self.assertEqual(None, get_supplier_name_from_gt_order_id('Unknown Document.pdf', None))
        self.assertEqual(None, get_supplier_name_from_gt_order_id('Unknown Document.pdf', 'GT20PAT0013'))

    def test_get_file_destination_1(self):
        fd = get_file_destination(filename='BELTEN_T1_GT21PAT0001_ED.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(r'E:\Python Projects\gt_workflow\gt_process_manager\gt_files\tests\test_client_folder\BELTEN\2021\GT21PAT0001\Supplier docs', fd)

    def test_get_file_destination_2(self):
        fd = get_file_destination(filename='PAYMENT_BELTEN_T1_GT21PAT0001_SC_CA.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(r'E:\Python Projects\gt_workflow\gt_process_manager\gt_files\tests\test_client_folder\BELTEN\2021\GT21PAT0001\Payment\From client', fd)

    def test_get_file_destination_3(self):
        fd = get_file_destination(filename='UNKNOWN_PAYMENT_BELTEN_T1_GT21PAT0001_BOS.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(r'E:\Python Projects\gt_workflow\gt_process_manager\gt_files\tests\test_client_folder\BELTEN\2021\GT21PAT0001\Payment\To supplier', fd)

    def test_get_file_destination_4(self):
        fd = get_file_destination(filename='WEIMA_T1_GT21PAT0001_BL.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(None, fd)

    def test_get_file_destination_5(self):
        fd = get_file_destination(filename='ESTAR (JINGDU)_T1_GT21PAT0003_BL.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(r'E:\Python Projects\gt_workflow\gt_process_manager\gt_files\tests\test_client_folder\ESTAR\JINGDU\2021\GT21PAT0003\Supplier docs', fd)

    def test_get_file_destination_6(self):
        fd = get_file_destination(filename='ESTAR (ZHENXING)_T1_GT21PAT0003_BL.pdf', target_root_folder=self.target_root_folder, suppliers_special_dict=self.suppliers_special_dict)
        self.assertEqual(None, fd)


if __name__ == '__main__':
    unittest.main()
