# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_pdf_miners.py - this file contains a family of PDFMiners for all kinds of documents

   PDFMiner(ABC) - Base abstract class for PDF miners.
    ├── UnknownPDFMiner(PDFMiner) - Dummy miner for unknown types of documents.
    ├── BankPDFMiner(PDFMiner, ABC) - Abstract miner for SWIFT documents.
    │   ├── SCSwiftPDFMiner(SwiftPDFMiner) - Miner for Standard Chartered SWIFT slips.
    │   ├── ALSwiftPDFMiner(SwiftPDFMiner) - Miner for Alfa Bank SWIFT slips.
    │   ├── ALPoPDFMiner(SwiftPDFMiner) - Miner for Alfa Bank Payment Order slips.
    │   ├── TNSwiftPDFMiner(SwiftPDFMiner) - Miner for TINKOFF SWIFT slips.
    │   ├── SCCredPDFMiner(PDFMiner) - Miner for Standard Chartered Credit Advices.
    │   ├── SCDebtPDFMiner(PDFMiner) - Miner for Standard Chartered Debit Advices.
    │   ├── BOCSwiftCPDFMiner(PDFMiner) - Miner for Bank of China SWIFT slips type 1.
    │   ├── BOCSwiftDPDFMiner(PDFMiner) - Miner for Bank of China SWIFT slips type 2.
    │   ├── BOSSwiftRmbPDFMiner(BankPDFMiner) - Miner for Bank of Shanghai SWIFT slips (RMB).
    │   └── BOSSwiftUsdPDFMiner(BankPDFMiner) - Miner for Bank of Shanghai SWIFT slips (USD).
    ├── BLTLPDFMiner(PDFMiner, ABC) - Abstract miner for BL and TL documents.
    │   ├── BLPDFMiner(BLTLPDFMiner, ABC)
    │   │   ├── FuguiBLOriginalPDFMiner(BLPDFMiner) - Miner for Fugui BL ORIGINAL documents.
    │   │   ├── FuguiBLCopyPDFMiner(BLPDFMiner) - Miner for Fugui BL COPY documents.
    │   │   ├── AllianceBLCopyPDFMiner(BLPDFMiner) - Miner for Alliance BL COPY documents.
    │   │   └── YitongBLCopyPDFMiner(BLPDFMiner) - Miner for Yitong BL COPY and ORIGINAL documents.
    │   └── BLTLPDFMiner(BLTLPDFMiner, ABC)
    │       ├── FuguiBLTLOriginalPDFMiner(TLPDFMiner) - Miner for Fugui TELEX ORIGINAL documents.
    │       ├── FuguiBLTLCopyPDFMiner(TLPDFMiner) - Miner for Fugui TELEX ORIGINAL documents.
    │       ├── AllianceBLTLCopyPDFMiner(TLPDFMiner) - Miner for Alliance TELEX COPY documents.
    │       └── YitongBLTLCopyPDFMiner(TLPDFMiner) - Miner for Yitong TELEX documents.
    └── EDPDFMiner(PDFMiner) - Miner for ED documents.
