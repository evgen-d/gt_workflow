# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
gt_file_manager.py - contains class GTFileManager that keeps track and updates a copy of a provided file.
"""

import os
import shutil


# =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
class GTFileManager:
    """
    Class manages one selected file: fetch copies of the Onedrive 'master' file and makes reserve copy of the 'local' file.
    """
    def __init__(self, remote_filepath: str, local_filepath: str):
        self.remote_filepath = remote_filepath
        self.local_filepath = local_filepath
        self.local_file_updated = False  # means the local file hasn't been updated

    def make_reserve_copy(self, filepath: str):
        """Makes a reserve copy of the provided file if this file already exists. """
        if os.path.exists(filepath):
            reserved_copy_filename = self.local_filepath.replace(".", "_copy.")
            shutil.copy(filepath, reserved_copy_filename)

    def save_and_get(self, source_filepath: str, destination_filepath: str):
        """Creates reserve copy of the destination_filepath and overwrites it with source_filepath"""
        self.make_reserve_copy(destination_filepath)
        shutil.copy(source_filepath, destination_filepath)
        print(f'Copied {source_filepath:}\nto --> {destination_filepath}')

    def get(self):
        """Copies order table from OneDrive order folder_filepath to the project directory."""
        self.save_and_get(self.remote_filepath, self.local_filepath)
        self.local_file_updated = True

    def _push(self):
        """Copies local order table to OneDrive. Be careful with that! since it overwrites original file that people actually use."""
        self.save_and_get(self.local_filepath, self.remote_filepath)


# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    pass
