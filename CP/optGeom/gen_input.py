#!/usr/bin/env python3
import argparse

parser = argparse.ArgumentParser(description="Script to generate simple ORCA input files.")

parser.add_argument('xyzfile', help="Filename for the XYZ file")
parser.add_argument('-f', '--inpfile', default="orca.inp", help="Filename for the ORCA input file")
parser.add_argument('-m', '--method', default="WB97X-D3", help="DFT functional or wave function method")
parser.add_argument('-b', '--basis', default="def2-QZVP", help="Basis set")
parser.add_argument('-p', '--procs', default=1, type=int, help="Number of processors for parallel calculations")
parser.add_argument('-c', '--charge', default=0, type=int, help="Charge of the system")
parser.add_argument('-s', '--multiplicity', default=1, type=int, help="Multiplicity of the system")

args = parser.parse_args()

sub_keywords = {
    "@METHOD@": args.method,
    "@BASIS@": args.basis,
    "@NPROCS@": str(args.procs),
    "@CHARGE@": str(args.charge),
    "@MULTIPLICITY@": str(args.multiplicity),
    "@XYZFILE@": args.xyzfile,
}

with open("orca.inp.template", "r") as f:
    text = f.read()

with open(args.inpfile, "w") as f:
    for key, value in sub_keywords.items():
        text = text.replace(key, value)
    f.write(text)
