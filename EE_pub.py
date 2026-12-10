import os
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
import pandas as pd
import linecache


def get_name():
    a = os.listdir(os.getcwd())
    out_list = []
    for i in a:
        if i.endswith(".out"):
            out_list.append(i)
    return sorted(out_list)


def thermo_table():  # E: Energy C: Correction F: Frequency
    file_list = get_name()
    out_table = [["Structures", "ZPE", "tcH", "tcG", "E", "Imaginary Frequency"]]
    for file in file_list:
        _ = []
        file_lines = linecache.getlines(file)

        # in the case of single atom
        if "Zero-point vibrational energy          0.0 (Joules/Mol)" in str(file_lines):
            for line in file_lines:  # Get the results of corrections, Energy, and frequency
                if "Zero-point correction" in line:
                    zpe = line.split()[-2]
                if "Thermal correction to Enthalpy" in line:
                    tcH = line.split()[-1]
                if "Thermal correction to Gibbs Free Energy" in line:
                    tcG = line.split()[-1]
                if "SCF Done:" in line:
                    scf = line.split()[4]
            scf = Decimal(scf).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            freq = 0.0
            out_table.append([file[:-4], zpe, tcH, tcG, str(scf), freq])

        elif "Zero-point vibrational energy" in str(file_lines):
            for line in file_lines:  # Get the results of corrections, Energy, and frequency
                if "Zero-point correction" in line:
                    zpe = line.split()[-2]
                if "Thermal correction to Enthalpy" in line:
                    tcH = line.split()[-1]
                if "Thermal correction to Gibbs Free Energy" in line:
                    tcG = line.split()[-1]
                if "SCF Done:" in line:
                    scf = line.split()[4]
                if "Frequencies" in line:
                    _.append(line)
            scf = Decimal(scf).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            freq = _[0].split()[2]
            if "-" in freq:
                freq = freq[1:] + 'i'
            else:
                freq = ""
            out_table.append([file[:-4], zpe, tcH, tcG, str(scf), freq])

        # in the case of singlet point
        else:
            for line in file_lines:
                if "SCF Done:" in line:
                    scf = line.split()[4]
            scf = Decimal(scf).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            out_table.append([file[:-4], "", "", "", str(scf), ""])

    out_table = pd.DataFrame(out_table)
    return out_table


def save_to_xlxs(xlsx, df):
    # save as .xlsx file
    if xlsx.endswith(".xlsx"):
        pass
    else:
        xlsx = xlsx + '.xlsx'
    sheet_name = xlsx[:-5]
    writer = pd.ExcelWriter(xlsx, engine='xlsxwriter')
    df.to_excel(writer, index=False, header=False, sheet_name=sheet_name)

    # select one sheet to format
    sheet_table = writer.sheets[sheet_name]

    # format the font
    fmt1 = writer.book.add_format({"font_name": "Arial"})

    sheet_table.set_column('A:Z', 8.00, fmt1)
    writer.close()
    print(f'saved to {xlsx} successfully')


if __name__ == '__main__':
    thermo_table = thermo_table()
    xlsx = 'energy_table.xlsx'
    save_to_xlxs(xlsx=xlsx, df=thermo_table)
