import os
import linecache
from decimal import Decimal, ROUND_HALF_UP


# Usage   : python3 xyz.py
# Author  : Amon
# Email   : amon_belmont@163.com
# Purpose : to export all xyz coordinates from the *.out files under the same directory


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


def get_name():
    a = os.listdir(os.getcwd())
    out_list = []
    for i in a:
        if i.endswith(".out"):
            out_list.append(i)
    return sorted(out_list)


def get_xyz(file: str, i=-1):
    lines = linecache.getlines(file)
    xyz = []
    standard_xyz_index = []
    input_xyz_index = []
    NAtoms = ''
    energy_out = []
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
        if "SCF Done:" in line:
            SCF = line.split()
            scf_energy = Decimal(SCF[4]).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            energy_out.append(str(scf_energy))

    if not standard_xyz_index:
        # construct the last step coordinates
        cor_xyz = lines[input_xyz_index[i] + 4:input_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            xyz.append(" {ele:<14}{x:>9}{y:>12}{z:>12}\n"
                       .format(ele=num2ele(line.split()[1]), x=line.split()[3], y=line.split()[4], z=line.split()[5]))
    else:
        # construct the last step coordinates
        cor_xyz = lines[standard_xyz_index[i] + 4:standard_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            xyz.append(" {ele:<14}{x:>9}{y:>12}{z:>12}\n"
                       .format(ele=num2ele(line.split()[1]), x=line.split()[3], y=line.split()[4], z=line.split()[5]))

    opt_step_num = len(energy_out)

    return xyz, NAtoms, energy_out[i], opt_step_num


def irc_xyz(file: str, i=-1):
    lines = linecache.getlines(file)
    xyz = []
    input_xyz_index = []
    NAtoms = ''
    line_counter = 0
    path_1_counter = 0
    path_2_counter = 0
    READ_FROM_CHK = False
    for line in lines:
        line_counter += 1
        if "Energy From Chk =" in line:
            READ_FROM_CHK = True
        if "Input orientation:" in line:
            input_xyz_index.append(line_counter)
        if "NAtoms=" in line:
            NAtoms = line.split()[1]
        if "Path Number:   1" in line:
            path_1_counter += 1
        if "Path Number:   2" in line:
            path_2_counter += 1

    cor_xyz = lines[input_xyz_index[i] + 4:input_xyz_index[i] + 4 + int(NAtoms)]
    for line in cor_xyz:
        xyz.append(" {ele:<14}{x:>9}{y:>12}{z:>12}\n"
                    .format(ele=num2ele(line.split()[1]), x=line.split()[3], y=line.split()[4], z=line.split()[5]))

    opt_step_num = path_1_counter + path_2_counter

    return xyz, NAtoms, path_1_counter, path_2_counter, opt_step_num, READ_FROM_CHK


def each_xyz():
    # save the last step coordinates to separated xyz
    for i in get_name():
        with open(i[:-4] + ".xyz", "w") as f:
            f.write(get_xyz(i)[1] + '\n')
            f.write(i[:-4] + "    SCF Done: E= " + get_xyz(i)[2] + '\n')
            f.writelines(get_xyz(i)[0])
            f.write('\n')


def step_xyz(file: str, step_num=-1):
    # check file name
    if file.endswith(".out"):
        pass
    else:
        file = file + '.out'

    # save each step coordinates to xyz
    if step_num == -1:
        step_num = get_xyz(file, step_num)[3]
        with open(file[:-4] + ".xyz", 'w') as f:
            for i in range(step_num):
                f.write(get_xyz(file)[1] + '\n')
                f.write(' Step ' + str(i + 1) + ' ' + file + "    SCF Done: E= " + get_xyz(file, i)[2] + '\n')
                f.writelines(get_xyz(file, i)[0])
                f.write('\n')

        # save specific step coordinates to xyz
    else:
        i = step_num - 1
        with open(file[:-4] + "_step_" + str(step_num) + ".xyz", 'w') as f:
            f.write(get_xyz(file)[1] + '\n')
            f.write(' Step ' + str(i + 1) + ' ' + file + "    SCF Done: E= " + get_xyz(file, i)[2] + '\n')
            f.writelines(get_xyz(file, i)[0])
            f.write('\n')


def output_xyz(file='coordinates.xyz'):
    with open(file, "w") as f:
        for i in get_name():
            f.write(get_xyz(i)[1] + '\n')
            f.write(i[:-4] + "    SCF Done: E= " + get_xyz(i)[2] + '\n')
            f.writelines(get_xyz(i)[0])
            f.write('\n')


def get_pub(file: str, i=-1):
    lines = linecache.getlines(file)
    xyz = []
    standard_xyz_index = []
    input_xyz_index = []
    NAtoms = ''
    energy_out = []
    gibbs_out = []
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
        if "SCF Done:" in line:
            SCF = line.split()
            scf_energy = Decimal(SCF[4]).quantize(Decimal('0.000001'), ROUND_HALF_UP)
            energy_out.append(str(scf_energy))
        if "thermal Free Energies=" in line:
            thermal_free_energy = line.split()[-1]
            gibbs_out.append(str(thermal_free_energy))

    if not standard_xyz_index:
        # construct the last step coordinates
        cor_xyz = lines[input_xyz_index[i] + 4:input_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            xyz.append(" {ele:<4}{x:>11}{y:>11}{z:>11}\n"
                       .format(ele=num2ele(line.split()[1]), x=line.split()[3], y=line.split()[4], z=line.split()[5]))
    else:
        # construct the last step coordinates
        cor_xyz = lines[standard_xyz_index[i] + 4:standard_xyz_index[i] + 4 + int(NAtoms)]
        for line in cor_xyz:
            xyz.append(" {ele:<4}{x:>11}{y:>11}{z:>11}\n"
                       .format(ele=num2ele(line.split()[1]), x=line.split()[3], y=line.split()[4], z=line.split()[5]))

    return xyz, energy_out[i], gibbs_out[i]


def pub_xyz(file='for_pub_coordinates.txt'):
    with open(file, "w") as f:
        for i in get_name():
            xyz, energy_out, gibbs_out = get_pub(i)
            f.write(i[:-4] + '\n')
            f.write("SCF Energy = " + energy_out + '\n')
            f.write("Gibbs Free Energy = " + gibbs_out + '\n')
            f.writelines(xyz)
            f.write('\n')


if __name__ == '__main__':
    output_xyz()
    # pub_xyz()
