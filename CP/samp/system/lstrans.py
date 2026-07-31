#!/usr/bin/env python3
import numpy as np
import argparse
import os
import re
import itertools

def procrustes(Q_source, P_source):
    """Calculate the structure that aligns Q to P through the best-fit proper or improper rotation."""
    Q_centroid = np.average(Q_source, axis=0)
    Q_centered = Q_source - Q_centroid
    P_centroid = np.average(P_source, axis=0)
    P_centered = P_source - P_centroid

    H = P_centered.T @ Q_centered
    U, S, Vh = np.linalg.svd(H)
    reflection = np.linalg.det(U) * np.linalg.det(Vh)

    R = np.abs(reflection) * (U @ Vh)
    t = P_centroid - (R @ Q_centroid)
    Q_aligned = (R @ Q_source.T).T + t

    return Q_aligned


# Parse command line arguments

parser = argparse.ArgumentParser(
    description="Generate Amber restart files that combine semi-classical solute sampling and classical solvent sampling."
)

parser.add_argument('nconf', type=int, help="Number of structures of the ensemble")
parser.add_argument('-p', '--qpattern', default="molecule", type=str, help="Pattern of the solute filenames (e.g. g1_<pattern>.xyz). Default: molecule")
parser.add_argument('-s', '--mpattern', default="solvent_frame", type=str, help="Pattern of the solvent filenames (e.g. <pattern>.rst7.1). Default: solvent_frame")

args = parser.parse_args()
nconf = args.nconf
qpattern = args.qpattern
mpattern = args.mpattern

# List the files of solute and solvent samplings
p = re.compile(r'\d+')
qm_list = [f for f in os.listdir() if os.path.isfile(f) and qpattern in f]
qm_files = sorted(qm_list, key=lambda s: int(re.findall(p,s)[0]))
mm_list = [f for f in os.listdir() if os.path.isfile(f) and mpattern in f]
mm_files = sorted(mm_list, key=lambda s: int(re.findall(p,s)[-1]))

for qfile, mfile in zip(qm_files, itertools.cycle(mm_files)):
    # Get the configuration index and number of atoms of the molecule from qfile
    n = int(re.findall(p, qfile)[0])
    with open(qfile, "r") as f:
        nat_molecule = int(f.readline())

    # Get the number of atoms and coordinates of the system from mfile
    with open(mfile, "r") as f:
        lines = f.readlines()
    header = lines[1].split()
    nat_system = int(header[0])
    rst7_array = []
    for line in lines[2:]:
        rst7_array.extend(float(x) for x in line.split())
    rst7_array = np.array(rst7_array)

    # Calculate the aligned structure and update the restart coordinates
    Q = np.loadtxt(qfile, skiprows=2, usecols=(1,2,3))
    P = rst7_array[:nat_molecule*3].reshape(nat_molecule, 3)
    Q_aligned = procrustes(Q, P)
    rst7_array[:nat_molecule*3] = Q_aligned.flatten()

    # Create the folder
    try:
        os.mkdir(f"shortMD_g{n}")
    except FileExistsError:
        pass

    # Generate the restart file
    with open(f"shortMD_g{n}/aligned_g{n}_{qpattern}.rst7", "w") as f:
        f.write("lstrans Generated Restart\n")
        f.write(f" {nat_system} {0:14.7E}\n")
        if (nat_system % 2 == 0):
            for i in np.arange(0, nat_system, 2):
                f.write(f"{rst7_array[3*i]:12.7f}{rst7_array[3*i+1]:12.7f}{rst7_array[3*i+2]:12.7f}")
                f.write(f"{rst7_array[3*i+3]:12.7f}{rst7_array[3*i+4]:12.7f}{rst7_array[3*i+5]:12.7f}\n")
        else:
            for i in np.arange(0, nat_system-1, 2):
                f.write(f"{rst7_array[3*i]:12.7f}{rst7_array[3*i+1]:12.7f}{rst7_array[3*i+2]:12.7f}")
                f.write(f"{rst7_array[3*i+3]:12.7f}{rst7_array[3*i+4]:12.7f}{rst7_array[3*i+5]:12.7f}\n")
            f.write(f"{rst7_array[3*(nat_system-1)]:12.7f}{rst7_array[3*(nat_system-1)+1]:12.7f}{rst7_array[3*(nat_system-1)+2]:12.7f}\n")
        f.write(f"{rst7_array[-6]:12.7f}{rst7_array[-5]:12.7f}{rst7_array[-4]:12.7f}")
        f.write(f"{rst7_array[-3]:12.7f}{rst7_array[-2]:12.7f}{rst7_array[-1]:12.7f}\n")
