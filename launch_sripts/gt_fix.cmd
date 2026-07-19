set var="%cd%"
echo current folder path is: %var%
cd /d "C:\Users\evgen\Desktop\gt_workflow"
py -m bin.gt_fix_folder_names %var%
cd /d %var%