"""
gt_file_manager - this file contains functions to identify and move file to specific folder
"""

import os
import re
import shutil

from gt_process_manager.gt_basic.gt_order import GtOrder
from gt_process_manager.gt_order_table.gt_order_table_data_fetcher import GtOrderExcelFetcher
from gt_process_manager.gt_pdf_miners.gt_pdf_miners import PDFMiner

document_type_folder_dict = {
    'GT GROUP DOCS': ['PI_CI_PL_', 'CI_PL_', 'PI_', 'PI_ORIGINAL_', 'PI_SC_ORIGINAL_'],
    "PAYMENTS\\TO SUPPLIER": ['BOS', 'BOC', 'SC_DA', 'SC'],
    'PAYMENTS\\FROM CLIENT': ['SC_CA', 'FN', 'AL', 'AL_PO', 'TN'],
    'SUPPLIER DOCS': ['TL_BL', 'BL', 'ED', 'PI_CI_PL', 'CI_PL', 'PI', 'PI_ORIGINAL', 'PI_SC_ORIGINAL'],
    'GUITANG DOCS': []
}

LOADING_PHOTOS_FOLDER_NAME = "LOADING PHOTOS"


def invert_dict(input_dict: dict) -> dict:
    """
    Inverts dictionary, makes from this {'a': ['a1', 'a2'], 'b': ['b1', 'b2']}:
    -> this: {'a1': 'a', 'a2': 'a', 'b1': 'b', 'b2': 'b'}

    Args:
        input_dict: dict to process

    Returns:
        processed dict

    """
    inverted_dict = {}
    for key, value_list in input_dict.items():
        for value in value_list:
            inverted_dict[value] = key

    return inverted_dict


def get_unique_filename_for_output_directory(filename: str, output_directory_path: str) -> str:
    """
    This function checks if directory already has 'original_filename.xxx',
    if yes, it tries to make a new name by this template: 'filename_#.xxx'
    Continues until it has found a unique original_filename, then it returns it.

    Args:
        filename: original_filename to check
        output_directory_path: path do directory

    Returns:
        unique original_filename

    Raises:
        ValueError if original_filename is None

    """
    if not filename:
        raise ValueError('No original_filename provided')
    output_filename = os.path.join(output_directory_path, filename)
    file_index_counter = 1
    while os.path.exists(output_filename):
        output_filename = os.path.join(output_directory_path, filename.replace('.', f'_{file_index_counter}.'))
        file_index_counter += 1
    return output_filename


def get_destination_subfolder_name(filename: str) -> str | None:
    """
    Function finds document type from the filename str
    and returns corresponded folder location where file is needed to be placed.

    Args:
        filename: filename, like this: 'PAYMENT_JINGTAI_JN1-21_GT24PAT0065_JN1-21_SC_CA.pdf'

    Returns:
        folder name: i.e. 'GT Group docs', 'Payment\\To supplier', etc.
    """
    for key, value in document_type_folder_dict.items():
        name_list = '|'.join(value)  # makes str like this: 'AL|FN|SC|SC_CA
        pattern = re.compile(r'.*_(val)\.\w{1,4}'.replace('val', name_list))
        if re.match(pattern=pattern, string=filename):
            return key
    return None


def get_gt_order_id(filename: str) -> str | None:
    """
    Function gets GT order number from filename, will find order numbers like this:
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

    Args:
        filename: filename, like this: 'PAYMENT_JINGTAI_JN1-21_GT24PAT0065_JN1-21_SC_CA.pdf'

    Returns:

    """
    res = re.search(pattern=re.compile(PDFMiner.GT_ID_PATTERN), string=filename)
    if res:
        return res.group(1)
    else:
        return None


def get_year_from_gt_order_id(gt_order_id: str) -> str | None:
    """
    Function gets year value from GT order_id and returns it as four-digit year string.

    Args:
        gt_order_id: i.e. 'GT22PAT0065'

    Returns:
        year with four digits, i.e. '2022'

    """
    pattern = re.compile(r'GT(\d{2})')
    res = re.search(pattern=pattern, string=gt_order_id)
    if res:
        return '20' + res.group(1)
    else:
        return None


