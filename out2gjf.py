# coding=UTF-8
import xyz
import templates
from tqdm import tqdm
import linecache
import pandas as pd
from decimal import Decimal


def num2ele(num2elem):
    num = {'1': 'H ', '2': 'He',
           '3': 'Li', '4': 'Be', '5': 'B ', '6': 'C ', '7': 'N ', '8': 'O ', '9': 'F ', '10': 'Ne ',
           '11': 'Na ', '12': 'Mg ', '13': 'Al ', '14': 'Si ', '15': 'P  ', '16': 'S  ', '17': 'Cl ', '18': 'Ar ',
           '19': 'K  ', '20': 'Ca ', '21': 'Sc ', '22': 'Ti ', '23': 'V  ', '24': 'Cr ', '25': 'Mn ', '26': 'Fe ',
           '27': 'Co ',
           '28': 'Ni ', '29': 'Cu ', '30': 'Zn ', '31': 'Ga ', '32': 'Ge ', '33': 'As ', '34': 'Se ', '35': 'Br ',
           '36': 'Kr ',
           '37': 'Rb ', '38': 'Sr ', '39': 'Y  ', '40': 'Zr ', '41': 'Nb ', '42': 'Mo ', '43': 'Tc ', '44': 'Ru ',
           '45': 'Rh ',
           '46': 'Pd ', '47': 'Ag ', '48': 'Cd ', '49': 'In ', '50': 'Sn ', '51': 'Sb ', '52': 'Te ', '53': 'I  ',
           '54': 'Xe ',
           '55': 'Cs ', '56': 'Ba ', '71': 'Lu ', '72': 'Hf ', '73': 'Ta ', '74': 'W  ', '75': 'Re ', '76': 'Os ',
           '77': 'Ir ',
           '78': 'Pt ', '79': 'Au ', '80': 'Hg ', '81': 'Tl ', '82': 'Pb ', '83': 'Bi ', '84': 'Po ', '85': 'At ',
           '86': 'Rn ',
           '87': 'Fr ', '88': 'Ra ', '103': 'Lr  ', '104': 'Rf  ', '105': 'Db  ', '106': 'Sg  ', '107': 'Bh  ',
           '108': 'Hs  ', '109': 'Mt  ',
           '110': 'Ds  ', '111': 'Rg  ', '112': 'Cn  ', '113': 'Nh  ', '114': 'Fl  ', '115': 'Mc ', '116': 'Lv  ',
           '117': 'Ts  ', '118': 'Og  ',
           '57': 'La ', '58': 'Ce ', '59': 'Pr ', '60': 'Nd ', '61': 'Pm ', '62': 'Sm ', '63': 'Eu ', '64': 'Gd ',
           '65': 'Tb ',
           '66': 'Dy ', '67': 'Ho ', '68': 'Er ', '69': 'Tm ', '70': 'Yb ',
           '89': 'Ac ', '90': 'Th ', '91': 'Pa ', '92': 'U  ', '93': 'Np ', '94': 'Pu ', '95': 'Am ', '96': 'Cm ',
           '97': 'Bk ',
           '98': 'Cf ', '99': 'Es ', '100': 'Fm  ', '101': 'Md  ', '102': 'No  '}

    for k, v in num.items():
        if num2elem == k:
            num2elem = num[k]
    return num2elem


def opt(files=None, i=-1):
    if files is None:
        files = []
    if not files:
        files = xyz.get_name()
        for file in files:
            templates.opt(file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])
    else:
        file = str(files)
        # check file name
        if file.endswith(".out"):
            pass
        else:
            file = file + '.out'
        if i != -1:
            i = i - 1
        templates.opt(file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])


def freeze(file, i=-1):
    file = str(file)
    # check file name
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'
    if i != -1:
        i = i - 1
    templates.freeze('freeze_'+file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])


def ts(file, i=-1):
    file = str(file)
    # check file name
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'
    if i != -1:
        i = i - 1
    if file.split('_')[0] in ['freeze', 'scan']:
        ts_file = file.split('_')
        ts_file[0] = 'ts'
        ts_file = '_'.join(ts_file)
        templates.ts(ts_file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])
    else:
        templates.ts(file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])


