#!/usr/bin/env python
import linecache
import xyz
import elem2num
import ES
import templates
import sys
import out2gjf
import os
import enantiomeric_excess
import ecd
import xyz2gjf
import electron_configuration as ecfg
import EE_pub


if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(errors='replace')


def atm_setup_file():
    # generate atm_setting file; more settings will be added
    if not os.path.exists('atm_setting.ini'):
        with open('atm_setting.ini', 'w') as f:
            f.writelines('# Thanks for using atm python program\n\n')
            f.writelines('# Author  : Amon\n# Email   : amon_belmont@163.com\n\n')
            f.writelines('# This is the settings file for atm python program.\n')
            f.writelines('# This file will be automatically generated with default parameters\n'
                         '# under your current working directory.\n'
                         '# Different sets of parameters can be set under different directory.\n')
            f.writelines('# No worries about deleting this file accidentally,\n'
                         '# it will be automatically restored with default parameters.\n')
            f.writelines('\n ###   Parameters   ###' + '\n')
            f.writelines('-' * 6 + '\n\n')
            f.writelines('# number of processors\n')
            f.writelines('nprocshared = 28\n\n')
            f.writelines('# required memory (GB as default)\n')
            f.writelines('required memory = 60\n\n')
            f.writelines('# functional and basis set\n')
            f.writelines('functional method = b3lyp\n')
            f.writelines('basis = genecp\n\n')
            f.writelines('functional method for single point = m06l\n')
            f.writelines('basis for single point = genecp_sp\n\n')
            f.writelines('# SCRF calculation option\n')
            f.writelines('SCRF for all jobs = False\n')
            f.writelines('SCRF for single point = True\n')
            f.writelines('Solvent model = SMD\n')
            f.writelines('Solvent = dichloromethane\n\n')
            f.writelines('# only for mixed basis. DO NOT delete any empty line between genecp start and end\n')
            f.writelines('# genecp start\n\n')
            f.writelines('-C -H -S -N -F -Cl -O -B -P -Br -Si -K -Li -Na 0\n')
            f.writelines('6-31g**\n****\n')
            f.writelines('-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi '
                         '-Cs -Ag 0\n')
            f.writelines('sdd\n****\n\n')
            f.writelines('-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi '
                         '-Cs -Ag 0\n')
            f.writelines('sdd\n\n\n')
            f.writelines('# genecp end\n\n')
            f.writelines('\n\n')
            f.writelines('# genecp for single point start\n\n')
            f.writelines('-C -H -S -N -F -Cl -O -B -P -Br -Si -K -Li -Na 0\n')
            f.writelines('6-311+g**\n****\n')
            f.writelines('-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi '
                         '-Cs -Ag 0\n')
            f.writelines('sdd\n****\n\n')
            f.writelines('-Co -Fe -Ni -Cu -Zn -Ru -Rh -Pd -V -I -Sc -Ti -V -Cr -Mn -Zr -Nb -Mo -Tc -Ta -W -Re -Ge -Bi '
                         '-Cs -Ag 0\n')
            f.writelines('sdd\n\n\n')
            f.writelines('# genecp for single point end\n\n')
    else:
        pass


