# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
This script creates a sample .ini file at '../config/gt_process.ini'.
"""
import configparser

config = configparser.ConfigParser()
# config['ONEDRIVE'] = {
#     'one_drive_gt_order_table_filepath': 'D:\\OneDriveFolder\\OneDrive - GT GROUP TRADE CO., LIMITED\\common\\Orders and Shipments\\GTG ORDERS.xlsx',
#     'one_drive_order_folder': 'D:\\OneDriveFolder\\OneDrive - GT GROUP TRADE CO., LIMITED\\common\\Orders and Shipments\\CLIENTS'
# }
# config['LOCAL'] = {
#     'local_gt_order_table_folder': 'C:\\Users\\operations2\\PycharmProjects\\gt_process_manager\\data\\local_gt_order_table',
#     'local_gt_order_table_filename': 'gt_orders_local.xlsx'
# }

config['ONEDRIVE'] = {
    'one_drive_gt_order_table_filepath': 'C:\\Users\\ilyam\\OneDrive - GT GROUP TRADE CO., LIMITED\\common\\Orders and Shipments\\GTG ORDERS.xlsx',
    'one_drive_order_folder': 'C:\\Users\\ilyam\\OneDrive - GT GROUP TRADE CO., LIMITED\\common\\Orders and Shipments\\CLIENTS'
}
config['LOCAL'] = {
    'local_gt_order_table_folder': 'C:\\Users\\ilyam\\Documents\\МОИ ДОКУМЕНТЫ\\Мои Документы\\Python Projects\\gt_workflow\\data\\local_gt_order_table',
    'local_gt_order_table_filename': 'gt_orders_local.xlsx'
}

config['PDF'] = {
    'passwords': ['XIwB172pM']
}

with open('../config/gt_process.ini', 'w', encoding='utf8') as configfile:
    config.write(configfile)
