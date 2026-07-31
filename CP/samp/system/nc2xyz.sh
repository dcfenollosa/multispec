#!/bin/bash

if [[ $# != 1 ]]
then
    cat << EOF
Usage: ./nc2xyz.sh {filename}
Info: filename	Pattern of the xyz file (g1_<filename>.xyz)
EOF
    exit
fi

module purge
module load amber

HomeDir=$(pwd)
Pattern=$1

for WorkDir in $(ls -dv ${HomeDir}/shortMD_*)
do
    cd $WorkDir
    NConf=$(basename $WorkDir | grep -o -E '[0-9]+')

    cpptraj -i $HomeDir/nc2pdb.in > cpptraj.log
    
    NAtoms=$(grep -i "MOL" production.pdb | wc -l)
    echo "$NAtoms" > g${NConf}_${Pattern}.xyz
    echo "" >> g${NConf}_${Pattern}.xyz
    grep -i "MOL" production.pdb | awk '{printf "%2s %12.6f %12.6f %12.6f\n", $3, $6, $7, $8}' >> g${NConf}_${Pattern}.xyz

    NAtoms=$(grep -i "WAT" production.pdb | wc -l)
    echo "${NAtoms} angstrom" > g${NConf}_${Pattern}.XField.xyz
    grep -i "WAT" production.pdb | awk '{printf "%10.4f %10.4f %10.4f %10.4f 0.0 0.0 0.0\n", $6, $7, $8, $9}' >> g${NConf}_${Pattern}.XField.xyz

    echo "Conf $NConf done"
done