def usage():
    print("\n{:^70}".format(">>>   Atomic Templates Management   <<<"))
    print('-' * 70)
    print("     Option      Argv1     Argv2       Example")
    print(' 00. {:<12}{:<10}{:<12}{:<12}'.format('default', 'method', 'basis', 'atm default m06l def2tzvp'))
    print('     {:<12}{:<10}{:<12}{:<12}'.format('', '', '', 'Cautious! THIS CHANGE IS PERMANENT!'))
    print(' 01. {:<12}{:<10}{:<12}{:<12}'.format('es', 'None', 'None', 'atm es'))
    print(' 02. {:<12}{:<10}{:<12}{:<12}'.format('ge', '*.out', 'None', 'atm ge test.out'))
    print(' 03. {:<12}{:<10}{:<12}{:<12}'.format('xyz', '*.*', 'None', 'atm xyz'))
    print(' 04. {:<12}{:<10}{:<12}{:<12}'.format('each_xyz', '*.out', 'None', 'atm each_xyz test.out'))
    print(' 05. {:<12}{:<10}{:<12}{:<12}'.format('step_xyz', '*.out', 'step_num', 'atm step_xyz test.out 6'))
    print(' 06. {:<12}{:<10}{:<12}{:<12}'.format('e2n', '*.*', 'None', 'atm e2n geom'))
    print(' 07. {:<12}{:<10}{:<12}{:<12}'.format('n2e', '*.*', 'None', 'atm n2e test.gjf'))
    print(' 08. {:<12}{:<10}{:<12}{:<12}'.format('opt', '*.gjf', 'None', 'atm opt opt.gjf'))
    print(' 09. {:<12}{:<10}{:<12}{:<12}'.format('freeze', '*.gjf', 'None', 'atm freeze freeze.gjf'))
    print(' 10. {:<12}{:<10}{:<12}{:<12}'.format('ts', '*.gjf', 'None', 'atm ts ts.gjf'))
    print(' 11. {:<12}{:<10}{:<12}{:<12}'.format('scan', '*.gjf', 'None', 'atm scan scan.gjf'))
    print(' 12. {:<12}{:<10}{:<12}{:<12}'.format('out2opt', '*.out', 'step_num', 'atm out2opt opt_2.out 2'))
    print('     {:<12}{:<10}{:<12}{:<12}'.format(' ', 'None', 'None', 'atm out2opt'))
    print(' 13. {:<12}{:<10}{:<12}{:<12}'.format('out2freeze', '*.out', 'step_num', 'atm out2freeze freeze_3.out 3'))
    print(' 14. {:<12}{:<10}{:<12}{:<12}'.format('out2ts', '*.out', 'step_num', 'atm out2ts ts_8.out 8'))
    print(' 15. {:<12}{:<10}{:<12}{:<12}'.format('out2scan', '*.out', 'step_num', 'atm out2scan scan_9.out 9'))
    print(' 16. {:<12}{:<10}{:<12}{:<12}'.format('ee', 'ΔG', 'T/K', 'atm ee 0.9 298.15'))
    print(' 17. {:<12}{:<10}{:<12}{:<12}'.format('ecd', 'None', 'None', 'atm ecd'))
    print(' 18. {:<12}{:<10}{:<12}{:<12}'.format('ptab', 'element', 'None', 'atm ptab Co'))
    print(' 19. {:<12}{:<10}{:<12}{:<12}'.format('ircsplit', '*.out', 'None', 'atm ircsplit irc.out'))
    print(' 20. {:<12}{:<10}{:<12}{:<12}'.format('irc2xyz', '*.out', 'None', 'atm irc2xyz irc.out'))
    print(' 21. {:<12}{:<10}{:<12}{:<12}'.format('xyz2opt', '*.xyz', 'None', 'atm xyz2opt.gjf'))
    print(' 99. {:<12}{:<10}{:<12}{:<12}'.format('help', 'None', 'None', 'atm help'))
    print('     {:<12}{:<10}{:<12}{:<12}'.format('usage', 'None', 'None', 'atm usage'))
    print('     {:<12}{:<10}{:<12}{:<12}'.format('', '', '', '# to get description'))


