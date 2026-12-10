# coding=utf-8
import os
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
import pandas as pd
import linecache


# Usage   : python3 ES.py
# Author  : Amon
# Email   : amon_belmont@163.com
# Purpose : The aim of writing this python script is to export all the Gaussian output files *.out
#           under the same directory. If your Gaussian output files are *.log, please modify line 27
#           i.endswith(".out") --> i.endswith(".log")
#           If there is any tricky error, please contact me.


def get_name():
    a = os.listdir(os.getcwd())
    out_list = []
    for i in a:
        if i.endswith(".out"):
            out_list.append(i)
    return sorted(out_list)


def get_ECF(file, file_lines):  # E: Energy C: Correction F: Frequency
    list1 = []
    list2 = []
    list3 = []
    list4 = []
    list5 = [" ", " ", " ", " "]
    out = [file]

    if "Zero-point vibrational energy          0.0 (Joules/Mol)" in str(file_lines):
        for line in file_lines:  # Get the results of corrections, Energy, and frequency
            if "Thermal correction" in line:
                list1.append(line)
            if "Zero-point correction" in line:
                list2.append(line)
            if "SCF Done:" in line:
                list3.append(line)
        EE = list3[-1].split()
        EE[4] = Decimal(EE[4]).quantize(Decimal('0.000001'), ROUND_HALF_UP)  # Energy Round half up
        out.append(str(EE[4]))
        for items in list2:
            correction = items.split()
            out.append(correction[-2])
        for items in list1:
            correction = items.split()
            out.append(correction[-1])
        out.append("0.0")
        out = pd.DataFrame(out)
        return out

    elif "Frequencies --" not in str(file_lines):  # To judge the out file whether finish.
        if "SCF Done:" not in str(file_lines):
            out.append("SCF Not Complete")
        else:
            for line in file_lines:
                if "SCF Done:" in line:
                    list3.append(line)
            EE = list3[-1].split()
            EE[4] = Decimal(EE[4]).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            out.append(str(EE[4]))
        out.extend(list5)
        out.append(" ")
        out = pd.DataFrame(out)
        return out

    else:
        for line in file_lines:  # Get the results of corrections, Energy, and frequency
            if "Thermal correction" in line:
                list1.append(line)
            if "Zero-point correction" in line:
                list2.append(line)
            if "SCF Done:" in line:
                list3.append(line)
            if "Frequencies" in line:
                list4.append(line)
        EE = list3[-1].split()
        EE[4] = Decimal(EE[4]).quantize(Decimal('0.000001'), ROUND_HALF_UP)  # Energy Round half up
        out.append(str(EE[4]))
        for items in list2:
            correction = items.split()
            out.append(correction[-2])
        for items in list1:
            correction = items.split()
            out.append(correction[-1])
        freq = list4[0].split()[2]
        out.append(freq)
        out = pd.DataFrame(out)
        return out


def get_EE(file_lines):  # EE: Sum of electronic correction and Energies
    list1 = []
    out = ["", ""]
    list2 = ["", "", "", ""]

    if "Sum of electronic" not in str(file_lines):
        out.extend(list2)
        out.append("")
        out = pd.DataFrame(out)
        return out

    else:
        for line in file_lines:
            if "Sum of electronic" in line:
                list1.append(line)
        for energy in list1:
            Energy = energy.split()
            out.append((Energy[-1]))
        out.append("")
        out = pd.DataFrame(out)
        return out


def item(file, arr):

    # get results
    emp = ["", "", "", "", "", "", "", "", ""]
    emp = pd.DataFrame(emp)
    lines = linecache.getlines(file)
    corr = get_ECF(file, lines)
    EE = get_EE(lines)
    arr = pd.concat([arr, corr], axis=1)
    arr = pd.concat([arr, EE], axis=1)
    arr = pd.concat([arr, emp], axis=1)
    return arr


def es(xlsx='Energy_Summary.xlsx'):
    title = ["Name", "SCF E", "Zero-point correction", "Thermal correction to E", "Thermal correction to H",
             "Thermal correction to G", "Freq", "ΔH", "ΔG"]
    arr = np.array([""])
    arr2 = np.row_stack(title)
    arr = pd.DataFrame(arr)
    arr2 = pd.DataFrame(arr2)
    arr_var = arr2
    arr_c = pd.DataFrame(np.array([]))

    # get the energy results and transfer into DataFrame
    file_list = get_name()
    for file in file_list:
        arr_var = item(file, arr_var)
    arr_var = arr_var.values
    arr_var = pd.DataFrame(arr_var)

    # format the matrix output, each of ten files energy results for an array
    for i in range((len(file_list) // 8) + 1):
        arr_t = arr_var.iloc[:, 24 * i + 1:24 * (i + 1) + 1]
        arr_b = pd.concat([arr2, arr_t], axis=1, ignore_index=True)
        arr_b = pd.concat([arr_b, arr], axis=0, ignore_index=True)  # add a new line
        arr_c = pd.concat([arr_c, arr_b], axis=0, ignore_index=True)
    arr_c = pd.concat([arr, arr_c], axis=0, ignore_index=True)

    # check file name
    if xlsx.endswith(".xlsx"):
        pass
    else:
        xlsx = xlsx + '.xlsx'

    # save as .xlsx file
    writer = pd.ExcelWriter(xlsx, engine='xlsxwriter')
    arr_c.to_excel(writer, index=False, header=False, sheet_name='ES')

    # select one sheet to format
    sheet_table = writer.sheets['ES']

    # format the font
    fmt1 = writer.book.add_format({"font_name": "Arial"})
    sheet_table.write(0, 0, 627.5095, fmt1)

    # set the A column width
    sheet_table.set_column('A:A', 21.25, fmt1)
    sheet_table.set_column('B:Z', 8.00, fmt1)
    writer.close()
    print("Energy Data has been exported to " + xlsx)


def ge(file):
    # get single file energy results and print on screen
    title = [f'{"Name":<24s}', f'{"SCF_E":<24s}', f'{"Zero-point_correction":<24s}', "Thermal_correction_to_E ", "Thermal_correction_to_H ",
             "Thermal_correction_to_G ", f'{"Freq":<24s}', "ΔH", "ΔG"]
    arr2 = np.row_stack(title)
    arr2 = pd.DataFrame(arr2)
    arr_var = arr2
    arr_var = item(file, arr_var)
    arr_var = arr_var.values[:-2:]
    arr_c = pd.DataFrame(arr_var, columns=[' ', ' ', ' ', ' '])
    print(arr_c.to_string(index=False))


if __name__ == '__main__':
    es()
    # ge('1 (15).out')
