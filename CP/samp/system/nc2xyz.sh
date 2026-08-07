#!/bin/bash

if [[ $# != 2 ]]
then
    cat << EOF
Extract the last frame of each short simulation and convert it to a point charge field. The format depends on the quantum chemistry package used for later calculations.

Usage: ./nc2xyz.sh {filename} {format}
Info: filename	Pattern of the xyz file (g1_<filename>.xyz)
      format    Format of the point charge field (orca or molcas)
EOF
    exit
fi

module purge
module load amber

HomeDir=$(pwd)
Pattern=$1
Format=$(echo $2 | awk '{print tolower($0)}')

for WorkDir in $(ls -dv ${HomeDir}/shortMD_*)
do
    cd $WorkDir
    NConf=$(basename $WorkDir | grep -o -E '[0-9]+')

    cpptraj -i $HomeDir/nc2pdb.in > cpptraj.log
    
    NAtoms=$(grep -i "MOL" production.pdb | wc -l)
    echo "$NAtoms" > g${NConf}_${Pattern}.xyz
    echo "" >> g${NConf}_${Pattern}.xyz
    grep -i "MOL" production.pdb | awk '{printf "%2s %12.6f %12.6f %12.6f\n", $11, $6, $7, $8}' >> g${NConf}_${Pattern}.xyz

    if [ $Format = "orca" ]; then
        NAtoms=$(grep -i "WAT" production.pdb | wc -l)
        echo "${NAtoms}" > g${NConf}_${Pattern}.PC.xyz
        grep -i "WAT" production.pdb | awk '{printf "%10.4f %10.4f %10.4f %10.4f\n", $9, $6, $7, $8}' >> g${NConf}_${Pattern}.PC.xyz
    elif [ $Format = "molcas" ]; then
        NAtoms=$(grep -i "WAT" production.pdb | wc -l)
        echo "${NAtoms} angstrom" > g${NConf}_${Pattern}.XField.xyz
        grep -i "WAT" production.pdb | awk '{printf "%10.4f %10.4f %10.4f %10.4f 0.0 0.0 0.0\n", $6, $7, $8, $9}' >> g${NConf}_${Pattern}.XField.xyz
    else
        echo "Error: Unrecognized format option."
        exit 1
    fi

    echo "Conf $NConf done"
done
