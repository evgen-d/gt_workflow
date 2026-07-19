# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_pdf_processor.py - contains classes for parsing, naming and moving PDF files

Classes:
    class PDFPage - represents one pdf page, each page has list of GtDocuments.
        One page can have several GtDocuments, for example a Bank Credit Advice for order A, B and C will have 3 GtDocuments.
        It also stores copy of original pdf page.

    . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
    class PDFDocument - class representing a pdf document. One pdf document can contain several PDFPage objects.
        1) Each PDFPage can simultaneously be related to several GtDocument, for example:
            - Bank Swift can be a payment for 3 orders in one transaction.
            - Bill of Lading is for the one container, but can contain several orders inside.
        2) Also Several PDFPages can be linked together (for example, one ED that spans 2 or more pages) - it is related to one GtDocument
            and such document will not be split

        !! Important !!
        Some GtDocument subclasses can relate to multiple orders, some can't (see gt_document.py for further information)
        How many GtDocuments are inside can be found in:
            - from mining the PDF file itself (for Bank documents, there will be order numbers, e.g. GT21PAT0001, GT22PAT0002, etc.)
            - from querying gt_order_table (one container number can be related to multiple orders)

        So updating PDFDocument is done in two steps:
            1) Mining raw pdf data (by PDFMiner class)
            2) Searching for information in gt_order_table (by PDFProcessor.complete_order_info_using_external_data)

        class PDFDocument.pages: [PDFPage] ─┬─ PDFPage.documents: [GtDocument] ─┬─ GtDocument.base_order: GtBasicOrder
                                            │                                   ├─ GtDocument.base_order: GtBasicOrder
                                            │                                   ├─ ...
                                            │                                   └─ GtDocument.base_order: GtBasicOrder
                                            │
                                            ├─ PDFPage.documents: [GtDocument] ─┬─ GtDocument.base_order: GtBasicOrder
                                            │                                   ├─ GtDocument.base_order: GtBasicOrder
                                            │                                   ├─ ...
                                            │                                   └─ GtDocument.base_order: GtBasicOrder
                                            ├─ ...
                                            │
                                            └─ PDFPage.documents: [GtDocument] ─┬─ GtDocument.base_order: GtBasicOrder
                                                                                ├─ GtDocument.base_order: GtBasicOrder
                                                                                ├─ ...
                                                                                └─ GtDocument.base_order: GtBasicOrder
    . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
    class PDFDocumentToOutput - this is PDF document, prepared for output with for each GtDocument
        (PDFDocumentToOutput can have only one GtDocument)

        PDFDocumentToOutput(ABC) - Base class for pdf output.
        ├── PDFDocumentToCopy(PDFDocumentToOutput) -  pdf to copy
        └── PDFDocumentToPrint(PDFDocumentToOutput) - pdf to print

    . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
    class PDFProcessor - Processes one or multiple pdf files: renames it according to the naming rule and moves processed files.
