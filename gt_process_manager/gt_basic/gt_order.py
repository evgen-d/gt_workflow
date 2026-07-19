# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_order.py - contains classes representing items and orders for GT Group
"""

import datetime
from dataclasses import dataclass, field


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass()
class GtItem:
    """Class to store one item (SKU/article) inside the order."""
    # TODO technically speaking, item should be without quantity and total weight, volume, etc.
    hs_code: str
    article: str
    trademark: str
    name: str
    model: str
    quantity_pcs: int = 0
    quantity_ctns: int = 0
    item_price: int = 0  # in int, multiplied by 100
    weight_gross_kg: int = 0  # in int, multiplied by 100
    weight_net_kg: int = 0  # in int, multiplied by 100
    volume_m3: int = 0  # in int, multiplied by 100
    item_total_price: int = field(init=False)

    def __post_init__(self):
        """Calculates totals and cleans str values from extra spaces."""
        self.item_total_price = self.item_price * self.quantity_pcs
        self.article = self.article.strip()
        self.trademark = self.trademark.upper().strip()
        self.name = self.name.upper().strip()
        self.model = self.model.upper().strip()


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass(order=True)
class GtCompany:
    """Class represents company, which can be used in order classes Supplier, Buyer or Intermediary."""
    short_title: str
    full_name: str
    full_name_cn: str
    address_line: str
    address_line_cn: str
    contact_name: str
    contact_email: str
    phone_no: str
    fax_no: str
    bank_info_usd: [str]
    bank_info_cny: [str]


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
@dataclass(repr=True)
class GtOrder:
    """Basic order class, used for processing documents."""
    # 'main' attributes (those parameters are using for naming)
    gt_order_id: str = None  # this attribute is considered a key value (found in bank documents)
    supplier_name: str = None  # this attribute is considered a key value (found in ED documents)
    supplier_order_id: str = None
    client_order_id: str = None
    base_name: str = None

    # logistics-related attributes
    container_no: str = None  # this attribute is considered a key value (found in ED, BL and BL TL documents)
    seal_no: str = None
    net_weight: str = None
    volume: str = None
    ctns: str = None

    # PI, CI, PL related attributes
    seller_name: str = None  # usually equals supplier_name
    intermediary_name: str = None
    buyer_name: str = None
    currency: str = None
    internal_order_id: str = None  # not used?
    contract_type: str = None
    contract_date: str = None
    contract_number: str = None
    pi_number: str = None
    pi_date: datetime.datetime = None
    pi_delivery_date: datetime.datetime = None
    ci_number: str = None
    ci_date: datetime.datetime = None
    ci_delivery_date: datetime.datetime = None
    contract_terms: str = None
    shipment_terms: str = None
    item_list: list[GtItem] = field(default_factory=lambda: [])

    # misc
    placement_date: datetime.datetime = None

    def __post_init__(self):
        if self.check_if_complete():
            self.base_name = self._make_base_name()

    def check_if_complete(self) -> bool:
        """
        Checks if all three attributes that are mandatory for making a base_name are present.

        Returns:
            True if yes, all three attributes are present.
        """
        return True if self.supplier_name and self.supplier_order_id and self.gt_order_id else False

    def _make_base_name(self) -> str:
        """
        Makes a base name, for example 'POTERE_HYA200_GT21PAT0001_PT3-21'

        Returns:
            str - base name
        """
        internal_id = f'_{self.client_order_id}' if self.client_order_id else ''
        base_name = f'{self.supplier_name}_{self.supplier_order_id}_{self.gt_order_id}{internal_id}'
        base_name = base_name.replace('/', '-')  # OS doesn't like slashes in filenames!
        return base_name

    def update_base_name(self) -> bool:  # FIXME add exception instead of return
        """
        Checks if all required attributes are present and if True, updates self.base_name

        Returns:
            True - if all required attributes were there and base_name was updated.
        """

        if self.check_if_complete():
            self.base_name = self._make_base_name()
            return True
        else:
            return False

    def return_total_price(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.item_total_price
        return total

    def return_total_amount_pcs(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.quantity_pcs
        return total

    def return_total_amount_ctns(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.quantity_ctns
        return total

    def return_total_gross_weight(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.weight_gross_kg
        return total

    def return_total_net_weight(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.weight_net_kg
        return total

    def return_total_volume(self) -> int:
        total = 0
        for product in self.item_list:
            total += product.volume_m3
        return total

    def __eq__(self, other):
        # better to add compare attributes explicitly, besides 'base_name' don't need to be compared here
        return self.supplier_name == other.supplier_name and self.supplier_order_id == other.supplier_order_id and \
               self.gt_order_id == other.gt_order_id and self.client_order_id == other.client_order_id and \
               self.container_no == other.container_no and self.seal_no == other.seal_no and \
               self.net_weight == other.net_weight and self.volume == other.volume and self.ctns == other.ctns


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
