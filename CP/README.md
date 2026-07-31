# MultispeSol
--------------------------------------------------------------------------------
Multispec Tool   July 2026
--------------------------------------------------------------------------------
Program for predicting UV spectra in gas phase, aqueous phase and interface with
multiconfigurational quantum chemistry
--------------------------------------------------------------------------------





--------------------------------------------------------------------------------
Requirements
--------------------------------------------------------------------------------

This set of scripts requires the following code packages:
- anhdis
- gmm-nea
The calculations necessary to compute the spectrum require the quantum chemistry
packages ORCA and OpenMolcas. 
In case of simulating solvent (i.e. water), the program Amber and the code:
- esayPARM
are needed.

--------------------------------------------------------------------------------
Installation
--------------------------------------------------------------------------------






--------------------------------------------------------------------------------
Usage
--------------------------------------------------------------------------------

The python scripts in this package can be executed using `python3 file.py` or 
`./file.py` if execution permits are given. The scripts may have optional
settings (see -h for further details).

The spectra calculation protocol is divided into several stages, each of which
has its own folder labelled between brackets.

1 / Structure optimization [ optGeom ]
--------------------------------------
 - Edit the orca.template file if necessary and run:
     gen_input.py inpfile xyzfile

2 / Ensemble sampling [ samp ]
------------------------------

2.1 / Solute (Nuclear) sampling [ samp/solute ]
 - Copy the .xyz and .out files from optGeom
 - Use anhdis to generate the nuclear ensemble
 - If the system includes explicit solvent molecules, run:
     remove_solvent.sh natoms

2.2 / Solvent sampling [ samp/solvent ]
 - Copy the .xyz file from optGeom to easyPARM/ (without explicit solvent molecules)
 - Use easyPARM to obtain the .frcmod file for the solute molecule
 - Edit tleap.in if necessary and run:
     tleap -f tleap.in
 - Copy the .prmtop and .inpcrd from easyPARM/
 - Prepare the system via minimization, heating and production simulations
 - Edit cpptraj.in if necessary and run:
     cpptraj -i cpptraj.in

2.3 / System sampling [ samp/system ]
 - Copy the g*.xyz files from samp/solute/ensemble
 - Copy the .prmtop and *.rst7 files from samp/solvent
 - Prepare the new combined systems by running:
     lstrans.py nconf
 - Extract the definitive structure by running:
     nc2xyz.sh filename
   
3 / Vertical electronic transitions [ elecTrans ]
-------------------------------------------------
 - Copy the shortMD_g*/g*xyz files from samp/system
 - Copy the .xyz file from optGeom to orbs/ (without explicit solvent molecules)
 - Select the CAS of the molecule
 - Copy the .Orb file from elecTrans/orbs
 - Modify the molcas_template.inp and run:
     gen_inputs.sh filename nconf
 - Submit the calculations by modifying the file lopenmolcas and running:
     sub_inputs.sh
 - Extract the electrnic transition values by running:
     om2res.py nconf filename spin

4 / Spectrum convolution [ convSpec ]
-------------------------------------
 - Copy the res*.dat files from elecTrans
 - Use GMM-NEA to obtain the convoluted spectrum

--------------------------------------------------------------------------------
Notes
--------------------------------------------------------------------------------

- Examples for job submitions are given as job.template files.
- Examples for ORCA inputs are given as .inp files.
- Examples for Amber inputs are given as .in files.
- Examples for OpenMolcas inputs are given as .inp files.
- If explicit solvent molecules are considered, they must be included after the solute in the .xyz file.
- The number of snapshots of the solvent depends on the values given to trajin in cpptraj.in.
