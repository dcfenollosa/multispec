#!/usr/bin/env python3
import argparse, re
import numpy as np

parser = argparse.ArgumentParser(description="Script to read ORCA vertical excitation (ground-state absorption) energies and dipole transition strengths")

parser.add_argument('nconf', type=int, help="Number of configurations")
parser.add_argument('pattern', help="Pattern of the OpenMolcas log file (g1_<filename>.log)")
parser.add_argument('spin', type=str.upper, choices=["SF", "SO"], help="Spin-Free or Spin-Orbit states")

args = parser.parse_args()
nconf = args.nconf
filename = args.pattern
spin = args.spin

if spin == "SF":
    vee_section = re.compile(r"^\s+ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS(.*?)ABSORPTION SPECTRUM VIA TRANSITION VELOCITY DIPOLE MOMENTS", re.MULTILINE | re.DOTALL)
elif spin == "SO":
    vee_section = re.compile(r"^\s+SOC CORRECTED ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS(.*?)SOC CORRECTED ABSORPTION SPECTRUM VIA TRANSITION VELOCITY DIPOLE MOMENTS", re.MULTILINE | re.DOTALL)

vee_pattern  = re.compile(r"^\s+\S+\s+->\s+\S+\s+(\d+\.\d+)(?:\s+\d+\.\d+){2}\s+(\d+\.\d+)(?:\s+[+-]?\d+\.\d+){4}$", re.MULTILINE)

for n in np.arange(nconf):
    with open(f"g{n+1}_{filename}.out", "r") as f:
        text = f.read()

    try:
        section = re.search(vee_section, text).group(1)
    except AttributeError:
        print("Section not found. Check the spin option.")
        exit
    energy, tdm = zip(*re.findall(vee_pattern, section))
    energy = np.array(energy, dtype=float)
    tdm = np.array(tdm, dtype=float)
    
    with open(f"res{n+1}_{filename}_{spin}.dat", "w") as f:
        f.write(f"{1:2}{0:10.6f}{0:14.6E}\n")
        for i in np.arange(energy.shape[0]):
            f.write(f"{i+2:2}{energy[i]:10.6f}{tdm[i]:14.6E}\n")
    print(f"res{n+1}_{filename}_{spin}.dat ---> Done!")
