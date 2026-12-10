import linecache
import os
import templates
import re


# two situation: one is separated xyz files; the other is integral xyz file
# argv1 null is assigned for separated xyz; else for integral xyz file
# argv 2 -1 is assigned for all the structure, else for a specific structure
# if argv1 is not null and argv2 is a number, consider how to get the structure name
# for example, the line next to the numbers for atoms in the current frame use split("")
# get to the geometry, match the pattern should be considered, as we have already known the numbers of atom
# we know when to stop read the lines. refer the molview package to see how to get xyz
# if one xyz file has more than one configuration , need to consider a wiser way
# @@ beta version, only consider the standard xyz file @@


def get_xyz_file():
    a = os.listdir(os.getcwd())
    out_list = []
    for i in a:
        if i.endswith(".xyz"):
            out_list.append(i)
    return sorted(out_list)


# get geom from xyz file
def xyz_info(file: str):
    # Read xyz file
    lines = linecache.getlines(file)
    geom = []
    num_atoms = int(lines[0])
    mol_name = file[:-4]
    # Compile regex
    coord_patt = re.compile(r"(\w+)\s+([0-9\-+.*^eEdD]+)\s+([0-9\-+.*^eEdD]+)\s+" r"([0-9\-+.*^eEdD]+)")
    # Extract xyz
    for i in range(2, 2 + num_atoms):
        coord = coord_patt.search(lines[i])
        geom.append(" " + coord.group() + '\n')

    return mol_name, geom


def opt(files=None):
    # convert all the xyz file under the current directory
    if files is None:
        files = []
    if not files:
        files = get_xyz_file()
        for file in files:
            mol_name, geom = xyz_info(file)
            templates.opt(mol_name + '.gjf', geom)
    # convert an assigned xyz file
    else:
        mol_name, geom = xyz_info(str(files))
        templates.opt(mol_name + '.gjf', geom)


def freeze(file: str):
    mol_name, geom = xyz_info(file)
    templates.freeze('freeze_' + mol_name + '.gjf', geom)


def ts(file: str):
    mol_name, geom = xyz_info(file)
    templates.ts('ts_' + mol_name + '.gjf', geom)


def scan(file: str):
    mol_name, geom = xyz_info(file)
    templates.scan('scan_' + mol_name + '.gjf', geom)


def sp(files=None):
    # convert all the xyz file under the current directory
    if files is None:
        files = []
    if not files:
        files = get_xyz_file()
        for file in files:
            mol_name, geom = xyz_info(file)
            templates.sp(mol_name + '.gjf', geom)
    # convert an assigned xyz file
    else:
        mol_name, geom = xyz_info(str(files))
        templates.sp(mol_name + '.gjf', geom)