def more_detail():
    print("\n{:^70}".format(">>>   Atomic Templates Management   <<<"))
    print('-' * 70)
    print("     Option      Description")
    print(' 00. {:<12}{:<}{:<}'.format('default', 'Current method/basis are: ', get_m_b()))
    print(' 01. {:<12}{:<}'.format('es', 'Export energies to *.xlsx of all *.out file'))
    print(' 02. {:<12}{:<}'.format('ge', 'Print energies of assigned *.out file on screen'))
    print(' 03. {:<12}{:<}'.format('xyz', 'Export coordinates of all *.out file under'))
    print('     {:<12}{:<}'.format(' ', 'the same directory to xyz. Default file name:'))
    print('     {:<12}{:<}'.format(' ', 'coordinates.xyz'))
    print(' 04. {:<12}{:<}'.format('each_xyz', 'Export the last step coordinates of each *.out'))
    print(' 05. {:<12}{:<}'.format('step_xyz', 'Export assigned step coordinates of assigned *.out'))
    print(' 06. {:<12}{:<}'.format('e2n', 'Convert elements to atomic numbers'))
    print(' 07. {:<12}{:<}'.format('n2e', 'Convert atomic numbers to elements'))
    print(' 08. {:<12}{:<}'.format('opt', 'Generate opt job template file *.gjf'))
    print(' 09. {:<12}{:<}'.format('freeze', 'Generate freeze job template file *.gjf'))
    print(' 10. {:<12}{:<}'.format('ts', 'Generate ts job template file *.gjf'))
    print(' 11. {:<12}{:<}'.format('scan', 'Generate scan job template file *.gjf'))
    print(' 12. {:<12}{:<}'.format('out2opt', 'Extract step X from *.out to generate opt job file'))
    print('     {:<12}{:<}'.format(' ', 'If no Argv2, convert all *.out to *.gjf'))
    print(' 13. {:<12}{:<}'.format('out2freeze', 'Extract step X from *.out to generate freeze job file'))
    print(' 14. {:<12}{:<}'.format('out2ts', 'Extract step X from *.out to generate ts job file'))
    print(' 15. {:<12}{:<}'.format('out2scan', 'Extract step X from *.out to generate scan job file'))
    print(' 16. {:<12}{:<}'.format('ee', 'Calculate the enantiomeric ratio and enantiomeric excess'))
    print(' 17. {:<12}{:<}'.format('ecd', 'Export ECD results test version'))
    print(' 18. {:<12}{:<}'.format('ptab', 'preview electron configuration'))


def get_m_b():
    mt = ''
    bs = ''
    lines = linecache.getlines('atm_setting.ini')
    for line in lines:
        if 'functional method =' in line:
            line = line.split(' ')
            mt = str.strip(line[-1])
        if 'basis =' in line:
            line = line.split(' ')
            bs = str.strip(line[-1])
    method_basis = mt + '/' + bs
    return method_basis


