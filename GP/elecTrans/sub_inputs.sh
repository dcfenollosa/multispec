#!/bin/bash

if [[ $# != 6 ]]
then
    cat << EOF
Submit a set of calculations in batches to a node.

Usage: ./gen_inputs.sh {xyzfile} {inpfile} {inc} {fic} {batch} {node}
Info: xyzfile	Pattern of the xyz files (e.g. g1_<pattern>.xyz)
      inpfile   Pattern of the input files (e.g. g1_<pattern>.inp)
      inc	Initial configuration to submit
      fic	Final configuration to submit
      batch	Number of configurations per calculation
      node	Node to submit the calculations
EOF
    exit
fi

xyzfile=$1
inpfile=$2
inc=$3
fic=$4
batch=$5
node=$6

for i in $(seq $inc $batch $fic)
do
    j=$((i + batch - 1))
    if [[ $j -le $fic ]]
    then
        sed -e "s/@XYZ@/$xyzfile/g" -e "s/@INP@/$inpfile/g" -e "s/@XX@/$i/g" -e "s/@YY@/$j/g" -e "s/@ZZ@/$node/g" lorca > run_${inpfile}_${i}_${j}
        qsub run_${inpfile}_${i}_${j}
    else
        sed -e "s/@XYZ@/$xyzfile/g" -e "s/@INP@/$inpfile/g" -e "s/@XX@/$i/g" -e "s/@YY@/$fic/g" -e "s/@ZZ@/$node/g" lorca > run_${inpfile}_${i}_${fic}
        qsub run_${inpfile}_${i}_${fic}
    fi
done
