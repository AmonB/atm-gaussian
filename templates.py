# coding=UTF-8
import getopt
import sys
import linecache


def read_info():
    nprocshared = ''
    mem = ''
    mt = ''
    bs = ''
    mt_sp = ''
    bs_sp = ''
    scrf_all = ''
    scrf_sp = ''
    solvent_model = ''
    solvent = ''
    line_counter = 0
    genecp_start = 0
    genecp_end = 0
    genecp_sp_start = 0
    genecp_sp_end = 0
    genecp = []
    genecp_sp = []
    lines = linecache.getlines('atm_setting.ini')
    for line in lines:
        line_counter += 1
        if 'nprocshared =' in line:
            line = line.split('=')
            nprocshared = str.strip(line[-1])
        if 'required memory =' in line:
            line = line.split('=')
            mem = str.strip(line[-1])
        if 'functional method =' in line:
            line = line.split('=')
            mt = str.strip(line[-1])
        if 'basis =' in line:
            line = line.split('=')
            bs = str.strip(line[-1])
        if 'functional method for single point =' in line:
            line = line.split('=')
            mt_sp = str.strip(line[-1])
        if 'basis for single point =' in line:
            line = line.split('=')
            bs_sp = str.strip(line[-1])
        if 'SCRF for all jobs =' in line:
            line = line.split('=')
            scrf_all = str.strip(line[-1])
        if 'SCRF for single point =' in line:
            line = line.split('=')
            scrf_sp = str.strip(line[-1])
        if 'Solvent model =' in line:
            line = line.split('=')
            solvent_model = str.strip(line[-1])
        if 'Solvent =' in line:
            line = line.split('=')
            solvent = str.strip(line[-1])
        if '# genecp start' in line:
            genecp_start = line_counter
        if '# genecp end' in line:
            genecp_end = line_counter
        if '# genecp for single point start' in line:
            genecp_sp_start = line_counter
        if '# genecp for single point end' in line:
            genecp_sp_end = line_counter

    # functional and basis set

    if bs == 'genecp':
        genecp = lines[genecp_start:genecp_end - 1]
    if bs_sp == 'genecp_sp':
        bs_sp = 'genecp'
        genecp_sp = lines[genecp_sp_start:genecp_sp_end - 1]

    if mt in ['b3lyp', 'pbe1pbe']:
        m_s = '# ' + mt + '/' + bs + ' em=gd3bj'
    else:
        m_s = '# ' + mt + '/' + bs

    if mt_sp in ['b3lyp','pbe1pbe']:
        m_s_sp = '# ' + mt_sp + '/' + bs_sp + ' em=gd3bj'
    else:
        m_s_sp = '# ' + mt_sp + '/' + bs_sp

    scrf_keywords = 'scrf=(' + solvent_model + ',' + 'solvent=' + solvent + ')'

    # head info
    head_base_set = ['%nprocshared=' + nprocshared + '\n',
                     '%mem=' + mem + 'GB\n',
                     '%chk=A.chk\n',
                     m_s + ' ']
    head_base_set_sp = ['%nprocshared=' + nprocshared + '\n',
                     '%mem=' + mem + 'GB\n',
                     '%chk=sp.chk\n',
                     m_s_sp + ' ']

    return head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp


def s_and_charge():
    s_charge = ['\nCharge and Spin multiplicity\n'
                '\n',
                '0 1\n']
    return s_charge


def opt(filename, geom_xyz=None):
    if geom_xyz is None:
        geom_xyz = []

    # check file name
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'

    # head info for opt job
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_all != 'False':
        opt_job = ['opt=(maxstep=4,notrust) freq ' + scrf_keywords + '\n']
    else:
        opt_job = ['opt=(maxstep=4,notrust) freq \n']
    with open(filename, 'w') as writer:
        writer.writelines(head_base_set)
        writer.writelines(opt_job)
        writer.writelines(s_and_charge())
        # input geom xyz
        if not geom_xyz:
            writer.writelines(geom())
        else:
            writer.writelines(geom_xyz)
    # additional info for opt job when the basis is "genecp"
    if 'genecp' in m_s:
        with open(filename, 'a') as writer:
            writer.writelines(genecp)
    else:
        with open(filename, 'a') as writer:
            writer.write('\n\n')


def scan(filename, geom_xyz=None):
    if geom_xyz is None:
        geom_xyz = []

    # check file name
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'

    # head info for scan job
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_all != 'False':
        scan_job = ['opt=(maxstep=4,notrust,modred) ' + scrf_keywords + '\n']
    else:
        scan_job = ['opt=(maxstep=4,notrust,modred)\n']
    with open(filename, 'w') as writer:
        writer.writelines(head_base_set)
        writer.writelines(scan_job)
        writer.writelines(s_and_charge())
        # input geom xyz
        if not geom_xyz:
            writer.writelines(geom())
        else:
            writer.writelines(geom_xyz)

    # additional info for scan job
    scan_line = ['\nB ATOM1 ATOM2 S 50 0.04\n']
    with open(filename, 'a') as writer:
        writer.writelines(scan_line)
        # additional info for scan job when the basis is "genecp"
        if 'genecp' in m_s:
            writer.writelines(genecp)
        else:
            writer.write('\n\n')


