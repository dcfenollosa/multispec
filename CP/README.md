# Multispec: Condensed Phase

This is a version of the `multispec` program used to calculate electronic spectra in condensed phases. The current implementation is optimized for the absorption spectra of aqueous solvated systems.

## Requirements

The molecular modeling software packages required for this workflow are listed below. The code has been prepared with respect to the specified versions, although previous and future versions may work correctly.

- ORCA (Version 6.1)
- Amber (Version 24)
- OpenMolcas (Version 25)

The code repositories listed below implement the remaining steps in the workflow.

- [anhdis](https://github.com/dalcon07-m/AnhDis)
- [GMM-NEA](https://github.com/lucerlab/GMM-NEA)
- [easyPARM](https://github.com/Abdelazim-Abdelgawwad/easyPARM)

## Setup

The main instructions for installation of each code repository have been explained in the `README` file of the root folder.

Here, we suggest how to setup the workflow each time an electronic spectrum calculation is desired. First, find the folder where the `multispec` repository has been cloned. Then copy the cloned `CP` folder where you want to calculate the electronic spectrum:
```
cp -r /path/to/multispec/CP .
``` 

## Usage

The python scripts can be executed directly (`./file.py`) or by calling the Python interpreter (`python3 file.py`). For further information on each script, use the `-h` option. The bash scripts can be executed directly (`./file.sh`) without arguments to display further information.

The workflow is divided into several stages. The following instructions explain each stage and specifies the folder the scripts are located between brackets.

### 1. Structure optimization `[optGeom]`

- Copy the initial structure file (you may choose to include explicit solvent molecules)
- Generate an ORCA input file from the template file `orca.inp`:
  ```
  gen_input.py inpfile xyzfile
  ```

### 2. Ensemble sampling `[samp]`

#### 2.1 Solute (Nuclear) sampling `[samp/solute]`

- Copy the optimization `.xyz` and `.out` files from `optGeom`
- Use `anhdis` to generate the nuclear ensemble
- If the system includes explicit solvent molecules, run:
  ```
  remove_solvent.sh natoms
  ```

#### 2.2 Solvent sampling `[samp/solvent]`

- Copy the optimization `.xyz` file from `optGeom` (excluding explicit solvent molecules)
- Use `easyPARM` to obtain the `.frcmod` file for the solute molecule
- Run:
  ```
  tleap -f tleap.in
  ```
- Perform the simulations of the system (minimization, heating, and production)
- Run:
  ```
  cpptraj -i cpptraj.in
  ```

#### 2.3 System sampling `[samp/system]`

- Copy the ensemble `g*.xyz` files from `samp/solute/ensemble`
- Copy the `.prmtop` and `*.rst7` files from `samp/solvent`
- Run:
  ```
  lstrans.py nconf
  ```
- Run the short simulations for each sample
- Run:
  ```
  nc2xyz.sh xyzfile format
  ```

### 3. Vertical electronic transitions `[elecTrans]`

The electronic transitions can be calculated with OpenMolcas (multiconfigurational wavefunction methods) or ORCA (TD-DFT). Thus, some of the following steps should only be followed in one of the programs.

- Copy the ensemble `g*xyz` files from `samp/system/shortMD_g*`
- [OpenMolcas] Copy the optimization `.xyz` file from `optGeom` (excluding explicit solvent molecules) to `cas/` and select the Complete Active Space (CAS)
- Modify the input template file (`orca.inp` or `molcas.inp`) and run:
  ```
  gen_inputs.sh nconf format xyzfile inpfile
  ```
- Modify the job submission file (`lorca` or `lmolcas`) and run:
  ```
  sub_inputs.sh xyzfile inpfile format inc fic batch node
  ```
- Extract the electronic transition values by running:
  ```
  molcas2res.py nconf filename spin
  orca2res.py nconf filename spin
  ```

### 4. Spectrum convolution `[convSpec]`

- Copy the `res*.dat` files from `elecTrans`
- Use `GMM-NEA` to obtain the convoluted spectrum

## Notes

Examples of PBS/Torque job sumbmission for ORCA, Amber, and OpenMolcas are provided in the `lorca.template`, `lamber.template`, and `lmolcas.template` files, respectively. Job submission files without the `.template` suffix are used automatically in the workflow and should be modified, if necessary.

Example input files for ORCA and OpenMolcas are provided in the `orca.inp.template` and `molcas.inp.template`, respectively. Input files without the `.template` suffix are used auromatically in the workflow and should be modified, if necessary. The Amber input files (`minimization.in`, `heating.in`, and `production.in`) are included into the workflow and should be modified to change the conditions of the simulations.

The `tleap.in` and `cpptraj.in` files can also be modified, if necessary. The number of solvent snapshots is obtained via `cpptraj.in`, and the system should be allowed to relax, for around 0.4 ns, before selecting the snapshots.

In the cases where the optimization include explicit solvent molecules, the atoms of the solute must be listed before the solvent atoms.
