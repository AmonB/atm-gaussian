# coding=utf-8
import os
import numpy as np
import pandas as pd
import linecache


# Usage   : python3 ecd.py
# Author  : Amon
# Email   : amon_belmont@163.com


def get_name():
    a = os.listdir(os.getcwd())
    out_list = []
    for i in a:
        if i.endswith(".out"):
            out_list.append(i)
        if i.endswith(".log"):
            out_list.append(i)
    return sorted(out_list)


def get_ecd(file: str):
    lines = linecache.getlines(file)
    excited_state = []
    elf = []
    index_excited_state = []
    r_vel = []
    r_len = []
    num = []
    delta_E = []
    lambda_nm = []
    f = []
    line_counter = 0
    index_r_vel = 0
    nstate = 0
    index_r_len = 0
    index_excited_state_end = 0

    for line in lines:
        # get line index
        line_counter += 1

        # get nstate
        if "9/41=" in line:
            nstate = line.split(",")[0]
            nstate = nstate.split("=")[-1]

        # get R(velocity) index
        if "R(velocity)" in line:
            index_r_vel = line_counter

        # get R(length) index
        if "R(length)" in line:
            index_r_len = line_counter

        # locate Excited State
        if "Excited State  " in line:
            elf.append(line.split())
            index_excited_state.append(line_counter)
        if "SavETr:" in line:
            index_excited_state_end = line_counter

    # get R(velocity)
    r_vel_matrix = lines[index_r_vel:index_r_vel + int(nstate)]
    for line in r_vel_matrix:
        r_vel.append(line.split()[4])

    # get R(length)
    r_len_matrix = lines[index_r_len:index_r_len + int(nstate)]
    for line in r_len_matrix:
        r_len.append(line.split()[4])

    # get ΔE(eV) lambda_nm f
    for line in elf:
        num.append(line[2][:-1])
        delta_E.append(line[4])
        lambda_nm.append(line[6])
        f.append(line[8][2:])

    # get Exited State and CI coefficient
    for i in range(int(nstate)):
        # get Excited State 1
        if i == 0:
            excited_state.append(lines[index_excited_state[i]:index_excited_state[i + 1] - 5])
        # get Excited State 2:-2
        elif i < len(index_excited_state) - 1:
            excited_state.append(lines[index_excited_state[i]:index_excited_state[i + 1] - 2])
        # get Excited State -1
        else:
            excited_state.append(lines[index_excited_state[i]:index_excited_state_end - 1])

    e_s = [[] for _ in range(int(nstate))]
    CI = [[] for _ in range(int(nstate))]
    for item in excited_state:
        for line in item:
            line = list(filter(None, line.split("  ")))
            e_s[excited_state.index(item)].append(line[0])
            CI[excited_state.index(item)].append(line[1][:-1])

    # Construct the results matrix
    matrix = [[] for _ in range(int(nstate))]
    for i in range(int(nstate)):
        matrix[i] = np.empty([8, len(e_s[i])], dtype=object)
        matrix[i][0][0] = num[i]
        matrix[i][1] = e_s[i]
        matrix[i][2] = CI[i]
        matrix[i][3][0] = delta_E[i]
        matrix[i][4][0] = lambda_nm[i]
        matrix[i][5][0] = f[i]
        matrix[i][6][0] = r_vel[i]
        matrix[i][7][0] = r_len[i]
        matrix[i] = pd.DataFrame(matrix[i]).transpose()

    filename_header = ["Filename:", "", file, "", "", "", "", ""]
    title = pd.DataFrame(["Num", "Excited states", "CI Coefficient", "ΔE (eV)", "λ (nm)",
                          "f", "R(vel)", "R(len)"]).transpose()
    out_array = np.column_stack(filename_header)
    out_array = pd.DataFrame(out_array)
    out_array = pd.concat([out_array, title], axis=0, ignore_index=True)
    for item in matrix:
        out_array = pd.concat([out_array, item], axis=0, ignore_index=True)

    return out_array


def save_to_one_excel():
    # save as .xlsx file
    writer = pd.ExcelWriter("ECD_summary.xlsx", engine='xlsxwriter')

    for file in get_name():
        out_array = get_ecd(file)
        out_array.to_excel(writer, index=False, header=False, sheet_name=file)

        # format sheet
        sheet_table = writer.sheets[file]
        fmt1 = writer.book.add_format({"font_name": "Times New Romance",
                                       "align": "center",
                                       "font_size": "10",
                                       })
        header_format = writer.book.add_format({"font_name": "Times New Romance",
                                                "align": "center",
                                                "font_size": "10",
                                                "italic": True
                                                })
        filename_format = writer.book.add_format({"font_name": "Times New Romance",
                                                  "align": "center",
                                                  "font_size": "12",
                                                  })
        sheet_table.set_column('A:Z', None, fmt1)
        sheet_table.set_row(0, None, filename_format)
        sheet_table.set_row(1, None, header_format)
        sheet_table.set_column('B:B', 12, fmt1)
        sheet_table.set_column('C:C', 12, fmt1)

    writer.close()


def save_to_separate_excel():
    for file in get_name():
        writer = pd.ExcelWriter("ECD_"+file[:-4]+".xlsx", engine='xlsxwriter')
        out_array = get_ecd(file)
        out_array.to_excel(writer, index=False, header=False, sheet_name=file)

        # format sheet
        sheet_table = writer.sheets[file]
        fmt1 = writer.book.add_format({"font_name": "Times New Romance",
                                       "align": "center",
                                       "font_size": "10",
                                       })
        header_format = writer.book.add_format({"font_name": "Times New Romance",
                                                "align": "center",
                                                "font_size": "10",
                                                "italic": True
                                                })
        filename_format = writer.book.add_format({"font_name": "Times New Romance",
                                                  "align": "center",
                                                  "font_size": "12",
                                                  })
        sheet_table.set_column('A:Z', None, fmt1)
        sheet_table.set_row(0, None, filename_format)
        sheet_table.set_row(1, None, header_format)
        sheet_table.set_column('B:B', 12, fmt1)
        sheet_table.set_column('C:C', 12, fmt1)
        writer.close()


def main():
    save_to_one_excel()
    #save_to_separate_excel()


if __name__ == '__main__':
    main()