def get_supplier_name_from_gt_order_id(filename: str, gt_order_id: str = None) -> str | None:
    """
    Function finds supplier name in filename

    Args:
        filename: filename, like this: 'PAYMENT_JINGTAI_JN1-21_GT24PAT0065_JN1-21_SC_CA.pdf'
        gt_order_id: i.e. 'GT22PAT0065'

    Returns:
        supplier's name as string

    """
    if gt_order_id is None or gt_order_id not in filename:
        return None

    # we are looking for supplier's name in the left side of gt_order_id
    # PAYMENT_JINGTAI_JN1-21 <- here _GT24PAT0065_JN1-21_SC_CA.pdf
    str_with_supplier = filename.split(gt_order_id)[0]

    # now we have to cut out supplier's order id
    str_with_supplier_parts = str_with_supplier.split('_')
    str_with_supplier = '_'.join(str_with_supplier_parts[:-2])

    # now we need to cut out different PAYMENTS and extra symbols, like (±)
    to_cut_out_list = ['(±)']
    to_cut_out_list.extend(list(PDFMiner.RECOGNIZED_PAYMENT_TYPES_DICT.keys()))
    # sorting to put longest keys first to make it replace longer types, like BALANCE_PAYMENT first
    to_cut_out_list = sorted(to_cut_out_list, key=len, reverse=True)
    for to_cut_str in to_cut_out_list:
        str_with_supplier = str_with_supplier.replace(to_cut_str, '')

    # now we need to trim extra '_'
    str_with_supplier = str_with_supplier.strip('_')

    return str_with_supplier


def get_file_destination(filename: str, target_root_folder: str, suppliers_special_dict: dict) -> str | None:
    """
    Function tries to find correct folder for file by parsing its filename.

    Args:
        filename: target file filename
        target_root_folder: root folder with order files (e.g. 'CLIENTS')
        suppliers_special_dict: dict for special cases when Supplier from filename doesn't match folder

    Returns:
        Correct relative folder name (e.g. Payments\\From client' or 'Supplier docs) or None

    """
    gt_order_id = get_gt_order_id(filename=filename)
    if gt_order_id is None:
        print(f"{filename} - gt_order_id is not found.")
        return None

    destination_subfolder = get_destination_subfolder_name(filename=filename)
    if destination_subfolder is None:
        print(f"{filename} - destination folder wasn't found.")
        return None

    year = get_year_from_gt_order_id(gt_order_id=gt_order_id)
    if year is None:
        print(f"'{gt_order_id}' - can't find order's year from gt_order_id.")
        return None

    supplier = get_supplier_name_from_gt_order_id(filename=filename, gt_order_id=gt_order_id)
    if supplier is None:
        print(f"'{filename}' - can't parse supplier name.")
        return None

    # looking for special folder names
    supplier_folder = suppliers_special_dict[supplier] if supplier in suppliers_special_dict else supplier
    order_folder_path = os.path.abspath(
        os.path.join(target_root_folder, supplier_folder, year, gt_order_id, destination_subfolder))
    if not os.path.exists(order_folder_path):
        print(f"'{order_folder_path}' - folder doesn't exist")
        return None

    return order_folder_path


def get_file_destination_for_photo(base_name: str, target_root_folder: str,
                                   suppliers_special_dict: dict) -> str | None:
    """
    Function tries to find correct folder for a pictures by parsing its folder name.
    Pictures should be located in folder with a name of order (e.g. GT21PAT0039)

    Args:
        base_name: order base name, like 'POTERE_HYA200_GT21PAT0001_PT3-21' - without suffixes and extensions
        target_root_folder: root folder with order files (e.g. 'CLIENTS')
        suppliers_special_dict: dict for special cases when Supplier from filename doesn't match folder

    Returns:
        Correct relative folder name (e.g. Payments\\From client' or 'Supplier docs) or None

    """
    gt_order_id = get_gt_order_id(filename=base_name)
    if gt_order_id is None:
        print(f"{base_name} - gt_order_id is not found.")
        return None

    destination_subfolder = LOADING_PHOTOS_FOLDER_NAME

    year = get_year_from_gt_order_id(gt_order_id=gt_order_id)
    if year is None:
        print(f"'{gt_order_id}' - can't find order's year from gt_order_id.")
        return None

    supplier = get_supplier_name_from_gt_order_id(filename=base_name, gt_order_id=gt_order_id)
    if supplier is None:
        print(f"'{base_name}' - can't parse supplier name.")
        return None

    # looking for special folder names
    supplier_folder = suppliers_special_dict[supplier] if supplier in suppliers_special_dict else supplier
    order_folder_path = os.path.abspath(
        os.path.join(target_root_folder, supplier_folder, year, gt_order_id, destination_subfolder))

    return order_folder_path


