# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2022
"""
gt_pdf_printer.py - this file classes to print commercial documents as .pdf files (from .xlsx files).
Also it has ExcelReSaver - which takes excel files created by openpyxl and re-save it through real Excel (it helps to solve problem with no preview on iOS)
"""

import os

import win32com.client as win32


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class PDFFilePrinter
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class PDFFilePrinter:
    def __init__(self):
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @staticmethod
    def print_documents(documents_to_print_list: [str], output_folder: [str]) -> [str]:
        printed_pdf_documents_list = []

        Excel = win32.Dispatch("Excel.Application")
        Excel.Visible = False

        print("\nPrinting .pdf files:")
        for index, filename in enumerate(documents_to_print_list):
            path_to_file = os.path.abspath(os.path.join(__file__, output_folder, filename))
            wb = Excel.Workbooks.Open(path_to_file)

            ws_index_list = range(1, len(wb.WorkSheets) + 1)  # which sheets to be printed
            wb.WorkSheets(ws_index_list).Select()

            pdf_filename = filename.replace(".xlsx", ".pdf")
            path_to_pdf = os.path.abspath(os.path.join(__file__, output_folder, pdf_filename))
            print(f"({index + 1}/{len(documents_to_print_list)}) Printing {pdf_filename}")
            wb.ActiveSheet.ExportAsFixedFormat(0, path_to_pdf)
            wb.Close(True)
            printed_pdf_documents_list.append(pdf_filename)

        Excel.Application.Quit()
        return printed_pdf_documents_list


# ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#   class ExcelReSaver
# ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
class ExcelReSaver:
    def __init__(self):
        pass

    # ◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇──◇────◇─────◇──◇─◇
    @staticmethod
    def re_save_documents(documents_to_print_list: [str], output_folder: [str]) -> [str]:
        saved_document_list = []
        excel = win32.Dispatch("Excel.Application")
        excel.Visible = False
        print("\nRe-saving excel files:")
        for index, filename in enumerate(documents_to_print_list):
            path_to_file = os.path.abspath(os.path.join(__file__, output_folder, filename))
            wb = excel.Workbooks.Open(path_to_file)
            saving_path = os.path.abspath(os.path.join(__file__, output_folder, filename))
            print(f"({index + 1}/{len(documents_to_print_list)}) Saving {filename}")

            excel.DisplayAlerts = False
            wb.SaveAs(saving_path)
            excel.DisplayAlerts = True
            wb.Close(True)
            saved_document_list.append(filename)

        excel.Application.Quit()
        return saved_document_list


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == "__main__":
    pass