def scan(file, i=-1):
    file = str(file)
    # check file name
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'
    if i != -1:
        i = i - 1
    templates.scan('scan_'+file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])


def sp(files, i=-1):
    if files is None:
        files = []
    if not files:
        files = xyz.get_name()
        for file in files:
            templates.sp(file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])
    else:
        file = str(files)
        # check file name
        if file.endswith(".out"):
            pass
        else:
            file = file + '.out'
        if i != -1:
            i = i - 1
        templates.sp(file[:-4] + '.gjf', xyz.get_xyz(file, i)[0])


def irc(file):
    file = str(file)
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'
    templates.irc(file[:-4]+'.gjf')


def ircsplit(file):
    if file is None:
        print("Please provide an irc output file")
    else:
        file = str(file)
        if file.endswith(".out"):
            pass
        else:
            file = file + '.out'
        tmp, NAtoms, p1_num, p2_num, opt_step_num, READ_FROM_CHK = xyz.irc_xyz(file)

        if READ_FROM_CHK:
            print("Extracting IRC to SP job...")
            for step in tqdm(range(opt_step_num)):
                if step == 0:
                    sp_filename = f"{file[:-4]}_SP{p2_num + 1:04d}.gjf"
                    templates.sp(sp_filename, "\n")
                elif step < p1_num:
                    sp_filename = f"{file[:-4]}_SP{p2_num + step + 1:04d}.gjf"
                    templates.sp(sp_filename, xyz.irc_xyz(file, step-1)[0])
                else:
                    sp_filename = f"{file[:-4]}_SP{p2_num:04d}.gjf"
                    p2_num -= 1
                    templates.sp(sp_filename, xyz.irc_xyz(file, step-1)[0])
            print("The XYZ for transition state point")
            print("\t"+f"{file[:-4]}_SP{opt_step_num-p1_num + 1:04d} is None, please check!")

        else:
            print("Extracting IRC to SP job...")
            for step in tqdm(range(opt_step_num)):
                if step < p1_num:
                    sp_filename = f"{file[:-4]}_SP{p2_num + step + 1:04d}.gjf"
                else:
                    sp_filename = f"{file[:-4]}_SP{p2_num:04d}.gjf"
                    p2_num -= 1
                templates.sp(sp_filename, xyz.irc_xyz(file, step)[0])


def irc2xyz(file):
    if file is None:
        print("Please provide an irc output file")
    else:
        file = str(file)
        if file.endswith(".out"):
            pass
        else:
            file = file + '.out'
        tmp, NAtoms, p1_num, p2_num, opt_step_num, READ_FROM_CHK = xyz.irc_xyz(file)

        if READ_FROM_CHK:
            print("Extracting IRC to XYZ files...")
            for step in tqdm(range(opt_step_num)):
                if step == 0:
                    sp_filename = f"{file[:-4]}_SP{p2_num + 1:04d}.xyz"
                    with open(sp_filename, "w") as f:

                        f.write(NAtoms + '\n')
                        f.write('Generated by ATM\n')
                        f.writelines('\n')
                        f.write('\n')
                elif step < p1_num:
                    sp_filename = f"{file[:-4]}_SP{p2_num + step + 1:04d}.xyz"
                    geom = xyz.irc_xyz(file, step-1)[0]
                    with open(sp_filename, "w") as f:
                        f.write(NAtoms + '\n')
                        f.write('Generated by ATM\n')
                        f.writelines(geom)
                        f.write('\n')
                else:
                    sp_filename = f"{file[:-4]}_SP{p2_num:04d}.xyz"
                    p2_num -= 1
                    geom = xyz.irc_xyz(file, step-1)[0]
                    with open(sp_filename, "w") as f:
                        f.write(NAtoms + '\n')
                        f.write('Generated by ATM\n')
                        f.writelines(geom)
                        f.write('\n')

            print("The XYZ for transition state point")
            print("\t"+f"{file[:-4]}_SP{opt_step_num-p1_num + 1:04d}.xyz is None, please check!")

        else:
            print("Extracting IRC to XYZ files...")
            for step in tqdm(range(opt_step_num)):
                if step < p1_num:
                    sp_filename = f"{file[:-4]}_SP{p2_num + step + 1:04d}.xyz"
                else:
                    sp_filename = f"{file[:-4]}_SP{p2_num:04d}.xyz"
                    p2_num -= 1
                geom = xyz.irc_xyz(file, step)[0]
                with open(sp_filename, "w") as f:
                    f.write(NAtoms + '\n')
                    f.write('Generated by ATM\n')
                    f.writelines(geom)
                    f.write('\n')