"""

import io
import os
import shutil
from abc import ABC, abstractmethod
from copy import deepcopy
from dataclasses import dataclass, field

# used for extracting pages and saving pages
from PyPDF2 import PdfWriter, PdfReader

from gt_process_manager.gt_basic.gt_document import GtDocument, GtUnknownDocument, GtBankDocument, GtBLDocument, GtBLTLDocument, GtEDDocument, \
    GtPassBlockedDocument
from gt_process_manager.gt_basic.gt_order import GtOrder
from gt_process_manager.gt_order_table.gt_order_table_data_fetcher import GtOrderExcelFetcher
from gt_process_manager.gt_pdf_miners.gt_pdf_miners import get_miner
from gt_process_manager.pdf_extractor.pdf_extractor import PDFExtractor, RawPDFPage
from gt_process_manager.gt_files.gt_file_manager import get_unique_filename_for_output_directory


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass
class PDFPage:
    """
    Class representing a pdf document's page.
    One PDF page can contain several GtDocuments,
        (for example: one payment SWIFT slip can be for multiple orders, but each order should have its own document)
    Or one PDF pages can be a part of one continuous document and be related to one or more GtDocuments.
        (for example: a several-page long ED document)
    """
    page_file_object: io.BytesIO  # an original page file (we keep it to print it later)
    documents: [GtDocument] = field(default_factory=list)


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass
class PDFDocument:
    """
    This class represents input pdf file. It can have many pages
        and every page can have many related GtDocuments - which we have to find out!
    """
    filename: str  # name of .pdf file from which data was extracted
    folder_filepath: str  # full filepath to original pdf folder_filepath
    pages: [PDFPage] = field(default_factory=list)
    # True if document is password encrypted and provided passwords don't fit
    password_encrypted: bool = False


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass
class PDFDocumentToOutput(ABC):
    """Base class for pdf output."""
    document: GtDocument
    original_pdf_name: str  # name of the file this PDFDocumentToPrint originated from
    original_pdf_folder_filepath: str  # full filepath to original PDF folder_filepath

    @abstractmethod
    def output(self, output_directory_path: str):
        pass


@dataclass
class PDFDocumentToCopy(PDFDocumentToOutput):
    """
    This PDF will be copied. Used for password blocked documents.
    It doesn't have page_files content (since it is impossible to get if from password blocked document)
    But it has source file path and output directory will be provided to output() method
    """

    def output(self, output_directory_path: str):
        """
        Checks if output_directory_path exists, creates it if necessary, makes a unique original_filename
            and copies a file to output_directory_path.

        Args:
            output_directory_path: path to output directory

        Returns:

        """
        # used only for encrypted pdf files that can't be opened
        if not os.path.exists(output_directory_path):
            os.makedirs(output_directory_path)

        source_filepath = os.path.join(self.original_pdf_folder_filepath, self.original_pdf_name)
        output_filepath = get_unique_filename_for_output_directory(filename=self.document.document_filename,
                                                                   output_directory_path=output_directory_path)
        shutil.copy(source_filepath, output_filepath)


@dataclass
class PDFDocumentToPrint(PDFDocumentToOutput):
    """
    This class represents already processed document for output which is constructed from found GtDocuments.
    It is basically a GtDocument with page data for printing and name of its origin pdf page.
    PDFDocumentToPrint can have one or several pages (several pages - for example for multi-page ED or PI+CI+PL packs).
    But only one attached document.
    """
    page_files_objects: [io.BytesIO]

    @staticmethod
    def _print_pdf_page_files(page_files: [io.BytesIO], output_filepath: str):
        """
        This function prints provided pages into one pdf file.
        Args:
            page_files: pages to print
            output_filepath: full filepath to the output file

        Returns:

        """
        pdf_writer = PdfWriter()
        for page in page_files:
            pdf_reader = PdfReader(page)
            pdf_writer.add_page(pdf_reader.pages[0])  # it should always be one page (since we added only one pae to the reader)
        with open(output_filepath, "wb") as file:
            pdf_writer.write(file)

    def output(self, output_directory_path: str):
        """
        Checks if output_directory_path exists, creates it if necessary, makes a unique original_filename
            and prints pdf file with all its pages.

        Args:
            output_directory_path: path to output directory

        Returns:

        """
        if not os.path.exists(output_directory_path):
            os.makedirs(output_directory_path)

        output_filepath = get_unique_filename_for_output_directory(filename=self.document.document_filename,
                                                                   output_directory_path=output_directory_path)
        self._print_pdf_page_files(page_files=self.page_files_objects, output_filepath=output_filepath)


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass()
class PDFProcessorReport:
    """
    Class for outputting results of PDFProcessor's work
    """

    class PDFProcessorReportDocument:
        original_filename: str
        document_type: str
        gt_order_id: str
        output_filename: str

        def __init__(self, output_pdf: PDFDocumentToOutput):
            self.original_filename = output_pdf.original_pdf_name
            self.document_type = output_pdf.document.document_type
            self.gt_order_id = output_pdf.document.base_order.gt_order_id
            self.output_filename = output_pdf.document.document_filename

    documents: [PDFProcessorReportDocument] = field(default_factory=list)

    def add_report_documents(self, output_pdf_list: [PDFDocumentToOutput]):
        for output_pdf in output_pdf_list:
            self.documents.append(self.PDFProcessorReportDocument(output_pdf))

    def __str__(self):
        """Outputs a nicely printed table."""
        table_original_filename_cell_size = 50
        table_document_type_cell_size = 17
        table_gt_order_id_cell_size = 14
        table_output_filename_size = 19

        ret_str = ""

        ret_str += f"Found {len(self.documents)} .pdf files:\n"
        ret_str += (
            f'{"File Name":{table_original_filename_cell_size}}'
            f'{"Document Type":{table_document_type_cell_size}}'
            f'{"GT Order ID":{table_gt_order_id_cell_size}}'
            f'{"Suggested File Name":{table_output_filename_size}}\n')
        ret_str += f'{"-" * (table_original_filename_cell_size + table_document_type_cell_size + table_gt_order_id_cell_size + table_output_filename_size)}\n'

        for report_doc in self.documents:
            # TODO trim long string using '...'
            # TODO chinese characters break table formatting - needs to do something
            ret_str += (
                f"{report_doc.original_filename[0:table_original_filename_cell_size - 2]:{table_original_filename_cell_size}}"
                f"{report_doc.document_type:{table_document_type_cell_size}}"
                f"{str(report_doc.gt_order_id):{table_gt_order_id_cell_size}}"
                f"{report_doc.output_filename:{table_output_filename_size}}\n")

        return ret_str


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
class PDFProcessor:
    """
    Processes one or multiple pdf files:
    1) read the file using PDFExtractor
    2) mine extracted pages using PDFMiner
    3) enrich mined GtDocuments using GtOrderExcelFetcher
    5) rearrange every GtDocument into its own PDFDocumentToOutput (with one or multiple pages)
    4) saves it (or moves it, if password blocked) as one or several pdf files
    """

    def __init__(self, order_data_fetcher: GtOrderExcelFetcher, password_list: [str]):
        # GtOrderExcelFetcher here is used to query gt_order_table for order information
        self.order_data_fetcher: GtOrderExcelFetcher = order_data_fetcher
        self._password_list: [str] = password_list

    @staticmethod
    def _merge_orders(primary_order: GtOrder, secondary_order: GtOrder) -> GtOrder:
        """
        Functions merges together two GtBasicOrders and returns merged order.
        It checks primary_order for value first, if it is None, only then it uses the value from secondary_order.

        Args:
            primary_order: first order to take values from
            secondary_order: secondary order to take values from if primary order doesn't have this value

        Returns:
            merged order

        """
        merged_order = GtOrder()
        for key in merged_order.__dict__.keys():
            merged_order.__dict__[key] = primary_order.__dict__[key] if primary_order.__dict__[key] else secondary_order.__dict__[key]
        return merged_order

    def _update_document_order_info_and_name(self, original_doc: GtDocument,
                                             found_base_orders: [GtDocument],
                                             found_related_orders: [GtDocument] = None,
                                             certain=True) -> [GtDocument]:
        """
        Function accepts initial GtDocument and the list of orders found in the database/Excel file.
        It updates related order with missing values from the found_orders.
        If there are more than one found_order, it will make several GtDocuments and updates each one accordingly.
        If found_orders provided, it will just return original document.

        Args:
            original_doc: original document
            found_base_orders:
            certain:

        Returns:
            An updated GtDocument
        """
        ret_doc_list = []
        if found_base_orders:
            for found_order in found_base_orders:
                new_doc: GtDocument  # subclass of GtDocument
                new_doc = deepcopy(original_doc)
                new_merged_order = self._merge_orders(original_doc.base_order, found_order)
                new_doc.base_order = new_merged_order
                new_doc.related_orders = found_related_orders if found_related_orders else []
                new_doc.update_document_filename(certain=certain)
                ret_doc_list.append(new_doc)
        else:
            original_doc.update_document_filename()
            ret_doc_list.append(original_doc)
        return ret_doc_list

    def _complete_order_info_from_excel_general_method(self, gt_document: GtDocument) -> [GtDocument]:
        """
        This function searches in Excel file data for base and related orders by 'gt_order_id' property than updates GtDocument.
        Used for bank documents.

        Args:
            gt_document: original GtDocument

        Returns:
            list of GtDocuments - this function always return list with len=0

        """
        new_doc_list = []
        if not gt_document.base_order.gt_order_id:
            # if no order (for example, commission) - nothing to search
            new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document, found_base_orders=None))
            return new_doc_list

        # Step 1. getting info for base order
        found_base_orders = self.order_data_fetcher.fetch_order_by(search_value=gt_document.base_order.gt_order_id, column='GTG ORDER #')
        # Step 2. getting info for base order
        found_related_orders = []
        for order in gt_document.related_orders:
            found_orders = self.order_data_fetcher.fetch_order_by(search_value=order.gt_order_id, column='GTG ORDER #')
            if len(found_orders) == 1:
                # for related orders we only tolerate a single result, error or multiple results ambiguity will be replaced by empty order with 'unknown'
                found_related_orders.extend(found_orders)
            else:
                # if nothing is found or more than one result, keep original (will be displayed as 'unknown' in the name string)\
                # we don't consider it as a big deal
                if len(found_orders) > 1:
                    print(f'WARNING: {found_orders.gt_order_id} is not a unique key (related document)')
                found_related_orders.append(order)

        if len(found_base_orders) <= 1:
            new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document,
                                                                          found_base_orders=found_base_orders,
                                                                          found_related_orders=found_related_orders))
        elif len(found_base_orders) > 1:
            new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document,
                                                                          found_base_orders=None,
                                                                          found_related_orders=found_related_orders))
            print(f'ERROR: {gt_document.base_order.gt_order_id} is not a unique key')  # should be only one order here

        return new_doc_list

    def _complete_order_info_from_excel_for_shipping_docs(self, gt_document: GtDocument) -> [GtDocument]:
        """
        This function searches in Excel file for supplier_order_id than updates GtDocument. Used for ED, BL, TLX
        If nothing found it searches in Excel file for container_no.
            If search by container number yield only one order - it will update original document using information from found order.
            If there are more than one order for this container - it will make several GtDocuments, updates each accordingly, but marks it as 'uncertain'.

        If there are more than one result comes up, it will make several GtDocuments and updates each one accordingly.
        Used for logistics documents.

        Args:
            gt_document: original GtDocument

        Returns:
            updated GtDocument or list of GtDocuments

        """
        new_doc_list = []
        found_orders = self.order_data_fetcher.fetch_order_by(search_value=gt_document.base_order.supplier_order_id, column='SUPPLIER ORDER #')
        if not found_orders:
            # very often suppliers put the wrong number into contract field, so what we can do is try to search using 'container_no'
            found_orders = self.order_data_fetcher.fetch_order_by(search_value=gt_document.base_order.container_no, column='CONTAINER #')
            if not found_orders or len(found_orders) == 1:
                new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document, found_base_orders=found_orders))
            # checking if there are more than one order for this container number,
            # gt_order_table doesn't have information to sort out which document belongs where out what belongs where,
            # so mark it as 'uncertain' = '(±)'
            elif len(found_orders) > 1:
                new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document, found_base_orders=found_orders, certain=False))
        else:
            new_doc_list.extend(self._update_document_order_info_and_name(original_doc=gt_document, found_base_orders=found_orders))
        return new_doc_list

    @staticmethod
    def _complete_order_info_from_excel_unknown_docs(gt_document: GtDocument) -> [GtDocument]:
        """
        This function only does name updating (will result in 'Password Blocked Document' or 'Unknown Document')

        Args:
            gt_document: original GtDocument

        Returns:
            list of GtDocuments - this function always return list with len=0

        """
        gt_document.update_document_filename()
        return [gt_document]

    def _complete_order_info_using_external_data(self, gt_doc_list: [GtDocument]) -> [GtDocument]:
        """
        This Function checks the type of each GtDocument and selects appropriate updating method,
        then it updates it and returns a list of updated documents

        Args:
            gt_doc_list: list of original GtDocuments

        Returns:
            list of updated GtDocuments

        """
        new_doc_list = []
        for doc in gt_doc_list:
            if not doc.base_order.check_if_complete():
                if issubclass(type(doc), GtBankDocument):
                    new_doc_list.extend(self._complete_order_info_from_excel_general_method(doc))
                elif type(doc) in [GtBLDocument, GtBLTLDocument, GtEDDocument]:
                    new_doc_list.extend(self._complete_order_info_from_excel_for_shipping_docs(doc))
                elif type(doc) in [GtUnknownDocument, GtPassBlockedDocument]:
                    new_doc_list.extend(self._complete_order_info_from_excel_unknown_docs(doc))
        return new_doc_list

    @staticmethod
    def _mine_raw_pdf_pages(raw_pages: [io.BytesIO]) -> [PDFPage]:
        """
        This function mines page files and outputs it as list of PDFPage.

        Args:
            raw_pages: page files to parse.

        Returns:

        """
        page_list: [PDFPage] = []
        for page_no, raw_page in enumerate(raw_pages):
            raw_page: RawPDFPage
            miner = get_miner(raw_pdf=raw_page)
            new_pdf_page = PDFPage(documents=miner.mine_pdf(pdf_text_content=raw_page.pdf_text_content),
                                   page_file_object=raw_page.page_files)
            page_list.append(new_pdf_page)
        return page_list

    @staticmethod
    def _prepare_output_docs(pdf_doc: PDFDocument) -> [PDFDocumentToOutput]:
        """
        This function analyzes if one of several special conditions are met and pdf needs to be split
        and returns one or several PDFDocumentToPrint/PDFDocumentToMove (each of those can contain only one GtDocument)

        Args:
            pdf_doc: input PDFDocument

        Returns:
            one or several PDFDocumentToPrint or PDFDocumentToCopy

        """
        documents_to_print_list: [PDFDocumentToPrint] = []
        # (also PDFDocuments with GtPassBlockedDocument inside also have only one page)

        types_set = set()
        orders_set = set()
        for page in pdf_doc.pages:
            for gt_doc in page.documents:
                types_set.add(gt_doc.document_type)
                orders_set.add(gt_doc.base_order.gt_order_id)

        # condition (1) if document is password-encrypted, it should return PDFDocumentToCopy
        if pdf_doc.password_encrypted:
            documents_to_print_list.append(PDFDocumentToCopy(document=pdf_doc.pages[0].documents[0],
                                                             original_pdf_name=pdf_doc.filename,
                                                             original_pdf_folder_filepath=pdf_doc.folder_filepath))

        # condition (2) if document has only one page, just create the PDFDocumentToPrint with the same original_pdf_name
        elif len(pdf_doc.pages) == 1:
            for gt_doc in pdf_doc.pages[0].documents:
                documents_to_print_list.append(
                    PDFDocumentToPrint(document=gt_doc,
                                       original_pdf_name=pdf_doc.filename,
                                       original_pdf_folder_filepath=pdf_doc.folder_filepath,
                                       page_files_objects=[pdf_doc.pages[0].page_file_object]))

        # condition (3) if all documents are ED and related to the same order it is a multi-page ED
        elif len(types_set) == 1 and 'ED' in types_set and len(orders_set) == 1:
            # in this case we use document original_filename for the first page gt_document (they are all the same anyway)
            page_list: [io.BytesIO] = []
            for page in pdf_doc.pages:
                page_list.append(page.page_file_object)
            documents_to_print_list.append(PDFDocumentToPrint(document=pdf_doc.pages[0].documents[0],  # since all orders are the same, can safely do this
                                                              original_pdf_name=pdf_doc.filename,
                                                              original_pdf_folder_filepath=pdf_doc.folder_filepath,
                                                              page_files_objects=page_list))

        # condition (4) if one document is 'FN SWIFT' and the rest is 'unknown' it must be FN SWIFT that stretched over several pages
        elif 'FN SWIFT' in types_set and 'Unknown Document' in types_set:
            page_list: [io.BytesIO] = []
            for page in pdf_doc.pages:
                page_list.append(page.page_file_object)

            for fn_doc in pdf_doc.pages[0].documents:  # docs are on the 1st page, which should be 'FN SWIFT' (rest should be continuation pages or empty pages)
                documents_to_print_list.append(PDFDocumentToPrint(document=fn_doc,  # since all orders are the same, can safely do this
                                                                  original_pdf_name=pdf_doc.filename,
                                                                  original_pdf_folder_filepath=pdf_doc.folder_filepath,
                                                                  page_files_objects=page_list))

        # condition (5) if one document is 'AL_PO' and the rest is 'unknown' it must be AL PO document, which usually contain two pages that stretched over several pages
        elif 'AL PO' in types_set and 'Unknown Document' in types_set:
            page_list: [io.BytesIO] = []
            for page in pdf_doc.pages:
                page_list.append(page.page_file_object)

            for al_po_doc in pdf_doc.pages[1].documents:  # docs are on the 2st page (!!!), which should be 'AL PO' (1st page contain irrelevant info)
                documents_to_print_list.append(PDFDocumentToPrint(document=al_po_doc,  # since all orders are the same, can safely do this
                                                                  original_pdf_name=pdf_doc.filename,
                                                                  original_pdf_folder_filepath=pdf_doc.folder_filepath,
                                                                  page_files_objects=page_list))

        # if none of special conditions are met, splitting each found document into separate pdf file
        #   and fill original_pdf_name with 'pdf_doc.filename_#.pdf'
        else:
            for page_idx, page in enumerate(pdf_doc.pages):
                for gt_doc in page.documents:
                    documents_to_print_list.append(
                        PDFDocumentToPrint(document=gt_doc,
                                           original_pdf_name=pdf_doc.filename.replace('.pdf', f'_page_{page_idx}.pdf'),
                                           original_pdf_folder_filepath=pdf_doc.folder_filepath,
                                           page_files_objects=[page.page_file_object]))
        return documents_to_print_list

    def _enrich_pdf_info(self, pdf_document: PDFDocument) -> PDFDocument:
        """
        Function updates found documents from external data providers and decides what kind of .pdf we have.

        Args:
            pdf_document: pdf to enrich

        Returns:
            enriched pdf

        """
        for page in pdf_document.pages:
            page.documents = self._complete_order_info_using_external_data(page.documents)
        return pdf_document

    def _extract_pdf_from_file(self, source_pdf_filepath: str) -> PDFDocument:
        """
        Function extracts data from pdf file and outputs it as PDFDocument.

        Args:
            source_pdf_filepath: full filepath to output file

        Returns:
            PDFDocument

        """
        pdf_document = PDFDocument(filename=os.path.basename(source_pdf_filepath), folder_filepath=os.path.dirname(source_pdf_filepath))
        pdf_extractor = PDFExtractor()
        try:
            raw_pdf_pages = pdf_extractor.extract_raw_pdf(filepath=source_pdf_filepath, password_list=self._password_list)
            pdf_document.pages = self._mine_raw_pdf_pages(raw_pdf_pages)
        except pdf_extractor.PDFNoPasswordFromTheListFitsException:
            # adding page with GtPassBlockedDocument, nothing else can be done here
            pdf_document.password_encrypted = True
            new_pdf_page = PDFPage(documents=[GtPassBlockedDocument(base_order=GtOrder())], page_file_object=io.BytesIO())
            pdf_document.pages.append(new_pdf_page)

        return pdf_document

    def process_pdf(self, source_pdf_filepath: str, output_directory_path: str) -> PDFProcessorReport:
        """
        Function processes provided source_pdf_filepath and outputs it into output_directory_path
        as one or several pdfs with proper names.

        Args:
            source_pdf_filepath: source to pdf document filepath
            output_directory_path: where to put output pdfs

        Returns:

        """
        report = PDFProcessorReport()

        if source_pdf_filepath.endswith('.pdf'):
            # reading and parsing pdf
            pdf_document = self._extract_pdf_from_file(source_pdf_filepath=source_pdf_filepath)

            # enriching
            pdf_document = self._enrich_pdf_info(pdf_document)

            # analyzing and preparing for output
            output_documents = self._prepare_output_docs(pdf_document)

            # outputting
            for output_doc in output_documents:
                output_doc.output(output_directory_path=output_directory_path)

            # adding processed document info to the report
            report.add_report_documents(output_documents)

        return report

    def process_pdf_list(self, directory_path: [str], output_directory_name: str) -> PDFProcessorReport:
        """
        Function processes provided list of pdf files and outputs into output_directory_path with proper names.

        Args:
            directory_path: where to search for pdfs
            output_directory_name: where to put output pdfs

        Returns:

        """
        file_list = os.listdir(directory_path)
        pdf_file_list = [os.path.abspath(os.path.join(directory_path, file)) for file in file_list if file.endswith('.pdf')]

        report = PDFProcessorReport()

        if pdf_file_list:
            processed_dir_name = os.path.join(os.path.dirname(pdf_file_list[0]), output_directory_name)

            for pdf_filepath in pdf_file_list:
                if pdf_filepath.endswith('.pdf'):
                    print(f'Processing: {pdf_filepath}')
                    recent_report = self.process_pdf(source_pdf_filepath=pdf_filepath, output_directory_path=processed_dir_name)
                    report.documents.extend(recent_report.documents)

        return report


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
