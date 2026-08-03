#!/usr/bin/env python3
import argparse, re
import numpy as np

parser = argparse.ArgumentParser(description="Script to read OpenMolcas vertical excitation (ground-state absorption) energies and dipole transition strengths")

parser.add_argument('nconf', type=int, help="Number of configurations")
parser.add_argument('pattern', help="Pattern of the OpenMolcas log file (g1_<filename>.log)")
parser.add_argument('spin', type=str.upper, choices=["SF", "SO"], help="Spin-Free or Spin-Orbit states")

args = parser.parse_args()
nconf = args.nconf
filename = args.pattern
spin = args.spin

if spin == "SF":
    vee_pattern = re.compile(r"^::    RASSI State +(\d+) +Total energy: +(-?\d+.\d+)$", re.MULTILINE)
    tdm_section = re.compile(r"Dipole transition strengths \(spin-free states\):(.*?)Velocity transition strengths \(spin-free states\):", re.DOTALL)
elif spin == "SO":
    vee_pattern = re.compile(r"^::    SO-RASSI State +(\d+) +Total energy: +(-?\d+.\d+)$", re.MULTILINE)
    tdm_section = re.compile(r"Dipole transition strengths \(SO states\):(.*?)Velocity transition strengths \(SO states\):", re.DOTALL)

tdm_pattern = re.compile(rf"^ +1 +(\d+) +(\d\.\d+E.\d+).*$", re.MULTILINE)

for n in np.arange(nconf):
    with open(f"g{n+1}_{filename}.log", "r") as f:
        text = f.read()

    roots, energies = zip(*vee_pattern.findall(text))
    roots = np.array(roots, dtype=int)
    energies = np.array(energies, dtype=float)
    energies = (energies - np.min(energies)) * 27.211399
    
    section = tdm_section.search(text).group(1)
    osc_roots, osc_values = zip(*tdm_pattern.findall(section))
    osc_roots = np.array(osc_roots, dtype=int)
    osc_values = np.array(osc_values, dtype=float)
    oscillators = np.zeros_like(energies)
    oscillators[osc_roots - 1] = osc_values
    
    with open(f"res{n+1}_{filename}_{spin}.dat", "w") as f:
        for i in np.arange(roots.shape[0]):
            f.write(f"{roots[i]:2}{energies[i]:10.6f}{oscillators[i]:14.6E}\n")
    print(f"res{n+1}_{filename}_{spin}.dat ---> Done!")