"""
import copy
import re
from abc import ABC, abstractmethod
from typing import Type

import imagehash

from gt_process_manager.gt_basic.gt_document import GtDocument, GtUnknownDocument, GtBankDocument, GtBankSWIFTDocument, \
    GtBankCREDDocument, \
    GtBankDEBTDocument, GtBLDocument, GtBLTLDocument, GtEDDocument
from gt_process_manager.gt_basic.gt_order import GtOrder
from gt_process_manager.pdf_extractor.pdf_extractor import RawPDFPage


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
class PDFMiner(ABC):
    """Base class for PDF miners."""
    DOCUMENT_TYPE = 'basic'
    ORDER_SUBSTRING_PATTERN = r"((?:GT\d{2}(?:PAT|PATSP|ESCO)\d{4}(?:SP|KZ|KHAB|EK|EKB|DV|BR|RP|LCU|)(?:-|)\d?)(?:[, ]*\d{2,4})*)"
    GT_ID_PATTERN = r"(GT\d{2}(?:PAT|PATSP|ESCO)\d{4}(?:SP|KZ|KHAB|EK|EKB|DV|BR|RP|LCU|)(?:-|)\d?)"

    RECOGNIZED_PAYMENT_TYPES_DICT = {
        "PAYMENT": ['PAYMENT', 'PAY.', 'PAY', 'NRA PAYMENT', 'FTN PAYMENT', 'PAYMENT FTN PAYMENT'],  # list contain all possible spelling variations that can be found in a document
        "BALANCE_PAYMENT": ['BALANCE PAYMENT', 'BALANCE', 'BALANCE FTN PAYMENT', 'BALPAY'],
        "PREPAYMENT": ['PREPAYMENT', 'PREPAY'],
        "UNKNOWN_PAYMENT": []
    }

    @staticmethod
    def _regex_with_multigroup_return_not_none_as_list(pattern: str, string: str) -> list[str]:
        """ searches in string with regex that returns result in multiple groups
        and return not-none results as list """
        not_none_list = []
        for match in re.finditer(pattern, string):
            for g in match.groups():
                if g:
                    not_none_list.append(g)
        return not_none_list

    @classmethod
    def get_gt_order_id_list_form_pdf_text(cls, pdf_text_content: str) -> [str]:
        """
        Finds gt_order_id (like 'GT21PAT0001' within provided text string'.

        Args:
            pdf_text_content: str - text string

        Returns:
            List[str] - list of found gt_order_id or None
        """
        # regex here will catch:
        # GT21PAT0039
        # GT21PAT0597KZ
        # GT21PAT0597
        # GT20PAT0453KZ-3
        # GT21PAT0572EK
        # GT21PAT0480KHAB
        # GT21PAT0039-1
        # GT21PATSP0001
        # GT21PATSP0002-1
        # GT20ESCO0003
        # GT22PAT0065 071 075 083 FTN PAYMENT

        ret_list: list[str] = []

        # first, lets just find string with order ids, in order not to use regex on some random junk numbers in pdf document
        substrings = re.findall(pattern=cls.ORDER_SUBSTRING_PATTERN, string=pdf_text_content)
        if not substrings:
            return None

        for substring in substrings:
            gt_short_id_pattern = r"([\d]{3,4})"
            gt_order_pattern_with_short_order_id_pattern = r"lpat|spat".replace('lpat', cls.GT_ID_PATTERN).replace('spat', gt_short_id_pattern)
            gt_id_list = cls._regex_with_multigroup_return_not_none_as_list(pattern=gt_order_pattern_with_short_order_id_pattern, string=substring)
            if len(gt_id_list):
                last_full_id = None  # full id like GT21PAT0597
                for gt_id in gt_id_list:
                    if re.match(pattern=cls.GT_ID_PATTERN, string=gt_id):
                        ret_list.append(gt_id)
                        last_full_id = gt_id
                    else:
                        # this case for short id, like 071, should substitute last n digits in last_full_id with it
                        if last_full_id is not None:
                            new_id = last_full_id.replace(last_full_id[len(last_full_id) - len(gt_id):], gt_id)
                            ret_list.append(new_id)
            else:
                return None
        return ret_list

    @classmethod
    def _check_imagehash_list(cls, input_imagehash_list: [str], signatures_list: [[str]], tolerance: int) -> bool:
        """
        Function checks if hashes form input_imagehash_list match with any signature_list from signatures_list.

        Args:
            input_imagehash_list: input list of hashes
            signatures_list: list of lists of hashes to compare with
            tolerance: tolerance (matches if if signature_list entry - input_imagehash_list entry < tolerance)

        Returns:
            True if input_imagehash_list matches with at least one signature_list

        """
        matches: [bool] = []
        for signature_list in signatures_list:
            if len(signature_list) != len(input_imagehash_list):
                # image hashes len mismatch is a damn good sign that this signature doesn't contain what we are checking against
                # note: however signatures_list can have signatures of unequal size
                continue
            for signature in signature_list:
                for img_hash in input_imagehash_list:
                    difference = imagehash.hex_to_hash(signature) - imagehash.hex_to_hash(img_hash)
                    if difference < tolerance:
                        matches.append(True)
                        break
        return True if all(matches) and len(matches) else False

    @classmethod
    @abstractmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by a child of this particular class.

        Args:
            pdf_text_content: text string
            image_hash_list - list of first N chars of image data
        -
        Returns:
            True if class is suitable for parsing of this type of pdf
        """
        pass

    @abstractmethod
    def mine_pdf(self, pdf_text_content: str) -> [GtDocument]:
        """
        Mines text string extracted from the pdf and returns tuple or (PAYMENT_TYPE, ORDER_ID).
        For example: ('PAYMENT', 'GT21PAT0017'), or ('PREPAYMENT', 'GT21PAT0003')

        Args:
            pdf_text_content: str - text string

        Returns:
            (str, str): (PAYMENT_TYPE, ORDER_ID)
        """
        pass


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class UnknownPDFMiner(PDFMiner):
    """Dummy miner for unknown types of documents."""
    DOCUMENT_TYPE = 'Unknown Document'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """ Dummy test. Always return True"""
        return True

    def mine_pdf(self, pdf_text_content: str) -> [GtUnknownDocument]:
        """Returns 'Unknown Document' with list of one empty order."""
        doc_list: [GtUnknownDocument] = [GtUnknownDocument(base_order=GtOrder(), document_type=self.DOCUMENT_TYPE)]
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BankPDFMiner(PDFMiner, ABC):
    """
    Abstract miner for SWIFT documents.
    As of now, both Standard Chartered and Alfa Bank documents can use mine_swift_pdf function.
    """
    DOCUMENT_TYPE = ''

    def get_payment_groups(self, pdf_text_content: str, backwards_search: bool = False) -> dict:
        """
        Function splits provided string into a dict, containing 'PAYMENT_TYPE': 'LINE WITH GT ORDER NUMBERS'

        Args:
            pdf_text_content:
            backwards_search: if True, will make payment_type_dict with text BEFORE payment type keyword (normal is AFTER)

        Args:
        pdf_text_content: str - text content of a PDF file to search order-related data in

        Returns:
            dict - e.g. {'PAYMENT': , 'UNDER THE CONTR. 10/12/2020 -GTKZ DD 10/12/20 ON CI GT21PAT0574KZ GT21PAT0596KZ',
                         'BALANCE PAYMENT': 'ON CIGT21PAT0484KZ FOR EQUIPMENTEQUIPMEN:71A:OURАО ТИНЬКОФФ'}

        """
        keyword_list_all = []
        for key, keyword_list in self.RECOGNIZED_PAYMENT_TYPES_DICT.items():
            keyword_list_all.extend(keyword_list)
        keyword_list_all = sorted(keyword_list_all, key=len, reverse=True)  # sorting to put longest keys first to make regex trigger on longest matches first
        regex = re.compile(f"({'|'.join(keyword_list_all)})")  # should be something like this: "(PAYMENT|PAY\.|BALANCE PAYMENT|PREPAYMENT)"

        result = re.split(regex, pdf_text_content)
        # result should be like this:
        # [
        #     'АО «ТИНЬКОФФ БАНК»ХУТОРСКАЯ 2-Я, 38А...',
        #     'PAYMENT',
        #     ' UNDER THE CONTR. 10/12/2020 -GTKZ DD 10/12/20 ON CI GT21PAT0574KZ GT21PAT0596KZ ',
        #     'PREPAYMENT',
        #     ' ON CIGT21PAT0484KZ FOR EQUIPMENTEQUIPMEN:71A:OURАО ТИНЬКОФФ'
        # ]

        payment_lines_dict = {}
        payment_lines = list()
        text_lines = list()
        for i, line in enumerate(result):
            line_is_payment_type = False
            for payment_type, payment_type_variations in self.RECOGNIZED_PAYMENT_TYPES_DICT.items():
                # comparing with recognized_payment_types_dict
                if line.strip() in payment_type_variations:
                    payment_lines.append(payment_type)
                    line_is_payment_type = True
                    break
            if not line_is_payment_type:
                text_lines.append(line)

        if backwards_search is False:
            for i, payment_line in enumerate(payment_lines):
                payment_lines_dict[payment_line] = text_lines[i+1]
        else:
            for i, payment_line in enumerate(payment_lines):
                payment_lines_dict[payment_line] = text_lines[i]

        if not payment_lines_dict:
            # this is in case if no payment type was found
            payment_lines_dict['UNKNOWN_PAYMENT'] = pdf_text_content

        return payment_lines_dict

    def mine_bank_pdf(self, document_class: type(GtBankDocument), pdf_text_content: str, suffix: str, backwards_search: bool = False) -> [Type[GtBankDocument]]:
        """
        This function is used for extracting info from all bank documents.
        Args:
            document_class: document class to create
            pdf_text_content: text content of pdf file
            suffix: suffix to add
            backwards_search: if True, will make payment_type_dict with text BEFORE payment type keyword (normal is for after)

        Returns:

        """
        # Note only gt_order_id is present in all bank documents

        doc_list: [type(GtBankDocument)] = []

        payment_type_dict = self.get_payment_groups(pdf_text_content, backwards_search=backwards_search)

        parsed_orders_list_payment_type = []  # ['PAYMENT', 'PAYMENT', 'BALANCE_PAYMENT', ...] , both parsed_orders_list should be equal size
        parsed_orders_list_order_id = []  # ['GT21PAT0001', 'GT21PAT0002', 'GT21PAT0003', ...]
        for payment_type, payment_line in payment_type_dict.items():
            gt_order_list = self.get_gt_order_id_list_form_pdf_text(payment_line)
            if gt_order_list is not None:
                for order in gt_order_list:
                    parsed_orders_list_payment_type.append(payment_type)
                    parsed_orders_list_order_id.append(order)
            else:
                # if no order for this payment groups, we still have to add PAYMENT to parsed_orders_list_payment_type
                # and None to parsed_orders_list_order_id
                # so in final result we will get something like this: 'PAYMENT_unknown_SC_CA.pdf'
                parsed_orders_list_payment_type.append(payment_type)
                parsed_orders_list_order_id.append(None)

        if parsed_orders_list_order_id:
            for i, gt_order_id in enumerate(parsed_orders_list_order_id):
                new_order = GtOrder(gt_order_id=gt_order_id)
                other_orders = copy.deepcopy(parsed_orders_list_order_id)
                other_orders.pop(i)
                other_orders = [GtOrder(gt_order_id=other_order_id) for other_order_id in other_orders]
                doc_list.append(document_class(base_order=new_order, related_orders=other_orders, payment_type=parsed_orders_list_payment_type[i],
                                               document_type=self.DOCUMENT_TYPE, bank_suffix=suffix))
        else:
            doc_list.append(document_class(base_order=GtOrder(), document_type=self.DOCUMENT_TYPE, bank_suffix=suffix))

        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class SCSwiftPDFMiner(BankPDFMiner):
    """
    Miner for Standard Chartered SWIFT slips.
    """
    DOCUMENT_TYPE = 'SC SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return True if '{1:F01SCBLCNSXASHA0000000000}{2:I103SCBLUS33XXXXN}' in pdf_text_content else False

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'SC')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class ALSwiftPDFMiner(BankPDFMiner):
    """Miner for Alfa Bank SWIFT slips."""
    DOCUMENT_TYPE = 'AL SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return True if "SWIFT-сообщение" in pdf_text_content else False

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'AL')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class ALPoPDFMiner(BankPDFMiner):
    """Miner for Alfa Bank Payment Order slips."""
    DOCUMENT_TYPE = 'AL PO'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return ":70: ИНФОРМАЦИЯ О ПЕРЕВОДЕ" in pdf_text_content or ":70: ИНФОРМАЦИЯ О ПЛАТЕЖЕ" in pdf_text_content

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        # we need to cut the piece of text with payment type from the pdf_text_content
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'AL_PO')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class FNSwiftPDFMiner(BankPDFMiner):
    """
    Miner for Finam SWIFT slips.
    """
    DOCUMENT_TYPE = 'FN SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['0АО "БАНК ФИНАМ"', 'Просим дебетовать'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        # for Finam documents gt_order_id can be found in two places - there are an additional file attachment part where contract is mentioned
        # we need to pass only the part with payment_type to avoid confusion for mine_bank_pdf
        str_with_payment_part = pdf_text_content.split('Прикрепленные файлы:')[0]
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, str_with_payment_part, 'FN')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class TNSwiftPDFMiner(BankPDFMiner):
    """Miner for TINKOFF SWIFT slips."""
    DOCUMENT_TYPE = 'TN SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return True if "АО «ТИНЬКОФФ БАНК»" in pdf_text_content else False

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'TN')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class SCCredPDFMiner(BankPDFMiner):
    """
    Miner for Standard Chartered Credit Advices.
    """
    DOCUMENT_TYPE = 'SC Credit'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['在渣打银行（中国）有限公司', 'CREDIT ADVICE'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankCREDDocument]:
        doc_list = self.mine_bank_pdf(GtBankCREDDocument, pdf_text_content, 'SC')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class SCDebtPDFMiner(BankPDFMiner):
    """
    Miner for Standard Chartered Credit Advices.
    """
    DOCUMENT_TYPE = 'SC Debit'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['800 999 0213 (Domestic)', 'DEBIT ADVICE'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankDEBTDocument]:
        if 'OTT OVERSEAS CHGS' in pdf_text_content:
            # this is a commission slip, it doesn't have gt_order_id
            # there is always only one document inside, since it is just some random bank transaction id
            new_empty_order = GtOrder()
            new_sc_debt_document = GtBankDEBTDocument(base_order=new_empty_order, payment_type='COMMISSION', document_type=self.DOCUMENT_TYPE,
                                                      bank_suffix='SC')
            doc_list = [new_sc_debt_document]
        else:
            # regular DEBIT ADVICE slip
            doc_list = self.mine_bank_pdf(GtBankDEBTDocument, pdf_text_content, 'SC')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BOCSwiftCPDFMiner(BankPDFMiner):
    """
    Miner for BOC SWIFT Credit.
    It should produce a GtBankSWIFTDocument type of document, not GtBankCREDDocument. That is how client wants to be.
    """
    DOCUMENT_TYPE = 'BOC SWIFT 1'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['国际结算贷记通知', 'INTERNATION SETTLEMENT CREDIT ADVICE'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'BOC')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BOCSwiftDPDFMiner(BankPDFMiner):
    """
    Miner for BOC SWIFT Debit.
    It should produce a GtBankSWIFTDocument type of document, not GtBankCREDDocument. That is how client wants to be.
    """
    DOCUMENT_TYPE = 'BOC SWIFT 2'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['付款人开户行：FTU中国银行上海市恒丰路支行', '如您已通过银行网点取得相应纸质回单，请注意核对，勿重复记账！'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'BOC')
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BOSSwiftRmbPDFMiner(BankPDFMiner):
    """
    Miner for BOS SWIFT Debit.
    It should produce a GtBankSWIFTDocument type of document, not GtBankCREDDocument. That is how client wants to be.
    """
    DOCUMENT_TYPE = 'BOS RMB SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['上海银行业务回单', '人民币'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'BOS', backwards_search=True)
        return doc_list