def main(argv):
    count = len(argv)
    if count == 0:
        more_detail()
        sys.exit(1)
    else:

        # Export Energy summary
        if sys.argv[1] == 'es':
            if len(argv) < 2:
                ES.es()
            else:
                ES.es(sys.argv[2])

        elif sys.argv[1] == 'estable':
            if len(argv) < 2:
                thermo_table = EE_pub.thermo_table()
                xlsx = 'energy_table.xlsx'
                EE_pub.save_to_xlxs(xlsx=xlsx, df=thermo_table)
            else:
                thermo_table = EE_pub.thermo_table()
                xlsx = sys.argv[2]
                EE_pub.save_to_xlxs(xlsx=xlsx, df=thermo_table)

        # Print Energy summary
        elif sys.argv[1] == 'ge':
            if len(argv) < 2:
                print('{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 2.  {:<12}{:<10}{:<12}{:<12}'.format('ge', '*.out', 'None', 'atm ge test.out'))
                sys.exit(1)

            if sys.argv[2].endswith(".out"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.out'

            if not os.path.exists(sys.argv[2]):
                print("No such file, please check the filename!")
                sys.exit(1)
            else:
                ES.ge(sys.argv[2])

        # Export xyz coordinates
        elif sys.argv[1] == 'xyz':
            if len(argv) < 2:
                xyz.output_xyz()
                print('Coordinates has been exported to coordinates.xyz')
            else:
                xyz.output_xyz(sys.argv[2])
                if sys.argv[2].endswith(".xyz"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                print('Coordinates has been exported to {}'.format(sys.argv[2]))

        # Export last step xyz coordinates of each file
        elif sys.argv[1] == 'each_xyz':
            xyz.each_xyz()
            print('The last step of each file has been exported to the corresponding.xyz')

        # Export Step X in file
        elif sys.argv[1] == 'step_xyz':
            if len(argv) < 3:
                print('{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 5.  {:<12}{:<10}{:<12}{:<12}'.format('step_xyz', '*.out', 'step_num',
                                                             'atm step_xyz test.out 6'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                if sys.argv[3] != '-1':
                    xyz.step_xyz(sys.argv[2], int(sys.argv[3]))
                    print('Step {} in {} has been exported to {}_step_{}.xyz'
                          .format(sys.argv[3], sys.argv[2], sys.argv[2][:-4], sys.argv[3]))
                else:
                    xyz.step_xyz(sys.argv[2])
                    print('Each step coordinates of {} has been exported to {}.xyz'.format(sys.argv[2],
                                                                                           sys.argv[2][:-4]))

        # Convert elements to atomic numbers
        elif sys.argv[1] == 'e2n':
            filename = sys.argv[2] if len(argv) > 1 else 'geom'
            if not os.path.exists(filename):
                print('No such file: {}'.format(filename))
                print('Usage: atm e2n <geometry file>    (default file name: geom)')
                sys.exit(1)
            elem2num.elem2num(filename)
            print('File: {} \nThe elements have been converted to atomic numbers'.format(filename))

        # Convert atomic numbers to elements
        elif sys.argv[1] == 'n2e':
            filename = sys.argv[2] if len(argv) > 1 else 'geom'
            if not os.path.exists(filename):
                print('No such file: {}'.format(filename))
                print('Usage: atm n2e <geometry file>    (default file name: geom)')
                sys.exit(1)
            elem2num.num2elem(filename)
            print('File: {} \nThe atomic numbers have been converted to elements'.format(filename))

        # Generate opt job file
        elif sys.argv[1] == 'opt':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 08. {:<12}{:<10}{:<12}{:<12}'.format('opt', '*.gjf', 'None', 'atm opt opt.gjf'))
                sys.exit(1)
            templates.opt(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('opt job has been generated: {}'.format(sys.argv[2]))

        # Generate freeze job file
        elif sys.argv[1] == 'freeze':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 09. {:<12}{:<10}{:<12}{:<12}'.format('freeze', '*.gjf', 'None',
                                                             'atm freeze freeze.gjf'))
                sys.exit(1)
            templates.freeze(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('freeze job has been generated: {}'.format(sys.argv[2]))

        # Generate ts job file
        elif sys.argv[1] == 'ts':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 10. {:<12}{:<10}{:<12}{:<12}'.format('ts', '*.gjf', 'None', 'atm ts ts.gjf'))
                sys.exit(1)
            templates.ts(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('ts job has been generated: {}'.format(sys.argv[2]))

        # Generate scan job file
        elif sys.argv[1] == 'scan':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 11. {:<12}{:<10}{:<12}{:<12}'.format('scan', '*.gjf', 'None', 'atm scan scan.gjf'))
                sys.exit(1)
            templates.scan(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('scan job has been generated: {}'.format(sys.argv[2]))

        # Generate irc job file
        elif sys.argv[1] == 'irc':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('irc', '*.gjf', 'None', 'atm irc ts.gjf'))
                sys.exit(1)
            templates.irc(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('irc job has been generated: {}'.format('irc_'+sys.argv[2]))

        # Generate single point file
        elif sys.argv[1] == 'sp':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('sp', '*.gjf', 'None', 'atm sp sp.gjf'))
                sys.exit(1)
            templates.sp(sys.argv[2])
            if sys.argv[2].endswith(".gjf"):
                pass
            else:
                sys.argv[2] = sys.argv[2] + '.gjf'
            print('single point job has been generated: {}'.format(sys.argv[2]))

        # out to opt job file
        elif sys.argv[1] == 'out2opt':
            if len(argv) < 2:
                out2gjf.opt()
                print('All *.out files have been converted to *.gjf')
            elif len(argv) < 3:
                out2gjf.opt(sys.argv[2])
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('opt job has been generated: {}.gjf'.format(sys.argv[2][:-4]))
            else:
                out2gjf.opt(sys.argv[2], int(sys.argv[3]))
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('opt job has been generated: {}.gjf'.format(sys.argv[2][:-4]))

        # out to freeze job file
        elif sys.argv[1] == 'out2freeze':
            if len(argv) < 3:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 13. {:<12}{:<10}{:<12}{:<12}'.format('out2freeze', '*.out', 'step_num',
                                                             'atm out2freeze freeze_3.gjf 3'))
                sys.exit(1)
            else:
                out2gjf.freeze(sys.argv[2], int(sys.argv[3]))
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('freeze job has been generated: {}.gjf'.format('freeze_'+sys.argv[2][:-4]))

        # out to ts job file
        elif sys.argv[1] == 'out2ts':
            if len(argv) < 3:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 14. {:<12}{:<10}{:<12}{:<12}'.format('out2ts', '*.out', 'step_num', 'atm out2ts ts_8.gjf 8'))
                sys.exit(1)
            else:
                out2gjf.ts(sys.argv[2], int(sys.argv[3]))
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                if sys.argv[2].split('_')[0] in ['freeze', 'scan']:
                    ts_file = sys.argv[2].split('_')
                    ts_file[0] = 'ts'
                    ts_file = '_'.join(ts_file)
                    print('ts job has been generated: {}.gjf'.format(ts_file[:-4]))
                else:
                    print('ts job has been generated: {}.gjf'.format(sys.argv[2][:-4]))

        # out to scan job file
        elif sys.argv[1] == 'out2scan':
            if len(argv) < 3:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 15. {:<12}{:<10}{:<12}{:<12}'.format('out2scan', '*.out', 'step_num',
                                                             'atm out2scan scan_9.gjf 9'))
                sys.exit(1)
            else:
                out2gjf.scan(sys.argv[2], int(sys.argv[3]))
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('scan job has been generated: {}.gjf'.format('scan_'+sys.argv[2][:-4]))

        # out to irc job file
        elif sys.argv[1] == 'out2irc':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('out2irc', '*.out', 'None',
                                                             'atm out2irc ts.out'))
                sys.exit(1)
            else:
                out2gjf.irc(sys.argv[2])
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('irc job has been generated: {}.gjf'.format('irc_'+sys.argv[2][:-4]))

        # out to single point file
        elif sys.argv[1] == 'out2sp':
            if len(argv) < 3:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('out2sp', '*.out', 'step_num',
                                                             'atm out2sp sp_9.gjf 9'))
                sys.exit(1)
            else:
                out2gjf.sp(sys.argv[2], int(sys.argv[3]))
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                print('single point job has been generated: {}.gjf'.format(sys.argv[2][:-4]))

        elif sys.argv[1] in ['out2rp', 'out2pr']:
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('out2rp', '*.out', 'None',
                                                             'atm out2rp ts.out 0.2'))
                sys.exit(1)
            if len(argv) < 3:
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                out2gjf.out2rp(sys.argv[2])
                print('opt job has been generated: {}_+0.2.gjf'.format(sys.argv[2][:-4]))
                print('opt job has been generated: {}_-0.2.gjf'.format(sys.argv[2][:-4]))
            else:
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                out2gjf.out2rp(sys.argv[2], str(sys.argv[3]))
                print('opt job has been generated: {}_+{}.gjf'.format(sys.argv[2][:-4], sys.argv[3]))
                print('opt job has been generated: {}_-{}.gjf'.format(sys.argv[2][:-4], sys.argv[3]))

        # irc split to sp
        elif sys.argv[1] == 'ircsplit':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                out2gjf.ircsplit(sys.argv[2])

        elif sys.argv[1] == 'irc2xyz':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith(".out"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.out'
                out2gjf.irc2xyz(sys.argv[2])

        # xyz to opt job file
        elif sys.argv[1] == 'xyz2opt':
            if len(argv) < 2:
                xyz2gjf.opt()
                print('All *.out files have been converted to *.gjf')
            else:
                if sys.argv[2].endswith(".xyz"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                xyz2gjf.opt(sys.argv[2])
                print('opt job has been generated: {}.gjf'.format(sys.argv[2][:-4]))

        # xyz to freeze job file
        elif sys.argv[1] == 'xyz2freeze':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('xyz2freeze', '*.xyz', 'None',
                                                             'atm xyz2freeze freeze_a1.xyz'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith('.xyz'):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                xyz2gjf.freeze(sys.argv[2])
                print('freeze job has been generated: freeze_{}.gjf'.format(sys.argv[2][:-4]))

        # xyz to ts job file
        elif sys.argv[1] == 'xyz2ts':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('xyz2ts', '*.xyz', 'None',
                                                             'atm xyz2ts ts_a1.xyz'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith('.xyz'):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                xyz2gjf.ts(sys.argv[2])
                print('ts job has been generated: ts_{}.gjf'.format(sys.argv[2][:-4]))

        # xyz to freeze job file
        elif sys.argv[1] == 'xyz2scan':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv2! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print('     {:<12}{:<10}{:<12}{:<12}'.format('xyz2scan', '*.xyz', 'None',
                                                             'atm xyz2scan scan_a1.xyz'))
                sys.exit(1)
            else:
                if sys.argv[2].endswith('.xyz'):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                xyz2gjf.scan(sys.argv[2])
                print('scan job has been generated: scan_{}.gjf'.format(sys.argv[2][:-4]))

        elif sys.argv[1] == 'xyz2sp':
            if len(argv) < 2:
                xyz2gjf.sp()
                print('All *.xyz files have been converted to *.gjf')
            else:
                if sys.argv[2].endswith(".xyz"):
                    pass
                else:
                    sys.argv[2] = sys.argv[2] + '.xyz'
                xyz2gjf.sp(sys.argv[2])
                print('SP job has been generated: {}.gjf'.format(sys.argv[2][:-4]))


        # calculate the enantiomeric excess
        elif sys.argv[1] == 'ee':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 16. {:<12}{:<10}{:<12}{:<12}'.format('ee', 'ΔG', 'T/K',
                                                             'atm ee 1.2 298.15'))
                sys.exit(1)
            elif len(argv) < 3:
                enantiomeric_excess.ee(float(sys.argv[2]))
            else:
                if float(sys.argv[3]) >= 0:
                    enantiomeric_excess.ee(float(sys.argv[2]), float(sys.argv[3]))
                else:
                    print('Nobody knows absolute zero better than me')
                    sys.exit(1)

        # change default method and basis for the templates
        elif sys.argv[1] == 'default':
            if len(argv) < 2:
                # a plain query is a successful request, so this branch returns 0
                print('Current method/basis are: {}'.format(get_m_b()))
            elif len(argv) < 3:
                print('Missing basis, discard the change')
                print('Current method/basis are: {}'.format(get_m_b()))
                sys.exit(1)
            else:
                method = sys.argv[2].lower()
                basis = sys.argv[3].lower()
                print('Current method and basis are: {}/{}'.format(method, basis))
                lines = linecache.getlines('atm_setting.ini')
                with open('atm_setting.ini', 'w') as f:
                    for line in lines:
                        if 'functional method =' in line:
                            line = 'functional method = {}\n'.format(method)
                        if 'basis =' in line:
                            line = 'basis = {}\n'.format(basis)
                        f.write(line)

        # calculate the ECD results
        elif sys.argv[1] == 'ecd':
            ecd.save_to_one_excel()
            print('ECD results have been exported to ECD_summary.xlsx')


        # periodic table
        elif sys.argv[1] == 'ptab':
            if len(argv) < 2:
                print('\n{:^70}'.format('Missing Argv1! Please check the usage!'))
                print('-' * 70)
                print("     Option      Argv1     Argv2       Example")
                print(' 18. {:<12}{:<10}{:<12}{:<12}'.format('ptab', 'Co', '',
                                                             'atm ptab Co'))
                sys.exit(1)
            elif ecfg.elem_check(sys.argv[2]) != 'null':
                ecfg.print_symbol(sys.argv[2])
            else:
                print('\n{:^70}'.format('Wrong input element! Please check!'))


        # get explanation
        elif sys.argv[1] == 'help':
            more_detail()


        elif sys.argv[1] == 'usage':
            usage()

        # Any wrong option will exit
        else:
            usage()
            sys.exit(1)


if __name__ == '__main__':
    atm_setup_file()
    main(sys.argv[1:])
