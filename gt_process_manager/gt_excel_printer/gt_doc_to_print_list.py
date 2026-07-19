# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_doc_to_print_list.py - this file classes to work with commercial documents and read list of docs to print from .xlsx file.
"""
import json
from dataclasses import dataclass
from enum import IntEnum
from os import path

import openpyxl

from gt_process_manager.gt_basic.gt_document import GtComDocument
from gt_process_manager.gt_basic.gt_order import GtCompany, GtOrder, GtItem


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class GtComStatus(IntEnum):
    """ Used in Excel Printer to indicate if order has been marked as DONE"""
    NOT_DONE = 0
    DONE = 1


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
@dataclass
class GtComDocumentToPrint(GtComDocument):
    """ When read from file, document status marked as DONE or NOT_DONE depending on input file"""
    status: GtComStatus = None


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class GtSubDocToPrint(GtComDocumentToPrint):
    """ For printing Excel files GtComDocumentToPrint should be divided into two parts - one seller-intermediatery and intermediatery-buyer """

    def __init__(self, parent_order: GtComDocumentToPrint, side_who_sells: GtCompany, side_who_buys: GtCompany):
        # copy values from parent doc
        for key, val in vars(parent_order).items():
            setattr(self, key, val)

        # setting who is who
        self.side_who_sells: GtCompany = side_who_sells
        self.side_who_buys: GtCompany = side_who_buys

    def return_seller_company_info_line(self):
        telephone_line = ""
        fax_line = ""
        email_line = ""
        if self.side_who_sells.phone_no:
            telephone_line = f", Tel.: {self.side_who_sells.phone_no}"
        if self.side_who_sells.fax_no:
            fax_line = f", Fax: {self.side_who_sells.fax_no}"
        if self.side_who_sells.contact_email:
            email_line = f", E-mail: {self.side_who_sells.contact_email}"
        return f"{self.side_who_sells.address_line}{telephone_line}{fax_line}{email_line}"

    def return_preamble(self, cn_lang: bool = False):
        phone_line = ""
        if self.side_who_sells.phone_no:
            phone_line = f", tel number: {self.side_who_sells.phone_no},"
        return f"This is to confirm that {self.side_who_sells.full_name if not cn_lang else self.side_who_sells.full_name_cn} (hereinafter called THE SELLER) and {self.side_who_buys.full_name if not cn_lang else self.side_who_buys.full_name_cn} (hereinafter called THE BUYER) have agreed to close the following transactions, according to the terms and conditions stipulated below:"

    def make_file_name(self, make_pi: bool, make_sc: bool, make_ci: bool, make_pl: bool, add_space: bool = False, is_usd_document: bool = False) -> str:
        suffix = ""
        space_symbol = ""
        if add_space:
            space_symbol = "_"
        if make_pi:
            suffix += "_PI"
        if make_sc:
            suffix += "_SC" if not is_usd_document else "_CT"
        if make_ci:
            suffix += "_CI"
        if make_pl:
            suffix += "_PL"

        # if ends in just "_PI", replace it to "PI_ORIGINAL"
        if suffix == "_PI":
            suffix = "_PI_ORIGINAL"
        if suffix == "_PI_SC":
            suffix = "_PI_SC_ORIGINAL"

        # date = self.base_order.pi_delivery_date.strftime('%y.%m.%d')
        # price = format(float(self.base_order.return_total_price()/100), ".2f")
        # filename = f"{self.base_order.base_name}_{date}_{price}{suffix}{space_symbol}.xlsx"

        filename = f"{self.base_order.base_name}{suffix}{space_symbol}.xlsx"
        # removing slashes from filename
        filename = filename.replace('/', '-')
        return filename


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class GtCompanyRegistry:
    def __init__(self):
        self.registry = {}

    def read_company_registry_from_json(self):
        path_to_json_file = path.abspath(path.join(path.dirname(__file__), "../../data", "company_info.json"))
        with open(path_to_json_file, encoding="utf-8") as fp:
            self.registry = json.load(fp)


# ・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・・
class GtDocsToPrintList:
    def __init__(self):
        self.document_list: [GtComDocumentToPrint] = []
        self.companies_registry = GtCompanyRegistry()

    def read_company_registry_from_json(self):
        self.companies_registry.read_company_registry_from_json()
        print(f"Found {len(self.companies_registry.registry['companies'])} companies records in the registry:")
        for index, (key, value) in enumerate(self.companies_registry.registry.items()):
            print(f"{index + 1}) {key}")
        print("---------------------")

    def find_company_in_registry(self, shortname: str) -> GtCompany:
        if shortname in self.companies_registry.registry["companies"].keys():
            new_company = GtCompany(short_title=shortname,
                                    full_name=self.companies_registry.registry["companies"][shortname][
                                        "full_name"].upper(),
                                    full_name_cn=self.companies_registry.registry["companies"][shortname][
                                        "full_name_cn"],
                                    address_line=self.companies_registry.registry["companies"][shortname][
                                        "address_line"],
                                    address_line_cn=self.companies_registry.registry["companies"][shortname][
                                        "address_line_cn"] if 'address_line_cn' in
                                                              self.companies_registry.registry["companies"][
                                                                  shortname] else '',
                                    contact_name=self.companies_registry.registry["companies"][shortname][
                                        "contact_name"],
                                    contact_email=self.companies_registry.registry["companies"][shortname][
                                        "contact_email"],
                                    phone_no=self.companies_registry.registry["companies"][shortname]["phone_no"],
                                    fax_no=self.companies_registry.registry["companies"][shortname]["fax_no"],
                                    bank_info_usd=self.companies_registry.registry["companies"][shortname][
                                        "bank_info_usd"],
                                    bank_info_cny=self.companies_registry.registry["companies"][shortname][
                                        "bank_info_cny"])
            return new_company

    def return_contract_date_number_and_profile_name(self, contract_type: str, currency: str) -> (str, str, str):
        if contract_type in self.companies_registry.registry["contracts"].keys():
            contract_date = self.companies_registry.registry["contracts"][contract_type][currency]["contract_date"]
            contract_number = self.companies_registry.registry["contracts"][contract_type][currency]["contract_number"]
            profile_name = self.companies_registry.registry["contracts"][contract_type][currency]["profile_name"]
        else:
            raise KeyError(f"Contract '{contract_type}' info wasn't found in registry")

        return contract_date, contract_number, profile_name

    def get_orders_from_file(self, filepath: str, ignore_missing_registry_info: bool = False):
        if not len(self.companies_registry.registry):
            raise FileNotFoundError("Company registry isn't initiated or empty")
        wb = openpyxl.load_workbook(filepath)
        ws = wb.active
        print(f"Searching for orders in {filepath}")
        for row in ws.iter_rows():
            if row[0].value in ["CNY", "USD"]:
                try:
                    new_order = GtOrder(currency=row[0].value.upper(),
                                        seller_name=row[1].value.upper(),
                                        supplier_name=row[1].value.upper(),  # same as b4
                                        buyer_name=row[2].value.upper(),
                                        supplier_order_id=row[3].value.strip(),
                                        gt_order_id=row[4].value.strip(),
                                        client_order_id=row[5].value.strip() if row[5].value is not None else None,
                                        contract_type=row[6].value.strip(),
                                        pi_number=row[7].value,
                                        pi_date=row[8].value,
                                        pi_delivery_date=row[9].value,
                                        ci_number=row[10].value,
                                        ci_date=row[11].value,
                                        ci_delivery_date=row[12].value,
                                        shipment_terms=row[13].value.upper(),
                                        contract_terms=row[14].value,
                                        container_no=row[15].value,
                                        seal_no=row[16].value
                                        )
                except (TypeError, AttributeError, ValueError) as e:
                    raise TypeError(f'{e} (row number: {row[0].row})')
                try:
                    new_order.placement_date = row[18].value
                except IndexError:
                    pass  # in case timestamp column is deleted

                new_order.contract_date, new_order.contract_number, profile_name = self.return_contract_date_number_and_profile_name(
                    contract_type=new_order.contract_type,
                    currency=new_order.currency)
                new_order.update_base_name()
                new_order.intermediary_name = profile_name

                new_document = GtComDocumentToPrint(base_order=new_order,
                                                    seller=self.find_company_in_registry(row[1].value),
                                                    buyer=self.find_company_in_registry(row[2].value),
                                                    intermediary=self.find_company_in_registry(
                                                        new_order.intermediary_name),
                                                    status=row[17].value)

                if not ignore_missing_registry_info:
                    if (new_document.base_order.currency == "CNY" and new_document.seller.bank_info_cny is None) or \
                            (new_document.base_order.currency == "USD" and new_document.seller.bank_info_usd is None):
                        raise ValueError(f"Company '{new_order.seller_name}' has no {new_order.currency} account")

            if row[0].value == "#" and new_document:
                try:
                    new_item = GtItem(hs_code=row[1].value,
                                      article=str(row[2].value),
                                      trademark=row[3].value,
                                      name=row[4].value,
                                      model=row[5].value,
                                      quantity_pcs=int(row[6].value),
                                      quantity_ctns=int(row[8].value),
                                      item_price=int(round(float(row[7].value) * 100)),
                                      weight_gross_kg=int(round(float(row[9].value) * 100)),
                                      weight_net_kg=int(round(float(row[10].value) * 100)),
                                      volume_m3=int(round(float(row[11].value) * 100)))
                    new_order.item_list.append(new_item)
                    del new_item
                except (TypeError, AttributeError, ValueError) as e:
                    raise TypeError(f'{e} (row number: {row[0].row})')
            if row[0].value == "$end_order":
                self.document_list.append(new_document)
                # print(f"Appending {new_order.combined_name}:")
                # for index, item in enumerate(new_order.item_list):
                #     print(f"{index + 1}) {item.model}")
                del new_document
            if row[0].value == "$end_file":
                print("---------------------")
                print(f"Found {len(self.document_list)} orders")
                break
        wb.close()


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
    # gt_list = GtDocsToPrintList()
    # gt_list.read_company_registry_from_json()
    # order_file_filepath = path.abspath(path.join(path.dirname(__file__), '../../input', 'orders.xlsx'))
    # gt_list.get_orders_from_file(filepath=order_file_filepath)