class BOSSwiftUsdPDFMiner(BankPDFMiner):
    """
    Miner for BOS SWIFT Debit.
    It should produce a GtBankSWIFTDocument type of document, not GtBankCREDDocument. That is how client wants to be.
    """
    DOCUMENT_TYPE = 'BOS USD SWIFT'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        TEXT PATTERN RECOGNITION ONLY
        """
        return all(x in pdf_text_content for x in ['上海银行业务回单', '美元'])

    def mine_pdf(self, pdf_text_content: str) -> [GtBankSWIFTDocument]:
        doc_list = self.mine_bank_pdf(GtBankSWIFTDocument, pdf_text_content, 'BOS')  # for BOS USD documents
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BLTLPDFMiner(PDFMiner, ABC):
    """
    Abstract miner for BL and TL documents.
    """
    IMGHASH_COMP_TOLERANCE = 3

    @staticmethod
    def get_order_from_bl_tl_pdf(pdf_text_content: str) -> GtOrder:
        """
        This function gets container number, seal number, weight, volume, packages number
            from all kinds of BL and TELEX documents. Only one order is extracted.
        However one BL (one container number to be exact) can be related to several order,
            but there is now way to know from BL data.

        Args:
            pdf_text_content: str - text content of a PDF file to search order-related data in

        Returns:
            GtBasicOrder - found data.

        """

        cont_no = seal_no = ''
        container_and_seal = re.search(r'(\w{3}U\d{7})/(.*?)/', pdf_text_content)
        if container_and_seal:
            cont_no = container_and_seal.groups()[0]
            seal_no = container_and_seal.groups()[1]

        net_weight_match = re.search(r'(\d*\.\d*)KGS', pdf_text_content)
        net_w = net_weight_match.groups()[0] if net_weight_match else ''

        volume_match = re.search(r'(\d*\.\d*)CBM', pdf_text_content)
        vol = volume_match.groups()[0] if volume_match else ''

        ctns_match = re.search(r'\w(\d+)(?:CARTONS|PACKAGES|CTNS)', pdf_text_content)
        ctns = ctns_match.groups()[0] if ctns_match else ''

        # BL can be related to multiple documents and in this case there is no gt_order_id on it.
        # So the only way to split BL into several documents - is to look into order table using container number.
        return GtOrder(container_no=cont_no, seal_no=seal_no, volume=vol, ctns=ctns, net_weight=net_w)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BLPDFMiner(BLTLPDFMiner, ABC):
    """Abstract miner for all BL documents."""
    DOCUMENT_TYPE = ''

    def mine_bl_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        # there will always be only one document in this list, since one BL = one container
        doc_list: [GtBLDocument] = [GtBLDocument(base_order=self.get_order_from_bl_tl_pdf(pdf_text_content), document_type=self.DOCUMENT_TYPE)]
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class FuguiBLOriginalPDFMiner(BLPDFMiner):
    """Miner for Fugui BL ORIGINAL documents."""
    DOCUMENT_TYPE = 'FG BL Orig'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: [bytes]) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS ONLY
        """
        signature_hashes_combinations = [
            ['020fc3ffffff21f019ffffffbfffc0fc0ff8', '000000000000000000000000000000000000']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list,
                                     signatures_list=signature_hashes_combinations,
                                     tolerance=cls.IMGHASH_COMP_TOLERANCE):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class FuguiBLCopyPDFMiner(BLPDFMiner):
    """Miner for Fugui BL COPY documents."""
    DOCUMENT_TYPE = 'FG BL Copy'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: [str]) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS ONLY
        """
        signature_hashes_combinations = [
            ['0233c0fdffff27f000fffffffffbc0fc0dc7', '000000000000000000000000000000000000']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list,
                                     signatures_list=signature_hashes_combinations,
                                     tolerance=cls.IMGHASH_COMP_TOLERANCE):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class AllianceBLCopyPDFMiner(BLPDFMiner):
    """Miner for Alliance BL COPY documents."""
    DOCUMENT_TYPE = 'ALNC BL Copy'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS AND TEXT PATTERNS RECOGNITION
        """
        signature_hashes_combinations = [
            ['600c888010004007ffffffef004f8dffffff']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE) \
                and not ('TELEX' in pdf_text_content):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class YitongBLOriginalPDFMiner(BLPDFMiner):
    """Miner for Yitong BL ORIGINAL documents."""
    DOCUMENT_TYPE = 'YT BL Orig'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS AND TEXT PATTERNS RECOGNITION
        """
        signature_hashes_combinations = [
            ['ff8fc1fc7bdf001801ffffff0018018db85f', 'ffdfe0987823c67c476670e7fe7c3fe87ff7'],
            ['406030000000eeefff000007ffffffffffff']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE) \
                and not ('TELEX' in pdf_text_content):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class YitongBLCopyPDFMiner(BLPDFMiner):
    """Miner for Yitong BL COPY documents."""
    DOCUMENT_TYPE = 'YT BL Copy'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS AND TEXT PATTERNS RECOGNITION
        """
        signature_hashes_combinations = [
            ['ff8fcbfc7bdf001801fcff1f0018198db8ff', 'ffdfe0987823c67c476670e7fe7c3fe87ff7'],
            ['406030000000eeefff000007ffffffffffff', '000008bf0ffc7bf7ff7ffbefffeffe3e7e05']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE) \
                and not ('TELEX' in pdf_text_content):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class BLTLPDFMiner(BLTLPDFMiner, ABC):
    """Abstract miner for all BL TL documents"""
    DOCUMENT_TYPE = ''

    def mine_bl_pdf(self, pdf_text_content: str) -> [GtBLTLDocument]:
        # there will always be only one document in this list, since one BL = one container
        doc_list: [GtBLTLDocument] = [GtBLTLDocument(base_order=self.get_order_from_bl_tl_pdf(pdf_text_content), document_type=self.DOCUMENT_TYPE)]
        return doc_list


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class FuguiBLTLOriginalPDFMiner(BLTLPDFMiner):
    """Miner for Fugui TELEX ORIGINAL documents."""
    DOCUMENT_TYPE = 'FG TLX Orig'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: [bytes]) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS ONLY
        """
        signature_hashes_combinations = [
            ['020fc3ffffff21f019ffffffbfffc0fc0ff8', '000000000000000000000000000000000000', 'ffffff8ff803803803803803803c03ff3fff'],
            ['020fcfffffff25f899fffffffff8c0cc0ff8']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLTLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class FuguiBLTLCopyPDFMiner(BLTLPDFMiner):
    """Miner for Fugui TELEX ORIGINAL documents."""
    DOCUMENT_TYPE = 'FG TLX Copy'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: [bytes]) -> bool:
        # FIXME NO EXAMPLE HERE, CAN'T TEST!!!!
        # """Tests if provided text should be parsed by this particular class."""
        # signature_hashes_combinations = [
        #     ['01f3ff05fffff0f0', '0000000000000000'],
        # ]
        # for combination in signature_hashes_combinations:
        #     if set(combination).issubset(set(image_hash_list)):
        #         return True
        # return False
        return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLTLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class AllianceBLTLCopyPDFMiner(BLTLPDFMiner):
    """Miner for Alliance TELEX COPY documents."""
    DOCUMENT_TYPE = 'ALNC TLX Copy'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS AND TEXT PATTERNS RECOGNITION
        """
        signature_hashes_combinations = [
            ['600c888010004007ffffffef004f8dffffff'],
            ['600c888010004007ffffffef004f8dffffff', 'c861810100027befffff6002ffffff6f0000']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE) \
                and ('TELEX' in pdf_text_content):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLTLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class YitongBLTLCopyPDFMiner(BLTLPDFMiner):
    """Miner for Yitong TELEX documents."""
    DOCUMENT_TYPE = 'YT TLX'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """
        Tests if provided text should be parsed by this particular class.
        IMAGE HASHES COMPARISONS AND TEXT PATTERNS RECOGNITION
        """
        signature_hashes_combinations = [
            ['406030000000eeefff000007ffffffffffff'],
            ['ff8fcbfc7bdf001801fcff1f0018198db8ff', 'ffdfe0987823c67c476670e7fe7c3fe87ff7']
        ]
        if cls._check_imagehash_list(input_imagehash_list=image_hash_list, signatures_list=signature_hashes_combinations, tolerance=cls.IMGHASH_COMP_TOLERANCE) \
                and ('TELEX' in pdf_text_content):
            return True
        else:
            return False

    def mine_pdf(self, pdf_text_content: str) -> [GtBLTLDocument]:
        return self.mine_bl_pdf(pdf_text_content)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class EDPDFMiner(PDFMiner):
    """Miner for ED documents."""
    DOCUMENT_TYPE = 'ED'

    @classmethod
    def test_pdf_type(cls, pdf_text_content: str, image_hash_list: []) -> bool:
        """Tests if provided text should be parsed by this particular class."""
        return True if '中华人民共和国海关出口货物报关单' in pdf_text_content else False

    def mine_pdf(self, pdf_text_content: str) -> [GtEDDocument]:
        # there are several types of ED pdf (which looks like almost identical from outside)
        # but internal layout is slightly different
        order_number_match = re.search(r'合同协议号(?: |)([0-9A-Za-z-/]+)', pdf_text_content)  # first option
        if order_number_match:
            order_number = order_number_match.groups()[0]
        else:
            order_number_matches = re.findall(r'公司([A-Za-z0-9-/]+)\(', pdf_text_content)  # second option
            if order_number_matches:
                order_number = order_number_matches[-1]  # sometimes there are several matches fro this regex, we need the last
            else:
                order_number = ''

        cont_number_match = re.search(r'(\w{3}U\d{7})', pdf_text_content)
        cont_no = cont_number_match.groups()[0] if cont_number_match else ''
        new_order = GtOrder(supplier_order_id=order_number, container_no=cont_no)

        # TODO broker_company and declaration_no can be done later, not important ATM
        return [GtEDDocument(base_order=new_order, document_type=self.DOCUMENT_TYPE)]


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
def get_miner(raw_pdf: RawPDFPage) -> [PDFMiner]:
    """
    Function keeps the list of PDFMiners and test the page with each miner's test_pdf_type function.
    If there is a match, it will return this PDFMiner.

    Args:
        raw_pdf: page to test miners against

    Returns:
        Class of suitable PDFMiner

    """
    miner_list: [PDFMiner] = [
        SCSwiftPDFMiner(),
        ALSwiftPDFMiner(),
        ALPoPDFMiner(),
        FNSwiftPDFMiner(),
        TNSwiftPDFMiner(),
        SCCredPDFMiner(),
        SCDebtPDFMiner(),
        BOCSwiftCPDFMiner(),
        BOCSwiftDPDFMiner(),
        BOSSwiftRmbPDFMiner(),
        BOSSwiftUsdPDFMiner(),
        FuguiBLOriginalPDFMiner(),
        FuguiBLTLOriginalPDFMiner(),
        FuguiBLCopyPDFMiner(),
        FuguiBLTLCopyPDFMiner(),
        AllianceBLCopyPDFMiner(),
        AllianceBLTLCopyPDFMiner(),
        YitongBLOriginalPDFMiner(),
        YitongBLCopyPDFMiner(),
        YitongBLTLCopyPDFMiner(),
        EDPDFMiner(),
        UnknownPDFMiner()  # always should be the last
    ]
    for miner in miner_list:
        if miner.test_pdf_type(pdf_text_content=raw_pdf.pdf_text_content, image_hash_list=raw_pdf.image_hash_list):
            return miner


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
