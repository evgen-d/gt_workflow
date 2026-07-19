import unittest
from gt_process_manager.gt_pdf_miners.gt_pdf_miners import PDFMiner


class TestPDFMiner(unittest.TestCase):
    def test_check_imagehash1(self):
        """ identical hashes """
        self.assertTrue(PDFMiner._check_imagehash_list(['8e0c006360f0c080'], [['8e0c006360f0c080']], tolerance=5))

    def test_check_imagehash2(self):
        """ hashes with difference 4 """
        self.assertTrue(PDFMiner._check_imagehash_list(['1e1c006260f0c080'], [['8e0c006360f0c080']], tolerance=5))

    def test_check_imagehash3(self):
        """ hashes with difference 4 """
        self.assertFalse(PDFMiner._check_imagehash_list(['1e1c006260f0c080'], [['8e0c006360f0c080']], tolerance=3))

    def test_check_imagehash4(self):
        """ two hashes """
        self.assertTrue(PDFMiner._check_imagehash_list(['1e1c006260f0c080', 'ff040000fdefffff'], [['8e0c006360f0c080', 'ff040000fdefffff']], tolerance=5))

    def test_check_imagehash5(self):
        """ two hashes """
        self.assertTrue(PDFMiner._check_imagehash_list(['1e1c006260f0c080', 'ff040000fdefffff'], [['8e0c006360f0c080', 'ff040000fdefffff'],
                                                                                                  ['8e0c006360f0c999', 'ff040000fdeff999']], tolerance=5))

    def test_check_imagehash6(self):
        """ two hashes 2"""
        self.assertTrue(PDFMiner._check_imagehash_list(['8e0c006360f0c999', 'ff040000fdeff999'], [['8e0c006360f0c080', 'ff040000fdefffff'],
                                                                                                  ['8e0c006360f0c999', 'ff040000fdeff999']], tolerance=5))

    def test_check_imagehash7(self):
        """ unequal signature list """
        self.assertTrue(PDFMiner._check_imagehash_list(['8e0c006360f0c999', 'ff040000fdeff999'], [['8e0c006360f0c080'],
                                                                                                  ['8e0c006360f0c999', 'ff040000fdeff999']], tolerance=5))

    def test_get_gt_order_id_list_form_pdf_text_1(self):
        pdf_text_content = 'GT21PATSP0001'
        self.assertEqual(['GT21PATSP0001'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_2(self):
        pdf_text_content = 'BALANCE PAYMENT GT21PAT0076,GT21PAT0077,GT21PAT0078'
        self.assertEqual(['GT21PAT0076', 'GT21PAT0077', 'GT21PAT0078'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_3(self):
        pdf_text_content = 'GT22PAT0065 071 075 083 FTN PAYMENT'
        self.assertEqual(['GT22PAT0065', 'GT22PAT0071', 'GT22PAT0075', 'GT22PAT0083'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_4(self):
        pdf_text_content = 'GT22PAT0065 0071 0075 0083 FTN PAYMENT'
        self.assertEqual(['GT22PAT0065', 'GT22PAT0071', 'GT22PAT0075', 'GT22PAT0083'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_5(self):
        """ should not recognize two-digits short id"""
        pdf_text_content = 'GT22PAT0065 71 75 83 FTN PAYMENT'
        self.assertEqual(['GT22PAT0065'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_6(self):
        """ should ignore short id before long id"""
        pdf_text_content = '0071 GT22PAT0065 0075 0083 FTN PAYMENT'
        self.assertEqual(['GT22PAT0065', 'GT22PAT0075', 'GT22PAT0083'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_7(self):
        """ different years"""
        pdf_text_content = 'GT22PAT0065 071 075 GT21PAT0001 083 FTN PAYMENT'
        self.assertEqual(['GT22PAT0065', 'GT22PAT0071', 'GT22PAT0075', 'GT21PAT0001', 'GT21PAT0083'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_8(self):
        pdf_text_content = 'GT21PAT0370KZ GT21PAT0480EK FTN PAYMENT'
        self.assertEqual(['GT21PAT0370KZ', 'GT21PAT0480EK'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))

    def test_get_gt_order_id_list_form_pdf_text_9(self):
        pdf_text_content = 'GT22PAT0025DV GT22PAT0356LCU FTN PAYMENT'
        self.assertEqual(['GT22PAT0025DV', 'GT22PAT0356LCU'], PDFMiner.get_gt_order_id_list_form_pdf_text(pdf_text_content=pdf_text_content))



if __name__ == '__main__':
    unittest.main()
