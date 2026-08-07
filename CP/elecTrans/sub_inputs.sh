#!/bin/bash

if [[ $# != 7 ]]
then
    cat << EOF
Submit a set of calculations in batches to a node.

Usage: ./gen_inputs.sh {xyzfile} {inpfile} {format} {inc} {fic} {batch} {node}
Info: xyzfile	Pattern of the xyz files (e.g. g1_<pattern>.xyz)
      inpfile   Pattern of the input files (e.g. g1_<pattern>.inp)
      format    Software for electronic structure calculation (orca or molcas)
      inc	Initial configuration to submit
      fic	Final configuration to submit
      batch	Number of configurations per calculation
      node	Node to submit the calculations
EOF
    exit
fi

xyzfile=$1
inpfile=$2
format=$(echo $3 | awk '{print tolower($0)}')
inc=$4
fic=$5
batch=$6
node=$7

if [ $format = "orca" ]; then
    launcher="lorca.template"
elif [ $format = "molcas" ]; then
    launcher="lmolcas.template"
else
    echo "Error: Unrecognized format option."
    exit 1
fi

for i in $(seq $inc $batch $fic)
do
    j=$((i + batch - 1))
    if [[ $j -le $fic ]]
    then
        sed -e "s/@XYZ@/$xyzfile/g" -e "s/@INP@/$inpfile/g" -e "s/@XX@/$i/g" -e "s/@YY@/$j/g" -e "s/@ZZ@/$node/g" $launcher > run_${inpfile}_${i}_${j}
        qsub run_${inpfile}_${i}_${j}
    else
        sed -e "s/@XYZ@/$xyzfile/g" -e "s/@INP@/$inpfile/g" -e "s/@XX@/$i/g" -e "s/@YY@/$fic/g" -e "s/@ZZ@/$node/g" $launcher > run_${inpfile}_${i}_${fic}
        qsub run_${inpfile}_${i}_${fic}
    fi
done
