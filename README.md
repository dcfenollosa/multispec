# Multispec

Tool for predicting electronic spectra (ground and excited-state absorption, spontaneous and stimulated emision, transient absorption) using nuclear ensemble approaches. The electronic transitions are calculated via multiconfigurational quantum chemistry or Time-Dependent Density Functional Theory. This software can be used for both gas and condensed phases.

## Requirements

The molecular modeling software packages required for this workflow are listed below. The code has been prepared with respect to the specified versions, although previous and future versions may work correctly.

- ORCA (Version 6.1)
- Amber (Version 24)
- OpenMolcas (Version 26)

The code repositories listed below implement the remaining steps in the workflow.

- [anhdis](https://github.com/dalcon07-m/AnhDis)
- [GMM-NEA](https://github.com/lucerlab/GMM-NEA)
- [easyPARM](https://github.com/Abdelazim-Abdelgawwad/easyPARM)

## Setup

The recommended setup of Multispec follows these steps:
- Clone the repositories:
```
git clone https://github.com/qcexval/multispec.git
git clone https://github.com/dalcon07-m/AnhDis.git
git clone https://github.com/lucerlab/GMM-NEA.git
git clone https://github.com/Abdelazim-Abdelgawwad/easyPARM.git
````
- Copy the additional repositories into the multispec workflow (or setup paths for each repository):
```
cp AnhDis/* multispec/GP/samp
cp Anhdis/* multispec/CP/samp/solute
cp GMM-NEA/* multispec/GP/convSpec
cp GMM-NEA/* multispec/CP/convSpec
cp -r easyPARM multispec/CP/samp/solvent
``` 
- Configure the job submission and input templates to your preferences.
- Move the `multispec` folder to the desired path:
```
mv multispec /path/to/multispec
```
- Then, each time multispec is needed, you can copy the workflow with your default configuration with:
```
cp -r /path/to/multispec/GP multispec
cp -r /path/to/multispec/CP multispecsol
```
