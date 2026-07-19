# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_document.py - contains classes representing various documents produced by GT Group

Classes:
    GtDocument(ABC) - Base abstract class for GT documents (bank slips, BL, ED, PI, CI, etc.).
    ├── GtUnknownDocument(GtDocument) - Dummy class for unknown documents.
    ├── GtPassBlockedDocument(GtDocument) - Dummy class for password-blocked documents.
    ├── GtBankDocument(GtDocument, ABC) - Class for bank documents (bank slips, credit and debit advances).
    │    ├── GtBankDocumentSWIFT(GtBankDocument) - Class for bank swift documents.
    │    ├── GtBankDocumentDEBT(GtBankDocument) - Class for debit advice bank slips.
    │    └── GtBankDocumentCRED(GtBankDocument) - Class for credit advice bank slips.
    ├─── GtBLDocument(GtDocument) - Class for BL and TLX documents.
    ├─── GtBLTLDocument(GtDocument) - Class for TELEX Releases documents.
    └─── GtComDocument(GtDocument) - Class for PI/CI/PL/SC documents.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from gt_process_manager.gt_basic.gt_order import GtOrder, GtCompany


@dataclass
class GtDocument(ABC):
    """Basic class for documents (bank slips, BL, ED, PI, CI, etc.)"""
    base_order: GtOrder  # 'main order' data, one GtDocument is always one GtBasicOrder (!)
    # 'main order' here means order which name will be used for filename, e.g.
    # PAYMENT_BELTEN_BT20210712_GT21PAT0292DV_BT2-22_POTERE_QIANJIANG_YANZHI_TN.pdf
    # GT21PAT0292DV is the main order
    related_orders: [GtOrder] = field(default_factory=list)  # related orders (in case document is also for other orders)
    # in the previous example: PAYMENT_BELTEN_BT20210712_GT21PAT0292DV_BT2-22_POTERE_QIANJIANG_YANZHI_TN.pdf
    # BELTEN GT21PAT0001, QIANJIANG GT21PAT0002, YANZHI GT21PAT0003 are related orders (used only for multi-order documents)
    document_type: str = 'Unknown Document'
    document_filename_template: str = field(init=False)
    _document_file_extension: str = '.pdf'

    # this attribute doesn't get filled by this class or any of its children,
    # because in the most cases it doesn't have enough data to make a full name
    document_filename: str = ''

    def __post_init__(self):
        self.document_filename_template = self._make_document_name_template()

    @abstractmethod
    def _make_document_name_template(self) -> str:
        pass

    def update_document_filename(self, certain=True):
        """
        Function replaces %name_goes_here% with correct order name.
        for example for single-order document it will be:
            'PAYMENT_%name_goes_here%_AL' -> 'PAYMENT_POTERE_HYA01_GT21PAT0021_SV21_AL'
        for multi-order document:
            'PAYMENT_%name_goes_here%_AL' -> 'PAYMENT_POTERE_HYA01_GT21PAT0021_SV21_BELTEN_LASTON_AL'

        If gt_order_id not found in gt_order_table - it leaves it as is.
        If there is no recognized gt_order_number in the .document_filename - it leaves it as 'unknown'.

        Args:
            certain: if False, it will attach uncertainty symbol (±) to the beginning of the name

        Returns:

        """
        uncertainty_mark = '' if certain else '(±)'

        # step 1. base name
        if self.base_order.update_base_name():
            base_name = self.base_order.base_name
        else:
            base_name = 'unknown'

        # step 2. making relations string
        if self.related_orders:
            related_orders_supplier_names = []
            for order in self.related_orders:
                if order.check_if_complete():
                    related_orders_supplier_names.append(order.supplier_name)
                else:
                    related_orders_supplier_names.append('unknown')
            related_orders_supplier_names_unique = list(set(related_orders_supplier_names))
            related_orders_supplier_names_unique.sort()
            relations_str = '_'.join(related_orders_supplier_names_unique)
            relations_str = relations_str.replace('/', '-')  # OS doesn't like slashes in filenames!
        else:
            relations_str = None

        # step 3. combining base_name and relations_string
        if relations_str:
            full_name = f'{base_name}_{relations_str}'  # should be 'HYA333_GT21PAT0001_PTG1_POTERE_QIANJIANG_BELTEN_YANZHI'
        else:
            full_name = base_name  # should be like 'HYA333_GT21PAT0001_PTG1'

        final_name = self.document_filename_template.replace('%name_goes_here%', full_name)

        # if there is %container_name_goes_here% in the string, insert container number (if possible)
        if self.base_order.container_no is not None:
            final_name = final_name.replace("%container_name_goes_here%", f"_{self.base_order.container_no}")
        else:
            final_name = final_name.replace("%container_name_goes_here%", "")

        self.document_filename = f'{uncertainty_mark}{final_name}{self._document_file_extension}'


@dataclass
class GtUnknownDocument(GtDocument):
    """Dummy class for unknown documents."""

    def _make_document_name_template(self) -> str:
        return "Unknown Document"


@dataclass
class GtPassBlockedDocument(GtDocument):
    """Dummy class for password-blocked documents."""
    document_type: str = 'Pass Blocked'

    def _make_document_name_template(self) -> str:
        return "Password Blocked Document"


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtBankDocument(GtDocument, ABC):
    """Abstract class for bank documents (bank slips, credit and debit advances)."""
    payment_type: str = 'UNKNOWN_PAYMENT'
    bank_name: str = 'unknown'
    bank_suffix: str = ''
    amount_str: str = 'USD 8.88'  # currently not used


@dataclass
class GtBankSWIFTDocument(GtBankDocument):
    """Class for bank swift documents."""

    def _make_document_name_template(self) -> str:
        return f'{self.payment_type}_%name_goes_here%_{self.bank_suffix}'


@dataclass
class GtBankDEBTDocument(GtBankDocument):
    """Class for debit advice bank slips."""

    def _make_document_name_template(self) -> str:
        return f'{self.payment_type}_%name_goes_here%_{self.bank_suffix}_DA'


@dataclass
class GtBankCREDDocument(GtBankDocument):
    """Class for credit advice bank slips."""

    def _make_document_name_template(self) -> str:
        return f'{self.payment_type}_%name_goes_here%_{self.bank_suffix}_CA'


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtBLDocument(GtDocument):
    """Class for BL documents."""

    def _make_document_name_template(self) -> str:
        return '%name_goes_here%%container_name_goes_here%_BL'


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtBLTLDocument(GtDocument):
    """Class for TELEX documents."""

    def _make_document_name_template(self) -> str:
        return '%name_goes_here%%container_name_goes_here%_TL_BL'


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtEDDocument(GtDocument):
    """Class for ED documents."""
    broker_company: str = 'unknown'
    declaration_no: str = ''

    def _make_document_name_template(self) -> str:
        return '%name_goes_here%%container_name_goes_here%_ED'


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtComDocument(GtDocument):
    """Class for PI/CI/SC/PL documents."""
    _document_file_extension: str = '.xlsx'

    seller: GtCompany = None
    intermediary: GtCompany = None
    buyer: GtCompany = None

    def _make_document_name_template(self) -> str:
        return '%name_goes_here%_%com_suffix_goes_here%'


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