def freq_matrix(file: str, i=-1):
    lines = linecache.getlines(file)
    x_geom = []
    y_geom = []
    z_geom = []
    element = []
    standard_xyz_index = []
    input_xyz_index = []
    NAtoms = ''
    freq_index = []
    x_freq = []
    y_freq = []
    z_freq = []
    line_counter = 0

    # locate the xyz coordinates and fetch the atoms numbers from *.out files
    for line in lines:
        line_counter += 1
        if "Standard orientation:" in line:
            standard_xyz_index.append(line_counter)
        if "Input orientation:" in line:
            input_xyz_index.append(line_counter)
        if "NAtoms=" in line:
            NAtoms = line.split()[1]
        if "Frequencies -- " in line:
            freq_index.append(line_counter)
    if not standard_xyz_index:
        # construct the last step coordinates
        cor_xyz = lines[input_xyz_index[i] + 4:input_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            element.append(num2ele(line.split()[1]))
            x_geom.append(line.split()[3])
            y_geom.append(line.split()[4])
            z_geom.append(line.split()[5])
    else:
        # construct the last step coordinates
        cor_xyz = lines[standard_xyz_index[i] + 4:standard_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            element.append(num2ele(line.split()[1]))
            x_geom.append(line.split()[3])
            y_geom.append(line.split()[4])
            z_geom.append(line.split()[5])

    # construct freq matrix
    freq_lines = lines[freq_index[0] + 4:freq_index[0] + 4 + int(NAtoms)]
    for line in freq_lines:
        line = line.split()
        x_freq.append(line[2])
        y_freq.append(line[3])
        z_freq.append(line[4])
    geom = [x_geom, y_geom, z_geom]
    freq = [x_freq, y_freq, z_freq]
    return element, geom, NAtoms, freq


def out2rp(file, displacement=0.2):
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'

    element, geom, NAtoms, freq = freq_matrix(file, -1)

    freq = pd.DataFrame(list(freq)).transpose()
    geom = pd.DataFrame(list(geom)).transpose()
    xyz_plus = []
    xyz_minus = []

    for i in range(int(NAtoms)):
        x = Decimal(geom[0][i]) + Decimal(freq[0][i]) * Decimal(str(displacement))
        y = Decimal(geom[1][i]) + Decimal(freq[1][i]) * Decimal(str(displacement))
        z = Decimal(geom[2][i]) + Decimal(freq[2][i]) * Decimal(str(displacement))
        xyz_plus.append(" {:<14}{:>9}{:>12}{:>12}\n".format(element[i], x, y, z))

        x = Decimal(geom[0][i]) - Decimal(freq[0][i]) * Decimal(str(displacement))
        y = Decimal(geom[1][i]) - Decimal(freq[1][i]) * Decimal(str(displacement))
        z = Decimal(geom[2][i]) - Decimal(freq[2][i]) * Decimal(str(displacement))
        xyz_minus.append(" {:<14}{:>9}{:>12}{:>12}\n".format(element[i], x, y, z))

    file_plus = file[:-4] + '_+' + str(displacement) + '.gjf'
    file_minus = file[:-4] + '_-' + str(displacement) + '.gjf'
    # file_plus
    templates.opt(file_plus, xyz_plus)
    # file_minus
    templates.opt(file_minus, xyz_minus)