def freeze(filename, geom_xyz=None):
    if geom_xyz is None:
        geom_xyz = []

    # check file name
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'

    # head info for freeze opt job
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_all != 'False':
        freeze_job = ['opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq geom=modred ' + scrf_keywords + ' \n']
    else:
        freeze_job = ['opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq geom=modred \n']
    with open(filename, 'w') as writer:
        writer.writelines(head_base_set)
        writer.writelines(freeze_job)
        writer.writelines(s_and_charge())
        # input geom xyz
        if not geom_xyz:
            writer.writelines(geom())
        else:
            writer.writelines(geom_xyz)

    # additional info for freeze job
    freeze_line = ['\nB ATOM1 ATOM2 F\n']
    with open(filename, 'a') as writer:
        writer.writelines(freeze_line)
        # additional info for freeze job when the basis is "genecp"
        if 'genecp' in m_s:
            writer.writelines(genecp)
        else:
            writer.write('\n\n')


def ts(filename, geom_xyz=None):
    if geom_xyz is None:
        geom_xyz = []

    # check file name
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'

    # head info for ts job
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_all != 'False':
        ts_job = ['opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq ' + scrf_keywords + '\n']
    else:
        ts_job = ['opt=(ts,noeigentest,calcfc,notrust,maxstep=4) freq \n']
    with open(filename, 'w') as writer:
        writer.writelines(head_base_set)
        writer.writelines(ts_job)
        writer.writelines(s_and_charge())
        # input geom xyz
        if not geom_xyz:
            writer.writelines(geom())
        else:
            writer.writelines(geom_xyz)

        # additional info for ts job when the basis is "genecp"
        if 'genecp' in m_s:
            writer.writelines(genecp)
        else:
            writer.write('\n\n')


def sp(filename, geom_xyz=None):
    if geom_xyz is None:
        geom_xyz = []

    # check file name
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'

    # head info for opt job
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_sp == 'True':
        sp_job = [scrf_keywords + '\n']
    else:
        sp_job = ['nosymm\n']
    with open(filename, 'w') as writer:
        writer.writelines(head_base_set_sp)
        writer.writelines(sp_job)
        writer.writelines(s_and_charge())
        # input geom xyz
        if not geom_xyz:
            writer.writelines(geom())
        else:
            writer.writelines(geom_xyz)
    # additional info for opt job when the basis is "genecp"
    if 'genecp' in m_s_sp:
        with open(filename, 'a') as writer:
            writer.writelines(genecp_sp)
    else:
        with open(filename, 'a') as writer:
            writer.write('\n\n')


def irc(filename):
    if filename.endswith(".gjf"):
        pass
    else:
        filename = filename + '.gjf'
    head_base_set, head_base_set_sp, m_s, m_s_sp, genecp, genecp_sp, scrf_keywords, scrf_all, scrf_sp = read_info()
    if scrf_all != 'False':
        irc_job = ['irc=(LQA,rcfc,maxpoint=60,stepsize=10) geom=chk guess=read' + scrf_keywords + '\n']
    else:
        irc_job = ['irc=(LQA,rcfc,maxpoint=60,stepsize=10) geom=chk guess=read \n']
    with open('irc_'+filename, 'w') as writer:
        writer.writelines(head_base_set[:2])
        writer.writelines('%oldchk=' + filename[:-4] + '.chk' + '\n')
        writer.writelines('%chk=' +  filename[:-4] + '_irc.chk' + '\n')
        writer.writelines(head_base_set[-1])
        writer.writelines(irc_job)
        writer.writelines(s_and_charge())

        # additional info for ts job when the basis is "genecp"
        if 'genecp' in m_s:
            writer.writelines(genecp)
        else:
            writer.write('\n\n')


def geom():
    lines = []
    print(" " * 15 + " Welcome to the lazy world! " + " " * 15)
    print("-" * 58)
    print("please input the geometry:")
    line = input()
    while line != '':
        lines.append(line + '\n')
        line = input()

    print("-" * 58)
    print(" " * 10 + ">> Black tech makes the world better! <<" + " " * 10)
    return lines


def usage():
    print('''    usage:
         options:
            --opt    : to generate opt job file  
            --scan   : to generate scan job file 
            --freeze : to generate freeze job file
            --ts     : to generate ts job file
         Example 1: python3 --opt opt.gjf
         Example 2: python3 --scan scan_C_C 
         ''')


def main(argv):
    try:
        opts, args = getopt.getopt(argv, "ho:s:f:t:p",
                                   ["help", "opt=", "scan=", "freeze=", "ts=", "sp="])
    except getopt.GetoptError:
        print("    Oops! You forget something. Please check the usage    ")
        usage()
        sys.exit(2)

    for o, arg in opts:
        if o in ('-h', '--help'):
            usage()
            sys.exit()
        elif o in ('-o', '--opt'):
            if '.gjf' in arg:
                filename = arg
            else:
                filename = arg + '.gjf'
            opt(filename)
            print("  {} has been generated".format(filename))
        elif o in ('-s', '--scan'):
            if '.gjf' in arg:
                filename = arg
            else:
                filename = arg + '.gjf'
            scan(filename)
            print("  {} has been generated".format(filename))
        elif o in ('-f', '--freeze'):
            if '.gjf' in arg:
                filename = arg
            else:
                filename = arg + '.gjf'
            freeze(filename)
            print("  {} has been generated".format(filename))
        elif o in ('-t', '--ts'):
            if '.gjf' in arg:
                filename = arg
            else:
                filename = arg + '.gjf'
            ts(filename)
            print("  {} has been generated".format(filename))
        elif o in ('-p', '--sp'):
            if '.gjf' in arg:
                filename = arg
            else:
                filename = arg + '.gjf'
            sp(filename)
            print("  {} has been generated".format(filename))


if __name__ == '__main__':
    main(sys.argv[1:])

