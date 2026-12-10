# coding=UTF-8

import sys
import getopt

# Usage   : python3 elem2num.py
# Author  : Amon
# Email   : amon_belmont@163.com
# Purpose : convert elements to atomic numbers in the default file named 'geom' for MECP programme
#           convert elements to atomic numbers in .gjf
#           convert atomic numbers to elements in .gjf


elem = {'H': '1 ', 'He': '2  ',
        'Li': '3  ', 'Be': '4  ', 'B': '5 ', 'C': '6 ', 'N': '7 ', 'O': '8 ', 'F': '9 ', 'Ne': '10 ',
        'Na': '11 ', 'Mg': '12 ', 'Al': '13 ', 'Si': '14 ', 'P': '15', 'S': '16', 'Cl': '17 ', 'Ar': '18 ',
        'K': '19', 'Ca': '20 ', 'Sc': '21 ', 'Ti': '22 ', 'V': '23', 'Cr': '24 ', 'Mn': '25 ', 'Fe': '26 ', 'Co': '27 ',
        'Ni': '28 ', 'Cu': '29 ', 'Zn': '30 ', 'Ga': '31 ', 'Ge': '32 ', 'As': '33 ', 'Se': '34 ', 'Br': '35 ',
        'Kr': '36 ',
        'Rb': '37 ', 'Sr': '38 ', 'Y': '39', 'Zr': '40 ', 'Nb': '41 ', 'Mo': '42 ', 'Tc': '43 ', 'Ru': '44 ',
        'Rh': '45 ',
        'Pd': '46 ', 'Ag': '47 ', 'Cd': '48 ', 'In': '49 ', 'Sn': '50 ', 'Sb': '51 ', 'Te': '52 ', 'I': '53',
        'Xe': '54 ',
        'Cs': '55 ', 'Ba': '56 ', 'Lu': '71 ', 'Hf': '72 ', 'Ta': '73 ', 'W': '74', 'Re': '75 ', 'Os': '76 ',
        'Ir': '77 ',
        'Pt': '78 ', 'Au': '79 ', 'Hg': '80 ', 'Tl': '81 ', 'Pb': '82 ', 'Bi': '83 ', 'Po': '84 ', 'At': '85 ',
        'Rn': '86 ',
        'Fr': '87 ', 'Ra': '88 ', 'Lr': '103', 'Rf': '104', 'Db': '105', 'Sg': '106', 'Bh': '107', 'Hs': '108',
        'Mt': '109',
        'Ds': '110', 'Rg': '111', 'Cn': '112', 'Nh': '113', 'Fl': '114', 'Mc': '115', 'Lv': '116', 'Ts': '117',
        'Og': '118',
        'La': '57 ', 'Ce': '58 ', 'Pr': '59 ', 'Nd': '60 ', 'Pm': '61 ', 'Sm': '62 ', 'Eu': '63 ', 'Gd': '64 ',
        'Tb': '65 ',
        'Dy': '66 ', 'Ho': '67 ', 'Er': '68 ', 'Tm': '69 ', 'Yb': '70 ',
        'Ac': '89 ', 'Th': '90 ', 'Pa': '91 ', 'U': '92', 'Np': '93 ', 'Pu': '94 ', 'Am': '95 ', 'Cm': '96 ',
        'Bk': '97 ',
        'Cf': '98 ', 'Es': '99 ', 'Fm': '100', 'Md': '101', 'No': '102'}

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


def elem2num(filename='geom'):
    # elem to num
    with open(filename, 'r') as reader:
        lines = reader.readlines()

    with open(filename, 'w') as writer:
        for line in lines:
            line = line.split(" ")
            for k, v in elem.items():
                if line[0] == '':
                    if line[1] == k:
                        line[1] = elem[k]
            line = str(' '.join(line))
            writer.write(line)


def num2elem(filename='geom'):
    # num to elem
    with open(filename, 'r') as reader:
        lines = reader.readlines()
    with open(filename, 'w') as writer:
        for line in lines:
            line = line.split(" ")
            for k, v in num.items():
                if line[0] == '':
                    if line[1] == k:
                        line[1] = num[k]
            line = str(' '.join(line))
            writer.write(line)


def usage():
    print('''usage:
         options:
         \t-e/--e2n filename <convert elements to atomic numbers>
         \t   Example python3 --e2n geom 
         \t-n/--n2e filename <convert atomic numbers to elements>
         ''', format(sys.argv[0]))


def main(argv):
    try:
        opts, args = getopt.getopt(argv, "he:n", ["help", "e2n=", "n2e="])
    except getopt.GetoptError:
        print("Wrong options, please the usage")
        usage()
        sys.exit(2)
    for opt, arg in opts:
        if opt in ('-h', '--help'):
            usage()
            sys.exit()
        elif opt in ('-e', '--e2n'):
            elem2num(arg)
        elif opt in ('-n', '--n2e'):
            num2elem(arg)


if __name__ == '__main__':
    main(sys.argv[1:])


