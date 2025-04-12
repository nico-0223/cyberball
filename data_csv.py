import re
import os
import csv


"""
This script processes a messy string representation of trial data and extracts useful information.
It aims to parse each trial's participants and duration (if present), and save it in a clean CSV format.
Entries without proper time data (represented as 'naotime') are ignored.
"""


def obtain_files(arg):
    for filename in os.listdir(arg):
        if filename.endswith(".txt"):
            file_path = os.path.join(arg, filename)
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()
                content = str("empty" if content is None else content)
            return(content)
        return None


def clean_list(arg):
    with open(arg, "r", encoding="utf-8") as file:
        arg = file.read()
        arg = str(arg)
        arg = arg.replace("Trial", "")
        arg = arg.replace(";", "") 
        arg = arg.replace("INVALID,", "") 
        arg = re.sub(r'(\])\s*(\d+:)', r'\1,\2', arg)
        arg = "{" + arg + "}"
        return arg

def dict_convert(arg):
    arg = eval(arg)
    return dict(sorted(arg.items(), key=lambda item: int(item[0])))


def dict_to_csv(data_dict): # + filename for the loop sequencing in the first function
    # Remove .txt extension and replace with .csv
    #csv_filename = os.path.splitext(filename)[0] + ".csv"
    
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

    # Define a provisory CSV filename
    csv_filename = "output.csv"
    full_path = os.path.join(desktop_path, csv_filename)

    # Write the dictionary to the CSV file
    with open(full_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Trial", "Sender", "Receiver", "Time"])  # CSV header
        for key, value in data_dict.items():
            writer.writerow([key, value[0],value[1],value[2]])

    print(f"CSV file '{csv_filename}' created on Desktop.")


def main():
    directory_path = "/Users/nic/Desktop/Cyberball 2/Dati_IC Verga/Raw_PRE/output_AA1011-1-20250120_124132.txt"
    cleanedList = clean_list(directory_path)
    dictionary = dict_convert(cleanedList)
    dict_to_csv(dictionary)



if __name__ == "__main__":
    main()