def move_files(input_folder: str, target_root_folder: str, suppliers_special_dict: dict):
    """
    Function goes through files in folder and tries to find a correct path for every file.
    If correct path was found, asks user permission to move the file.

    Args:
        input_folder: folder where to look for files
        target_root_folder: root folder with order files (e.g. 'CLIENTS')
        suppliers_special_dict: dict for special cases when Supplier from filename doesn't match folder

    """
    # initializing tools for reading from the order file
    input_folder_full_path = os.path.abspath(input_folder)

    file_list = os.listdir(input_folder_full_path)
    for i, file in enumerate(file_list, start=1):
        # If it is a folder - skip
        if os.path.isdir(os.path.join(input_folder_full_path, file)):
            continue

        # process for normal documents - getting destination from filename
        correct_folder_path_for_file = get_file_destination(filename=file, target_root_folder=target_root_folder,
                                                            suppliers_special_dict=suppliers_special_dict)
        if correct_folder_path_for_file is None:
            print(f"\n({i}/{len(file_list)}) Correct folder for {file} wasn't found.")
            continue

        # prompt user and move the file
        inp = input(f"\n({i}/{len(file_list)}) Move file {file} to {correct_folder_path_for_file} (y/n)? ")
        if inp.lower() == 'y':
            dest_full_filepath = os.path.join(correct_folder_path_for_file, file)
            if os.path.exists(dest_full_filepath):
                dest_alt_full_filepath = get_unique_filename_for_output_directory(filename=file,
                                                                                  output_directory_path=correct_folder_path_for_file)
                inp = input(
                    f"{dest_full_filepath} already exists.\nReplace (r) / Skip (s) / Rename to '{os.path.basename(dest_alt_full_filepath)}' (n)? ")
                if inp == 'r':
                    shutil.move(src=os.path.join(input_folder_full_path, file), dst=dest_full_filepath)
                    print(f"'{file}' copied to {correct_folder_path_for_file}")
                elif inp == 's':
                    print(f"'{file}' skipped.")
                elif inp == 'n':
                    # rename and move
                    shutil.move(src=os.path.join(input_folder_full_path, file), dst=dest_alt_full_filepath)
                    print(f"{os.path.basename(dest_alt_full_filepath)} copied to {correct_folder_path_for_file}")
                else:
                    print(f"{inp} unrecognized command, '{file}' skipped.")
            else:
                shutil.move(src=os.path.join(input_folder_full_path, file), dst=dest_full_filepath)
                print(f"'{file}' copied to {correct_folder_path_for_file}")
        else:
            print(f"'{file}' skipped.")


def move_pictures(input_folder: str, target_root_folder: str, suppliers_special_dict: dict,
                  order_info_fetcher: GtOrderExcelFetcher):
    """
    Function goes through pictures in folder and tries to find a folder for every picture.
    If correct path was found, asks user permission to move the file.

    Args:
        input_folder: folder where to look for files
        target_root_folder: root folder with order files (e.g. 'CLIENTS')
        suppliers_special_dict: dict for special cases when Supplier from filename doesn't match folder
        order_info_fetcher: used for fetching supplier info for making full path for pictures

    """
    # initializing tools for reading from the order file
    input_folder_full_path = os.path.abspath(input_folder)
    picture_list = os.listdir(input_folder_full_path)

    folder_name = os.path.split(os.path.split(input_folder_full_path)[0])[1]
    gt_order_id = get_gt_order_id(filename=folder_name)
    if gt_order_id is None:
        raise NameError(f"Can't find gt_order_id in '{input_folder}' name")
    related_orders = order_info_fetcher.fetch_order_by(search_value=gt_order_id, column='GTG ORDER #')
    if len(related_orders) > 1 or []:
        # for related orders we only tolerate a single result
        raise LookupError(f"Found multiple orders for {gt_order_id} in order table")

    # we should get only one order
    order: GtOrder = related_orders[0]

    # making base name and finding correct folder for it
    order.update_base_name()
    correct_folder_path_for_file = get_file_destination_for_photo(base_name=order.base_name,
                                                                  target_root_folder=target_root_folder,
                                                                  suppliers_special_dict=suppliers_special_dict)

    if correct_folder_path_for_file is None:
        raise NameError(f"Can't find correct folder for '{order.base_name}'")

    if not os.path.exists():
        print(f"Creating folder '{correct_folder_path_for_file}'")
        os.mkdir(correct_folder_path_for_file)

    for i, file in enumerate(picture_list, start=1):
        # If it is a folder - skip
        if os.path.isdir(os.path.join(input_folder_full_path, file)):
            continue

        file_name, file_extension = os.path.splitext(file)

        # if it is not picture - skip
        if file_extension in ['.jpg', '.jpeg', '.png', '.bmp', '.webp']:
            dest_full_filepath = os.path.join(correct_folder_path_for_file, file)
            shutil.move(src=os.path.join(input_folder_full_path, file), dst=dest_full_filepath)
            print(f"'{file}' copied to {correct_folder_path_for_file}")


