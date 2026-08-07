#!/usr/bin/env python3
import argparse

parser = argparse.ArgumentParser(description="Script to generate simple ORCA input files")

parser.add_argument('format', choices=["orca", "molcas"], help="Format of the input files")
parser.add_argument('nconf', type=int, help="Number of configurations")
parser.add_argument('xyzfile', help="Pattern of the XYZ files (e.g. g1_<xyzfile>.xyz)")
parser.add_argument('-f', '--inpfile', default="elecTrans", help="Pattern of the input files (e.g. g1_<inpfile>.inp)")

args = parser.parse_args()

format = args.format.lower()
if format == "orca":
    with open("orca.inp.template", "r") as f:
        template = f.read()
    for n in range(args.nconf):
        filename = f"g{n+1}_{args.inpfile}.inp"
        sub_keywords = {
            "@PC@": f"g{n+1}_{args.xyzfile}.PC.xyz",
            "@XYZ@": f"g{n+1}_{args.xyzfile}.xyz"
        }
        text = template
        with open(filename, "w") as f:
            for key, value in sub_keywords.items():
                text = text.replace(key, value)
            f.write(text)

if format == "molcas":
    with open("molcas.inp.template", "r") as f:
        template = f.read()
    for n in range(args.nconf):
        filename = f"g{n+1}_{args.inpfile}.inp"
        sub_keywords = {
            "@XF@": f"g{n+1}_{args.xyzfile}.XField.xyz",
            "@XYZ@": f"g{n+1}_{args.xyzfile}.xyz"
        }
        text = template
        with open(filename, "w") as f:
            for key, value in sub_keywords.items():
                text = text.replace(key, value)
            f.write(text)
