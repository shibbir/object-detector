import os, glob, shutil, zipfile

def change_class_by_id(zip_file: str, class_index: int):
    if(os.path.isfile(zip_file)):
        with zipfile.ZipFile(zip_file, "r") as zip_ref:
            zip_ref.extractall(f"./custom_datasets/unzipped_{class_index}")

        for file_path in glob.glob(f"./custom_datasets/unzipped_{class_index}/**/*.txt", recursive=True):
            new_lines = []

            with open(file_path, "r") as file:
                for line in file.readlines():
                    split_line = line.split(" ")
                    split_line[0] = str(class_index)
                    new_lines.append(" ".join(split_line))

            with open(file_path, "w") as file:
                file.writelines(new_lines)

        shutil.copytree(f"./custom_datasets/unzipped_{class_index}", "./custom_datasets/prepared_dataset", ignore=shutil.ignore_patterns("*.yaml"), dirs_exist_ok=True)
        shutil.rmtree(f"./custom_datasets/unzipped_{class_index}")

def change_class(zip_file: str):
    if(os.path.isfile(zip_file)):
        with zipfile.ZipFile(zip_file, "r") as zip_ref:
            zip_ref.extractall("./custom_datasets/roboflow_unzipped")

        for file_path in glob.glob(f"./custom_datasets/roboflow_unzipped/**/*.txt", recursive=True):
            new_lines = []

            with open(file_path, "r") as file:
                for line in file.readlines():
                    split_line = line.split(" ")
                    if(split_line[0] == "0"):
                        split_line[0] = str(22)
                    elif(split_line[0] == "1"):
                        split_line[0] = str(23)
                    elif(split_line[0] == "2"):
                        split_line[0] = str(3)
                    elif(split_line[0] == "3"):
                        split_line[0] = str(4)

                    new_lines.append(" ".join(split_line))

            with open(file_path, "w") as file:
                file.writelines(new_lines)

        shutil.copytree("./custom_datasets/roboflow_unzipped", "./custom_datasets/prepared_dataset", ignore=shutil.ignore_patterns("*.yaml"), dirs_exist_ok=True)
        shutil.rmtree("./custom_datasets/roboflow_unzipped")

# change_class_by_id("./custom_datasets/cyclist.zip", 3)
# change_class_by_id("./custom_datasets/give-way-sign.zip", 4)
# change_class_by_id("./custom_datasets/autobahn-entry-sign.zip", 22)
# change_class_by_id("./custom_datasets/autobahn-exit-sign.zip", 23)

change_class("./custom_datasets/roboflow-export-yolov8_v14.zip")