def get_year_folder_list(target_root_folder: str) -> [str]:
    """
    Recursively finds all folders which name is "20xx" in target_root_folder.
    Args:
        target_root_folder: folder inside which to search for

    Returns:
        list of full paths to year folders

    """
    order_folder_list = []
    for file in os.listdir(target_root_folder):
        folder_path = os.path.join(target_root_folder, file)
        if os.path.isdir(folder_path):
            if re.match(pattern=re.compile(r'(20\d{2})'), string=file):
                order_folder_list.append(folder_path)
            else:
                order_folder_list.extend(get_year_folder_list(target_root_folder=folder_path))
    return order_folder_list


def get_order_folder_structure(target_folder: str) -> str:
    """
    Recursively goes through list of all folders within folder and returns it as a list.

    Args:
        target_folder: target_folder to go through

    Returns:
        list of paths to all folders inside the target_folder

    """
    folder_list = []
    for file in os.listdir(target_folder):
        folder_path = os.path.join(target_folder, file)
        if os.path.isdir(folder_path):
            folder_list.append(file)
            inner_folders = get_order_folder_structure(target_folder=folder_path)
            for inner_folder in inner_folders:
                folder_list.append(os.path.join(file, inner_folder))

    return folder_list


def check_order_subfolders(order_folder: str) -> str:
    """
    Checks if suborders inside order_folder comply to the naming convention from document_type_folder_dict/

    Args:
        order_folder:order_folder

    Returns:
        error report (str)

    """
    print(f'checking {order_folder}')
    problems_list: str = ''
    ret_str = ''
    n = 1
    for key in document_type_folder_dict.keys():
        target_folder_path = os.path.join(order_folder, key)
        if not os.path.exists(target_folder_path):
            problems_list = problems_list + f"{n}) '{key}' wasn't found\n"
            n += 1

    if len(problems_list):
        folder_structure = get_order_folder_structure(target_folder=order_folder)
        folder_structure_str = '\n'.join(folder_structure)
        ret_str = f"**********************************\n" \
                  f"{order_folder}\n" \
                  f"{folder_structure_str}\n" \
                  f"\nproblems found: \n" \
                  f"{problems_list}\n"

    return ret_str


def check_order_folder(target_root_folder: str) -> str:
    """
    Finds all year folders ("20xx" within check_order_folder and performs check_order_subfolders inside every folder inside.

    Args:
        target_root_folder: target_folder

    Returns:
        error report (str)

    """
    order_folder_list = get_year_folder_list(target_root_folder=target_root_folder)
    ret_str = ''
    for year_folder in order_folder_list:
        for order_folder in os.listdir(year_folder):
            order_folder_path = os.path.join(year_folder, order_folder)
            if os.path.isdir(order_folder_path):
                ret_str = ret_str + check_order_subfolders(order_folder=order_folder_path)
    return ret_str


def rename_folders(folder_path: str, rename_dict: dict):
    """
    Recursively goes through list of all folders within folder and if folder name is in rename_dict - renames it accordingly.

    Args:
        folder_path: target folder
        rename_dict: renaming rules dict ({'folder_to_rename': 'correct_name'}

    """
    if os.path.isdir(folder_path):
        file_list = os.listdir(folder_path)
        for folder_name in file_list:
            current_folder_path = os.path.abspath(os.path.join(folder_path, folder_name))
            if os.path.isdir(current_folder_path):
                rename_folders(folder_path=current_folder_path, rename_dict=rename_dict)
                if folder_name in rename_dict:
                    if rename_dict[folder_name] != '':
                        dest_full_path = os.path.abspath(os.path.join(folder_path, rename_dict[folder_name]))
                        print(f'{current_folder_path} ->\n  -> {dest_full_path}')
                        os.rename(current_folder_path, dest_full_path)
            else:
                pass  # if it is a file - skip it


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
