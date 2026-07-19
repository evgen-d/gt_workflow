# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
import io
import json
import os
import os.path as path
import shutil
import unittest

from gt_process_manager.gt_basic.gt_document import GtBankDEBTDocument, GtEDDocument, GtPassBlockedDocument
from gt_process_manager.gt_basic.gt_order import GtOrder
# to run a single test:
# py -m unittest gt_process_manager.gt_pdf_processor.tests.test_gt_pdf_processor.TestPDFProcessor.test_SC_swift_1
from gt_process_manager.gt_order_table.gt_order_table_data_fetcher import create_excel_fetcher
from gt_process_manager.gt_pdf_processor.gt_pdf_processor import PDFProcessor, PDFDocument, PDFDocumentToPrint, PDFDocumentToCopy, PDFPage


class TestPDFProcessor(unittest.TestCase):
    output_dir = path.abspath(path.join(path.dirname(__file__), './test_output'))

    # ⇉⇉⇉ service methods ⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇
    @classmethod
    def make_abspath_for_test_pdf(cls, pdf_filename: str):
        return path.abspath(path.join(path.dirname(__file__), f'./pdf_test_files/{pdf_filename}'))

    @staticmethod
    def clear_folder(folder: str):
        if os.path.exists(folder):
            for filename in os.listdir(folder):
                file_path = os.path.join(folder, filename)
                if (os.path.isfile(file_path) or os.path.islink(file_path)) and filename != '.gitkeep':
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)

    @classmethod
    def setUpClass(cls):
        test_local_order_table_path = path.abspath(path.join(path.dirname(__file__), f'./order_reader_test_files/test_order_table.xlsx'))
        test_onedrive_order_table_path = path.abspath(path.join(path.dirname(__file__), f'./order_reader_test_files/test_order_table2.xlsx'))
        cls.fetcher = create_excel_fetcher(local_gt_order_table_filepath=test_local_order_table_path,
                                           onedrive_gt_order_table_filepath=test_onedrive_order_table_path)
        with open(path.abspath(path.join(path.dirname(__file__), '../config', 'gt_config.json')), 'r', encoding='utf-8') as fp:
            config = json.load(fp)
        cls.passwords = config['pdf']['passwords']

        # creating dir for testing
        if not os.path.exists(cls.output_dir):
            os.makedirs(cls.output_dir)

        # clearing it just in case something was left
        cls.clear_folder(cls.output_dir)

    def setUp(self) -> None:
        self.pdf_processor = PDFProcessor(order_data_fetcher=self.fetcher, password_list=self.passwords)

    def tearDown(self):
        self.clear_folder(self.output_dir)
        del self.pdf_processor

    # ⇉⇉⇉ tests ⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇⇇
    def test_merge_orders_1(self):
        order1 = GtOrder(gt_order_id='GT00PAT0001', supplier_order_id='AAA', supplier_name='AAA')
        order2 = GtOrder(container_no='BBB', seal_no='BBB')

        merged_order = self.pdf_processor._merge_orders(primary_order=order1, secondary_order=order2)
        fixture_order = GtOrder(gt_order_id='GT00PAT0001', supplier_name='AAA', supplier_order_id='AAA',
                                base_name='AAA_AAA_GT00PAT0001', container_no='BBB', seal_no='BBB')
        self.assertEqual(fixture_order, merged_order)

    def test_merge_orders_2(self):
        order1 = GtOrder(gt_order_id='GT00PAT0001', supplier_order_id='AAA', supplier_name='AAA')
        order2 = GtOrder(supplier_order_id='BBB', container_no='BBB', seal_no='BBB')

        merged_order = self.pdf_processor._merge_orders(primary_order=order1, secondary_order=order2)
        fixture_order = GtOrder(gt_order_id='GT00PAT0001', supplier_name='AAA', supplier_order_id='AAA',
                                base_name='AAA_AAA_GT00PAT0001', container_no='BBB', seal_no='BBB')
        self.assertEqual(fixture_order, merged_order)

    def test_merge_orders_3(self):
        order1 = GtOrder(container_no='MS0111', seal_no='0021', net_weight='21')
        order2 = GtOrder(gt_order_id='GT00PAT0001', supplier_name='ZELO', supplier_order_id='K100000', client_order_id='Z1-21')

        merged_order = self.pdf_processor._merge_orders(primary_order=order1, secondary_order=order2)
        fixture_order = GtOrder(gt_order_id='GT00PAT0001', supplier_name='ZELO', supplier_order_id='K100000', client_order_id='Z1-21',
                                base_name='ZELO_K100000_GT00PAT0001_Z1-21', container_no='MS0111', seal_no='0021', net_weight='21')
        self.assertEqual(fixture_order, merged_order)

    def test_complete_order_info_from_excel_general_method_1(self):
        """Normal order"""
        order1 = GtOrder(gt_order_id='GT21PAT0001')
        document1 = GtBankDEBTDocument(base_order=order1, document_type='SC DEBT', bank_suffix='SC')
        processed_documents = self.pdf_processor._complete_order_info_from_excel_general_method(document1)
        fixture_documents = [GtBankDEBTDocument(base_order=GtOrder(gt_order_id='GT21PAT0001', supplier_name='OTS', supplier_order_id='SGTC20210101A',
                                                                   client_order_id='ES12-21', base_name='OTS_SGTC20210101A_GT21PAT0001_ES12-21',
                                                                   container_no='TGBU5820970'), document_type='SC DEBT',
                                                document_filename='UNKNOWN_PAYMENT_OTS_SGTC20210101A_GT21PAT0001_ES12-21_SC_DA.pdf',
                                                payment_type='UNKNOWN_PAYMENT', bank_name='unknown', bank_suffix='SC', amount_str='USD 8.88')]
        self.assertEqual(fixture_documents, processed_documents)

    def test_complete_order_info_from_excel_general_method_2(self):
        """this gt_order_id should yield two GT orders"""
        order1 = GtOrder(gt_order_id='GT21PAT0618')
        document1 = GtBankDEBTDocument(base_order=order1, document_type='SC DEBT', bank_suffix='SC')
        processed_documents = self.pdf_processor._complete_order_info_from_excel_general_method(document1)
        fixture_documents = [GtBankDEBTDocument(base_order=GtOrder(gt_order_id='GT21PAT0618', supplier_name='SILEN', supplier_order_id='SLZW00901',
                                                                   client_order_id='-', base_name='SILEN_SLZW00901_GT21PAT0618_-'),
                                                document_type='SC DEBT', _document_file_extension='.pdf',
                                                document_filename='UNKNOWN_PAYMENT_SILEN_SLZW00901_GT21PAT0618_-_SC_DA.pdf',
                                                payment_type='UNKNOWN_PAYMENT', bank_name='unknown', bank_suffix='SC', amount_str='USD 8.88')]
        self.assertEqual(fixture_documents, processed_documents)

    def test_complete_order_info_from_excel_general_method_3(self):
        """this gt_order_id should yield no GT orders"""
        order1 = GtOrder(gt_order_id='GT88PAT8888')
        document1 = GtBankDEBTDocument(base_order=order1, document_type='SC DEBT', bank_suffix='SC')
        processed_documents = self.pdf_processor._complete_order_info_from_excel_general_method(document1)
        fixture_documents = [GtBankDEBTDocument(base_order=GtOrder(gt_order_id='GT88PAT8888'),
                                                document_type='SC DEBT', _document_file_extension='.pdf', document_filename='UNKNOWN_PAYMENT_unknown_SC_DA.pdf',
                                                payment_type='UNKNOWN_PAYMENT', bank_name='unknown', bank_suffix='SC', amount_str='USD 8.88')]
        self.assertEqual(fixture_documents, processed_documents)

    def test_prepare_output_docs_1(self):
        """some random bank document"""
        mock_page = io.BytesIO()
        gt_doc1 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'))
        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[PDFPage(documents=[gt_doc1], page_file_object=mock_page)])

        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page])]
        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_2(self):
        """two pages, both_ED, same order_id"""
        mock_page = io.BytesIO()

        gt_doc1 = GtEDDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='ED')
        gt_doc2 = GtEDDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='ED')

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[
            PDFPage(documents=[gt_doc1], page_file_object=mock_page),
            PDFPage(documents=[gt_doc2], page_file_object=mock_page)])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page, mock_page])]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_3(self):
        """two pages, both_ED, different order_id"""
        mock_page = io.BytesIO()

        gt_doc1 = GtEDDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='ED')
        gt_doc2 = GtEDDocument(base_order=GtOrder(gt_order_id='BBB', supplier_order_id='zzz', supplier_name='GGG'), document_type='ED')

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[
            PDFPage(documents=[gt_doc1], page_file_object=mock_page),
            PDFPage(documents=[gt_doc2], page_file_object=mock_page)])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1_page_0.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page]),
                               PDFDocumentToPrint(document=gt_doc2, original_pdf_name='doc1_page_1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page]),
                               ]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_4(self):
        """four pages, all different orders"""
        mock_page1 = io.BytesIO()
        mock_page2 = io.BytesIO()
        mock_page3 = io.BytesIO()
        mock_page4 = io.BytesIO()

        gt_doc1 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc2 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='BBB', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc3 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='CCC', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc4 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='DDD', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[
            PDFPage(documents=[gt_doc1], page_file_object=mock_page1),
            PDFPage(documents=[gt_doc2], page_file_object=mock_page2),
            PDFPage(documents=[gt_doc3], page_file_object=mock_page3),
            PDFPage(documents=[gt_doc4], page_file_object=mock_page4),
        ])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1_page_0.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc2, original_pdf_name='doc1_page_1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page2]),
                               PDFDocumentToPrint(document=gt_doc3, original_pdf_name='doc1_page_2.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page3]),
                               PDFDocumentToPrint(document=gt_doc4, original_pdf_name='doc1_page_3.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page4]),
                               ]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_5(self):
        """one page, but one page has 3 orders"""
        mock_page1 = io.BytesIO()

        gt_doc1 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc2 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='BBB', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc3 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='CCC', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[
            PDFPage(documents=[gt_doc1, gt_doc2, gt_doc3], page_file_object=mock_page1),
        ])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc2, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc3, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1])
                               ]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_6(self):
        """two page, but one page has 3 orders, another 2 orders"""
        mock_page1 = io.BytesIO()
        mock_page2 = io.BytesIO()

        gt_doc1 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='AAA', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc2 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='BBB', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc3 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='CCC', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc4 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='DDD', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')
        gt_doc5 = GtBankDEBTDocument(base_order=GtOrder(gt_order_id='EEE', supplier_order_id='zzz', supplier_name='GGG'), document_type='SC Debit')

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/', pages=[
            PDFPage(documents=[gt_doc1, gt_doc2, gt_doc3], page_file_object=mock_page1),
            PDFPage(documents=[gt_doc4, gt_doc5], page_file_object=mock_page2),

        ])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToPrint(document=gt_doc1, original_pdf_name='doc1_page_0.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc2, original_pdf_name='doc1_page_0.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc3, original_pdf_name='doc1_page_0.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page1]),
                               PDFDocumentToPrint(document=gt_doc4, original_pdf_name='doc1_page_1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page2]),
                               PDFDocumentToPrint(document=gt_doc5, original_pdf_name='doc1_page_1.pdf', original_pdf_folder_filepath='c:/test/',
                                                  page_files_objects=[mock_page2])
                               ]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_prepare_output_docs_7(self):
        """one page, but password blocked"""
        mock_page = io.BytesIO()

        gt_doc1 = GtPassBlockedDocument(base_order=GtOrder())

        pdf_doc = PDFDocument(filename='doc1.pdf', folder_filepath='c:/test/',
                              password_encrypted=True,
                              pages=[PDFPage(documents=[gt_doc1], page_file_object=mock_page)])

        # should produce one document with two page_files
        desired_output_docs = [PDFDocumentToCopy(document=gt_doc1, original_pdf_name='doc1.pdf', original_pdf_folder_filepath='c:/test/')]

        pdf_to_print_docs = self.pdf_processor._prepare_output_docs(pdf_doc)
        self.assertEqual(desired_output_docs, pdf_to_print_docs)

    def test_simple_one_page_pdf(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('AB_SWIFT_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_XINGYUE_XYZYH200423_GT20PAT0056_XY3-20_AL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_two_pages_pdf(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BANK_batch_3_two_pages.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['COMMISSION_unknown_SC_DA.pdf', 'COMMISSION_unknown_SC_DA_1.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_five_pages_pdf(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BANK_batch_2_five_pages.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_JINGTAI_JN1-21_GT21PAT0213_JN1-21_SC_CA.pdf',
                             'PAYMENT_LASTON_PO2009080A_GT20PAT0302_LS25-21_SC_CA.pdf',
                             'PAYMENT_LASTON_PO2009083A_GT20PAT0310_LS27-21_SC_CA.pdf',
                             'PAYMENT_unknown_SC_CA.pdf',
                             'PREPAYMENT_XINGYUE_XYZYH210430-6XY21_GT21PAT0189_XY6-21_SC_CA.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_unknown_password_pdf(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BANK_batch_4_pass_unknown.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Password Blocked Document.pdf']
        self.assertEqual(fixture_file_list, result_list)

    # ・・・・・・・・・・ bank documents ・・・・・・・・・・
    def test_AB_swift_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('AB_SWIFT_1_double.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BALANCE_PAYMENT_OTS_SGTC20210303C_GT21PAT0050_ES19-21_OTS_AL.pdf',
                             'BALANCE_PAYMENT_OTS_SGTC20210317B_GT21PAT0077_ES21-21_OTS_AL.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_AB_swift_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('AB_SWIFT_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_BELTEN_BT20201217_GT20PAT0473_BT6-21_AL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_AB_swift_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('AB_SWIFT_8.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PREPAYMENT_WEIMA_RU-WMX21-076_GT21PAT0630_AL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_TN_swift_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_YANZHI_RS001-22_GT21PAT0332_YN1-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_POTERE_21HY297_GT21PAT0375_PTP2-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_POTERE_21HY338_GT21PAT0491DV_PTP7-22DV_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_BELTEN_BT20210712_GT21PAT0292DV_BT2-22_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_YANZHI_RS003-22_GT21PAT0334_YN3-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_QIANJIANG_QJ20210166_GT21PAT0443_QN1-22_BELTEN_POTERE_YANZHI_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_TN_swift_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_YANZHI_RS001-22_GT21PAT0332_YN1-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_POTERE_21HY297_GT21PAT0375_PTP2-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_POTERE_21HY338_GT21PAT0491DV_PTP7-22DV_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_BELTEN_BT20210712_GT21PAT0292DV_BT2-22_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_YANZHI_RS003-22_GT21PAT0334_YN3-22_BELTEN_POTERE_QIANJIANG_YANZHI_TN.pdf',
                             'PAYMENT_QIANJIANG_QJ20210166_GT21PAT0443_QN1-22_BELTEN_POTERE_YANZHI_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_TN_swift_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_ESTAR (ZHENXING)_ZY21P003_GT21PAT0205_ESV1.2-21_XINGYUE_TN.pdf',
                             'PAYMENT_XINGYUE_XYZYH210721-3XY22_GT21PAT0302_XY3-22_ESTAR (ZHENXING)_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_TN_swift_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_BELTEN_BT20211014_GT21PAT0596KZ_BT12-22KZ_JINGTAI_OUTE_TN.pdf',
                             'PREPAYMENT_OUTE_2021082602PatriotKZ_GT21PAT0484KZ_BELTEN_JINGTAI_TN.pdf',
                             'PAYMENT_JINGTAI_JN46-22KZ_GT21PAT0574KZ_JN46-22KZ_BELTEN_OUTE_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_TN_swift_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BALANCE_PAYMENT_ABKS_QTT20211221_GT21PAT0689_AB17-22_JINGTAI_LASTON_OTS_TN.pdf',
                             'BALANCE_PAYMENT_OTS_SGTC20210729A_GT21PAT0396_OT6-22_ABKS_JINGTAI_LASTON_OTS_TN.pdf',
                             'PAYMENT_JINGTAI_JN5-22_GT21PAT0405_JN5-22_ABKS_JINGTAI_LASTON_OTS_TN.pdf',
                             'PAYMENT_JINGTAI_JN8-21_GT21PAT0220_JN8-21_ABKS_JINGTAI_LASTON_OTS_TN.pdf',
                             'PAYMENT_LASTON_PO2009022A_GT20PAT0260_LSP4-21_ABKS_JINGTAI_LASTON_OTS_TN.pdf',
                             'PAYMENT_LASTON_PO2107035A_GT21PAT0345_LS3-22_ABKS_JINGTAI_LASTON_OTS_TN.pdf',
                             'PAYMENT_OTS_SGTC20210908F_GT21PAT0509_OT14-22_ABKS_JINGTAI_LASTON_OTS_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_TN_swift_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_6.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_POTERE_21HY386_GT21PAT0597KZ_PTP8-22KZ_TN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_TN_swift_7(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_7.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PREPAYMENT_BELTEN_BT20211209_GT21PAT0681_BT13-22_TN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_TN_swift_8(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_8.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_BELTEN_BT20211210_GT21PAT0682_BT14-22_BENYU_JINGTAI_TN.pdf',
                             'PAYMENT_BENYU_BY21-191PAT0907_GT21PAT0542_BELTEN_JINGTAI_TN.pdf',
                             'PAYMENT_JINGTAI_JN23-22_GT21PAT0423_JN23-22_BELTEN_BENYU_JINGTAI_TN.pdf',
                             'PAYMENT_JINGTAI_JN32-22_GT21PAT0432_JN32-22_BELTEN_BENYU_JINGTAI_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)

    def test_TN_swift_9(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('TN_SWIFT_9.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_POTERE_21HY272_GT21PAT0305_PTG3-22_POTERE_TN.pdf',
                             'PAYMENT_POTERE_21HY273_GT21PAT0306_PTG4-22_POTERE_TN.pdf',
                             'PAYMENT_POTERE_21HY274_GT21PAT0307_PTG5-22_POTERE_TN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)

    def test_FN_swift_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_1_multipage.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_FEIDA_FD20210720P-3_GT21PAT0494KZ_FD4-22KZ_FN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FN_swift_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_JINGTAI_JN14-21_GT21PAT0226_JN14-21_JINGTAI_XINGYUE_FN.pdf',
                             'PAYMENT_XINGYUE_XYZYH210902-4XY22_GT21PAT0495DV_XY4-22DV_JINGTAI_FN.pdf',
                             'PAYMENT_JINGTAI_JN6-21_GT21PAT0218_JN6-21_JINGTAI_XINGYUE_FN.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_FN_swift_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_JINGTAI_JN13-21_GT21PAT0225_JN13-21_FN.pdf']
        self.assertEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_FN_swift_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_4_multipage.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_LEIMING_LMW2-21_GT21PAT0282_LMW2-21_FN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FN_swift_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_POTERE_21HY270_GT21PAT0303_PTG1-22_FN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FN_swift_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FN_SWIFT_6.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_POTERE_21HY339_GT21PAT0492DV_PTG8-22DV_FN.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_swift_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_SWIFT_1_double.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_LASTON_PO2009071A_GT20PAT0293_LS16-21_LASTON_SC.pdf',
                             'PAYMENT_LASTON_PO2009072A_GT20PAT0294_LS17-21_LASTON_SC.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_SC_swift_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_SWIFT_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_LUXI_RUGT20210122_GT21PAT0017_LX4-21_SC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_credit_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_CREDIT_ADV_1_double.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BALANCE_PAYMENT_OTS_SGTC20210303C_GT21PAT0050_ES19-21_OTS_SC_CA.pdf',
                             'BALANCE_PAYMENT_OTS_SGTC20210317B_GT21PAT0077_ES21-21_OTS_SC_CA.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_SC_credit_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_CREDIT_ADV_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_BELTEN_BT20210427_GT21PAT0066_BT16-21_SC_CA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_credit_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_CREDIT_ADV_3_no_order.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_unknown_SC_CA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PREPAYMENT_KENDE_KD-PI2021-16A027_GT21PAT0188_KD4-21_SC_DA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_1_double.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_BELTEN_BT20210427_GT21PAT0066_BT16-21_BELTEN_SC_DA.pdf',
                             'PAYMENT_BELTEN_BT20210428_GT21PAT0067_BT17-21_BELTEN_SC_DA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_2_multiorder.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BALANCE_PAYMENT_OTS_SGTC20210317A_GT21PAT0076_ES20-21_OTS_SC_DA.pdf',
                             'BALANCE_PAYMENT_OTS_SGTC20210317B_GT21PAT0077_ES21-21_OTS_SC_DA.pdf',
                             'BALANCE_PAYMENT_OTS_SGTC20210317C_GT21PAT0078_ES22-21_OTS_SC_DA.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_SC_debit_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_COM_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['COMMISSION_unknown_SC_DA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_not_com.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_unknown_SC_DA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_4_weird.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Unknown Document.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_SC_debit_7(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('SC_DEBIT_ADV_5_no_payment_type.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_JINGTAI_JN15-21_GT21PAT0239_JN15-21_SC_DA.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_credit_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_CREDIT_ADV_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PREPAYMENT_ZHANLI_ZLWM001_GT20PAT0178_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_credit_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_CREDIT_ADV_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_ESTAR (TOSFL)_ZY19P015_GT20PAT0004_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_credit_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_CREDIT_ADV_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_ESTAR (TOSFL)_ZY19P016_GT20PAT0005_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_ESTAR (TOSFL)_ZY19P015_GT20PAT0004_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_ESTAR (TOSFL)_ZY19P016_GT20PAT0005_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_ZHANLI_ZLWM001_GT20PAT0178_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_OO POWER (HUSTIL)_OORU2002709_GT20PAT0013_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_SAFUN_19SV-ML1012-2_GT20PAT0001_BOC.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOC_debit_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOC_DEBIT_ADV_6.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['UNKNOWN_PAYMENT_unknown_BOC.pdf']  # this is 2019's order
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_WEIMA_TEST1_GT22PAT0065_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST2_GT22PAT0071_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST3_GT22PAT0075_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST4_GT22PAT0083_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST5_GT22PAT0085_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST6_GT22PAT0087_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST7_GT22PAT0102_WEIMA_BOS.pdf',
                             'PAYMENT_WEIMA_TEST8_GT22PAT0103_WEIMA_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_LEIMING_LMW2-21_GT21PAT0282_LMW2-21_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_OO POWER (HUSTIL)_OORU2109781_GT21PAT0496_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_OO POWER (HUSTIL)_OORU2106750-62 KZ_GT21PAT0370KZ_unknown_BOS.pdf', 'PAYMENT_unknown_unknown_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_OULIGEN-BOCHAO_TEST1_GT22PAT0025DV_TEST_BOS.pdf',
                             'PAYMENT_TEST_TEST9_GT22PAT0356LCU_TST-1_OULIGEN-BOCHAO_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_6.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BALANCE_PAYMENT_unknown_unknown_BOS.pdf', 'BALANCE_PAYMENT_unknown_unknown_BOS_1.pdf',
                             'BALANCE_PAYMENT_unknown_unknown_BOS_2.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_BOS_debit_7(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('BOS_DEBIT_ADV_7.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['PAYMENT_OO POWER (HUSTIL)_OORU2109771_GT21PAT0536_BOS.pdf']
        self.assertEqual(fixture_file_list, result_list)

    # ・・・・・・・・・・ logistics documents ・・・・・・・・・・
    def test_ALLIANCE_bl_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_1_secretly_double.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['(±)OO POWER (HUSTIL)_OORU2002709_GT20PAT0013_GESU6728180_BL.pdf',
                             '(±)SAFUN_19SV-ML1012-2_GT20PAT0001_GESU6728180_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_bl_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['TZWD_20ZPA05_GT21PAT0246_MSKU0065440_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_bl_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_2_err.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['unknown_FESU5213532_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_bl_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_3_no_logo.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Unknown Document.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_bl_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['JINGTAI_JN9-21_GT21PAT0221_JN9-21_MRKU4016143_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_tlx_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_TELEX_COPY_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BELTEN_BT20210120_GT21PAT0014_MRSU3250714_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_tlx_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_TELEX_COPY_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BELTEN_BT20201202_GT20PAT0452_BT3.1-21D_TCKU6886617_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_tlx_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_TELEX_COPY_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['LASTON_PO2009018A_GT21PAT0009_LSW2-21_HASU5076345_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_tlx_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_TELEX_COPY_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['ABKS_QTT20210422_GT21PAT0123_AB18-21_MRKU2548384_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ALLIANCE_tlx_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_TELEX_COPY_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['POTERE_21HY090_GT21PAT0070_PTG7-21_MSMU5347386_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_bl_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_BL_COPY_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['OTS_SGTC20201120A_GT20PAT0225_ES4-21_XINU8194602_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_bl_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_BL_COPY_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['POTERE_20HY374_GT20PAT0235_PTP1-21_SUDU6573647_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_bl_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_BL_ORIGINAL_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['XINGYUE_XYZYH200423_GT20PAT0056_XY3-20_ECMU1687352_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_bl_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_BL_ORIGINAL_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['YISILUN_YSL202103120002_GT21PAT0058_TNZU4008787_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_bl_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_BL_ORIGINAL_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['YISILUN_YSL202103120001_GT21PAT0057_TNZU4021372_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BELTEN_BT20201107_GT20PAT0426_FFAU3511938_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['HENGDA_DH202008_GT20PAT0392_MSMU5160292_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_3_secretly_double.pdf'),
                                       output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['(±)STRONG TOOLS_PAT20201019_GT20PAT0406_CH1-21_MVIU0028030_TL_BL.pdf',
                             '(±)YANZHI_RS002-21_GT20PAT0410_YN2-21_MVIU0028030_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['KENDE_KD-PI2020-16A094_GT21PAT0116_KD3-21_MEDU3726617_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_5.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['KEMA_CK05P21005Y_GT21PAT0092_KMC5-21_SUDU6809347_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_FUGUI_tlx_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('FUGUI_TELEX_COPY_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['(±)ESTAR (JINDU)_ZY20P014-1_GT20PAT0045-1_ESV2-20_MRKU9388190_TL_BL.pdf',
                             '(±)ESTAR (JINDU)_ZY20P062_GT20PAT0380_ESV3-20_MRKU9388190_TL_BL.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_YITONG_bl_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_BL_COPY_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['OTS_SGTC20210728D_GT21PAT0394_OT4-22_NVKU4515482_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_bl_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_BL_COPY_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['ESTAR (ZHENXING)_ZY21P003_GT21PAT0205_ESV1.2-21_MRKU9237126_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_bl_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_BL_COPY_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['MEIXIN_JM210507P5-2_GT21PAT0212_MX4-21_MRSU5375583_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_bl_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_BL_ORIGINAL_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['LASTON_PO2105009A_GT21PAT0210_LSW8-21_TNZU4022002_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_bl_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_BL_ORIGINAL_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['unknown_HYJU1043114_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_tlx_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_TELEX_1.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['LASTON_PO2105009A_GT21PAT0210_LSW8-21_TNZU4022002_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_tlx_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_TELEX_2.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['LUXI_RUGT20210318B_GT21PAT0083_LXС14-21_NVKU4516093_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_YITONG_tlx_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('YTONG_TELEX_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['LUXI_RUGT20210318A_GT21PAT0082_LXС13-21_NVKU4515477_TL_BL.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_1(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_1_(same cont as 2).pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['OO POWER (HUSTIL)_OORU2002709_GT20PAT0013_OORU2002709_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_2(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_2_(same cont as 1).pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['SAFUN_19SV-ML1012-2_GT20PAT0001_GESU6728180_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_3(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_3.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['ABKS_QTT20210503_GT21PAT0192_AB24-21_TRZU1002381_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_4(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_4.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['ABKS_QTT20210504_GT21PAT0195_AB25-21_TNZU4011625_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_5(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_5_err_supl_id.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BENYU_BY20-366PA1212_GT21PAT0015_MSKU0381582_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_6(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_6_qingdao_customs.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Unknown Document.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_7(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_7.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['JINGTAI_JN3-21_GT21PAT0215_JN3-21_TNZU4002562_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_8(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_8_multi.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['(±)LASTON_RUS018-21004B_GT21PAT0209_LSW7-21_TRZU1001554_ED.pdf',
                             '(±)LASTON_RUS018-21004B_GT21PAT0578_LSW7.2-21_TRZU1001554_ED.pdf',
                             '(±)NEW CHANCE_RUS018-21004B_GT21PAT0479_NC5.1-21_TRZU1001554_ED.pdf']
        self.assertCountEqual(fixture_file_list, result_list)  # on Linux result comes out in a different order

    def test_ed_9(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_9.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['OTS_DM21F84HH31064RF_GT21PAT0394_OT4-22_NVKU4515482_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_10(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_10_unknown.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['OTS_DM21F84HH31191RF_GT21PAT0509_OT14-22_HASU4426840_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_11(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_11_multi-page.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['unknown_CMAU7030763_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_12(self):
        """this is one value from merged cell"""
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_12_ESCO.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['E-STAR (TIANHUI, ANDA, LANGYUAN)_ZY20P078_GT20ESCO0002_OOLU2120669_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_13(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_13.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['ABKS_TZQTV20201125_GT20PAT0443_AB11-21_MRKU2129412_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_14(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_14.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['BELTEN_BT20211014_GT21PAT0596KZ_BT12-22KZ_WSDU4943430_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_15(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_15_qingdao_customs.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Unknown Document.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_16(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_16.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['unknown_TNZU4006640_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_17(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_17_two_pages.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Unknown Document.pdf', 'WEIMA_RU-WMX21-035_GT21PAT0163_CNCU5505538_ED.pdf']
        self.assertCountEqual(fixture_file_list, result_list)

    def test_ed_18(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_18.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['Z-MONDAY_XLL210616C_GT21PAT0266_MRKU5789810_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    def test_ed_19(self):
        self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ED_19.pdf'), output_directory_path=self.output_dir)
        result_list = os.listdir(self.output_dir)
        fixture_file_list = ['unknown_TCLU0687214_ED.pdf']
        self.assertEqual(fixture_file_list, result_list)

    # def test_output_1(self):
    #     report = self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('AB_SWIFT_3.pdf'), output_directory_path=self.output_dir)
    #     fixture_str = "Found 1 .pdf files:\n"\
    #                   "File Name                                         Document Type    GT Order ID   Suggested File Name\n"\
    #                   "----------------------------------------------------------------------------------------------------\n"\
    #                   "AB_SWIFT_3.pdf                                    AB SWIFT         GT20PAT0473   PAYMENT BELTEN_BT20201217_GT20PAT0473_BT6-21 AB SWIFT.pdf\n"
    #     self.assertEqual(fixture_str, report.__str__())
    #
    # def test_output_2(self):
    #     report = self.pdf_processor.process_pdf(source_pdf_filepath=self.make_abspath_for_test_pdf('ALLIANCE_BL_COPY_6_secretly_double.pdf'),
    #                                             output_directory_path=self.output_dir)
    #     fixture_str = "Found 2 .pdf files:\n" \
    #                   "File Name                                         Document Type    GT Order ID   Suggested File Name\n" \
    #                   "----------------------------------------------------------------------------------------------------\n" \
    #                   "ALLIANCE_BL_COPY_6_secretly_double.pdf            ALNC BL Copy     GT20PAT0001   (±)SAFUN_19SV-ML1012-2_GT20PAT0001 BL.pdf\n" \
    #                   "ALLIANCE_BL_COPY_6_secretly_double.pdf            ALNC BL Copy     GT20PAT0013   (±)OO POWER (HUSTIL)_OORU2002709_GT20PAT0013 BL.pdf\n"
    #     self.assertEqual(fixture_str, report.__str__())


if __name__ == '__main__':
    unittest.main()
