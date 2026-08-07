#!/usr/bin/env python3

# usage:
# python vee_f_extractor.py "uracil radical/transitions" uracil_radical -s esa

import argparse
import numpy as np
from os import walk

def get_all_files(input_folder):
    # --------------------------------------------------------------------
    # Lists of files with xyz geometries and VEE and OS
    # --------------------------------------------------------------------

    # Read and store the names of all files in folder
    _, _, names_trans = next(walk(input_folder))
    return names_trans

def clean_files(names_trans, input_folder):
    # get only those with 'res' in name
    names_trans = [names_trans[ii] for ii in range(len(names_trans)) if names_trans[ii].find('res') != -1]
    return names_trans

def sort_files(names_trans):
    # reorder file names so that they follow ascending order
    id_trans = []
    for ii in range(len(names_trans)):
        i_ini = 3 # number of characters in 'res'
        i_end = names_trans[ii].find('_')
        id_trans.append(names_trans[ii][i_ini:i_end])

    ids = [int(id_trans[ii]) for ii in range(len(id_trans))]
    ids = np.argsort(ids)
    names_trans = [names_trans[ii] for ii in ids]
    return names_trans

def files2VEEos(names_trans, input_folder, s_type):
    # read all files and store in arrays
    isfirst = True
    for trans in names_trans:                
        # code for gsa and esa
        if s_type == 'gsa' or s_type == 'esa':
            trans_val = np.loadtxt(input_folder + trans, skiprows = 1, usecols=(1,2)).T.reshape(-1)
            if isfirst:
                VEE_os = trans_val
                isfirst = False        
            else:
                VEE_os = np.vstack((VEE_os,trans_val))
        else: # code for em
            trans_val = np.loadtxt(input_folder + trans, usecols=(1,2))
            if isfirst:
                VEE_os = trans_val[0,:]
                isfirst = False        
            else:
                VEE_os = np.vstack((VEE_os,trans_val[0,:]))
    
    return VEE_os

def save_output_file(VEE_os, input_folder, output_name, s_type):
    # define header
    n_conf, n_states = VEE_os.shape[0], VEE_os.shape[1]//2
    
    header = ['##### ' + s_type.upper() + ' Vertical Excitation Energies (VEE) and Oscillator Strengths (f) for '+ output_name + ' #####'  + '\n'
         + '## Number of configurations: ' + str(n_conf) + '\n'
         + '## Number of states/transitions: ' + str(n_states) + '\n']

    # Define column names
    vee_names = []
    f_names = []
    for ii in range(VEE_os.shape[1]//2):
        vee_names.append('VEE'+str(ii+1))
        f_names.append('f'+str(ii+1))

    col_names = np.concatenate([vee_names,f_names])
    col_names = ','.join(col_names) + '\n'

    # set file name and path
    file_name = input_folder + 'vee_f_' + output_name + '_' + s_type + '.csv'
    
    # open and write header and spectral overlap
    f = open(file_name, 'w')
    f.writelines(header)
    f.writelines(col_names)
    np.savetxt(f, VEE_os, fmt = '%.6e', delimiter=',')
    f.close()

    return str(n_conf), str(n_states)
    
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-p','--path', help='Path to folder containing VEE and f files', type=str, required=False, default = '.')
    parser.add_argument('-o','--output', help='String with molecule name', type=str, required=True)
    parser.add_argument('-s','--spectra', help='String with type of spectrum {gsa, esa, em}', type=str, required=True)
    args = parser.parse_args()
    
    # get input and output names
    input_folder = args.path + '/'
    output_name = args.output
    
    # get spectral type
    s_type = args.spectra
    
    # get all file names in folder
    names_trans = get_all_files(input_folder)
    # select those with input_name in it
    names_trans = clean_files(names_trans, input_folder)
    # sort names in alphabetic order
    names_trans = sort_files(names_trans)
    # read files and store VEE and os
    VEE_os = files2VEEos(names_trans, input_folder, s_type)
    # save results
    n_conf, n_states = save_output_file(VEE_os, input_folder, output_name, s_type)

    print('Done')
    print('There were %s configurations/geometries with %s transitions/states each' %(n_conf, n_states))
