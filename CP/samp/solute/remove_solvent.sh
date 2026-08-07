#!/bin/bash

if [[ $# != 1 ]]
then
    cat << EOF
Remove the explicit solvent molecules in the generated structures.

Usage: ./remove_solvent.sh {natoms}
Info: natoms	Number of atoms of the solute
EOF
    exit 0
fi

natoms=$1
for file in $(ls -v ensemble/g*xyz)
do
    sed -ni.bak -e "1 s/.*/$natoms/" -e "1,$((natoms+2))p" $file
done
