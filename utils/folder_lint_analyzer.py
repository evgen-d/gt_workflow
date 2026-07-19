# (つ˵•́ω•̀˵)つ━☆ﾟ.*･｡ﾟ҉  Ilya, 2021
"""
folder_lint_analyzer.py - script that shows most common errors in folder names
"""

import pandas as pd
from gt_process_manager.gt_files.gt_file_manager import document_type_folder_dict

# ☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆.。.:*・°☆
if __name__ == '__main__':
    # opening
    with open('folder_check.txt', 'r', encoding='utf8') as file:
        lines = file.readlines()

    # getting the list of correct names
    correct_names_list = []
    for key in document_type_folder_dict.keys():
        if '\\' in key:
            folder_names = key.split('\\')
            correct_names_list.extend(folder_names)
        else:
            correct_names_list.append(key)
    correct_names_list = list(set(correct_names_list))
    print(f'correct name list: {correct_names_list}')

    # getting list of problematic folder names
    folder_names_list = []
    for line in lines:
        if line.startswith('*') or line.startswith('C:') or ')' in line or line == '\n' or 'problems found:' in line:
            pass
        else:
            line = line.rstrip()
            if '\\' in line:
                line = line.split('\\')[-1]
            if line not in correct_names_list:
                folder_names_list.append(line)

    # feeding it into pandas for evaluation
    df = pd.DataFrame(folder_names_list, columns=["folder"])
    count_df = df.groupby(["folder"], as_index=False).agg(count=("folder", "count"))
    count_df = count_df.sort_values(by=["count"], ascending=False).reset_index()
    count_df = count_df.assign(rename_to="")
    count_df = count_df[['folder', 'rename_to', 'count']]
    print(count_df)

    count_df.to_csv('errors.csv')
