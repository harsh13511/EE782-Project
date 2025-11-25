# # my_model_utils.py

# from neuron import h
# import pandas as pd
# import numpy as np
# import logging

# logger = logging.getLogger(__name__)

# class NeuronPlotter:
#     """A minimal plotter class to get segment coordinates for sorting purposes."""
#     def __init__(self, cell):
#         # Assumes your cell object has these lists, populated by your HOC file
#         self.all_sections = list(cell.apical_list) + list(cell.basal_list)
#         self.seg_coords = self._get_all_seg_coords()

#     def _get_all_seg_coords(self):
#         """Helper method to get the 3D coordinates for every segment."""
#         coords = {}
#         h.define_shape()
#         for sec in self.all_sections:
#             n3d = int(h.n3d(sec=sec))
#             y_coords = [h.y3d(j, sec=sec) for j in range(n3d)]
#             coords[sec.name()] = np.mean(y_coords) if y_coords else 0
#         return coords

#     def get_section_y_coord(self, sec):
#         """Returns the pre-calculated average Y coordinate for a given section."""
#         return self.seg_coords.get(sec.name(), 0)


# def create_synapses(cell):
#     """
#     Creates one AMPA, one NMDA, and one GABA synapse on every dendritic and
#     apical segment of the provided cell.
    
#     Args:
#         cell: The instantiated NEURON cell object wrapper.
        
#     Returns:
#         A Pandas DataFrame (`syn_df`) cataloging all created synapses.
#     """
#     logger.info('Creating AMPA, NMDA, and GABA synapses on all dendritic and apical segments...')

#     all_segments, seg_lens, sections = [], [], []

#     # Use the SectionLists defined in your HOC file, accessed via the cell object
#     dendritic_sections = list(cell.apical_list) + list(cell.basal_list)
#     for sec in dendritic_sections:
#         for seg in sec:
#             all_segments.append(seg)
#             seg_lens.append(sec.L / sec.nseg)
#             sections.append(sec)

#     ampa_syns, ampa_netcons = [], []
#     nmda_syns, nmda_netcons = [], []
#     gaba_syns, gaba_netcons = [], []

#     # Get synapse names from your .mod files
#     AMPA_MECHANISM = "ghkampa"
#     NMDA_MECHANISM = "ghknmda"
#     GABA_MECHANISM = "gaba_syn"

#     logger.info(f"Using '{AMPA_MECHANISM}', '{NMDA_MECHANISM}', and '{GABA_MECHANISM}'.")

#     for seg in all_segments:
#         # Create AMPA Synapse
#         ampa_syn = getattr(h, AMPA_MECHANISM)(seg)
#         ampa_netcon = h.NetCon(None, ampa_syn)
#         ampa_syns.append(ampa_syn)
#         ampa_netcons.append(ampa_netcon)

#         # Create NMDA Synapse
#         nmda_syn = getattr(h, NMDA_MECHANISM)(seg)
#         nmda_netcon = h.NetCon(None, nmda_syn)
#         nmda_syns.append(nmda_syn)
#         nmda_netcons.append(nmda_netcon)

#         # Create GABA Synapse
#         gaba_syn = getattr(h, GABA_MECHANISM)(seg)
#         gaba_netcon = h.NetCon(None, gaba_syn)
#         gaba_syns.append(gaba_syn)
#         gaba_netcons.append(gaba_netcon)
        
#     # The DataFrame now needs to accommodate three types of synapses per location.
#     # The simplest way is to treat AMPA and NMDA as separate excitatory channels.
#     # This means your TCN will have more input channels, but it's the cleanest approach.
    
#     # Create a list of dictionaries to build the DataFrame
#     syn_data_list = []
#     for i in range(len(all_segments)):
#         # AMPA row
#         syn_data_list.append({
#             'type': 'AMPA',
#             'segments': all_segments[i],
#             'seg_lens': seg_lens[i],
#             'synapses': ampa_syns[i],
#             'netcons': ampa_netcons[i],
#             'section_obj': sections[i]
#         })
#         # NMDA row
#         syn_data_list.append({
#             'type': 'NMDA',
#             'segments': all_segments[i],
#             'seg_lens': seg_lens[i],
#             'synapses': nmda_syns[i],
#             'netcons': nmda_netcons[i],
#             'section_obj': sections[i]
#         })
#         # GABA row
#         syn_data_list.append({
#             'type': 'GABA',
#             'segments': all_segments[i],
#             'seg_lens': seg_lens[i],
#             'synapses': gaba_syns[i],
#             'netcons': gaba_netcons[i],
#             'section_obj': sections[i]
#         })

#     syn_df = pd.DataFrame(syn_data_list)
    
#     # Sort synapses by their physical Y-coordinate
#     logger.info("Sorting synapses by Y-coordinate...")
#     plotter = NeuronPlotter(cell)
#     syn_df['y_coord'] = syn_df['section_obj'].apply(plotter.get_section_y_coord)
    
#     syn_df = syn_df.sort_values(by='y_coord').drop(columns=['section_obj', 'y_coord']).reset_index(drop=True)
    
#     # For compatibility with the rest of the script, we need to present
#     # the synapses in separate lists within the final 'syns' object.
#     # We will return an object-like structure (a dictionary or a simple class)
#     # instead of just the DataFrame.

#     class SynapseContainer:
#         def __init__(self, df):
#             self.exc_synapses = df[df['type'].isin(['AMPA', 'NMDA'])]['synapses'].tolist()
#             self.exc_netcons = df[df['type'].isin(['AMPA', 'NMDA'])]['netcons'].tolist()
            
#             self.inh_synapses = df[df['type'] == 'GABA']['synapses'].tolist()
#             self.inh_netcons = df[df['type'] == 'GABA']['netcons'].tolist()
            
#             # The full DataFrame is useful for debugging and other info
#             self.full_df = df
            
#             # For compatibility with `syns.seg_lens` used later
#             # We'll provide the lengths for the excitatory synapses
#             self.seg_lens = df[df['type'].isin(['AMPA', 'NMDA'])]['seg_lens'].tolist()

#     syns_container = SynapseContainer(syn_df)

#     logger.info(f"Successfully created and cataloged {len(syns_container.exc_synapses)} excitatory (AMPA+NMDA) and {len(syns_container.inh_synapses)} inhibitory synapses.")

#     return syns_container


from neuron import h,gui
import pandas as pd
import numpy as np
import os
import logging
import sys
import pathlib

sys.path.append(str(pathlib.Path(__file__).parent.parent.parent.parent.parent.parent.absolute()))


logger = logging.getLogger(__name__)

PARAMETER_SETS = {
    'human':{
        'AMPANMDA_e': 0,
        'tau_r_AMPA':0.3,
        'tau_d_AMPA':1.8,
        'tau_r_NMDA':5,
        'tau_d_NMDA':43,
        'gamma':0.078,
        'NMDA_ratio':0.00131/0.00088,
        'AMPA_default_conductance':0.00088,
        
        'GABAA_e': -80,
        'tau_r_GABAA':0.2,
        'tau_d_GABAA':8,
        'GABAB_ratio': 0,
        'GABAA_default_conductance':0.0007,

        'celsius':34.0,
    },

    'human_rat_gamma':{
        'AMPANMDA_e': 0,
        'tau_r_AMPA':0.3,
        'tau_d_AMPA':1.8,
        'tau_r_NMDA':5,
        'tau_d_NMDA':43,
        'gamma':0.062,
        'NMDA_ratio':0.00131/0.00088,
        'AMPA_default_conductance':0.00088,
        
        'GABAA_e': -80,
        'tau_r_GABAA':0.2,
        'tau_d_GABAA':8,
        'GABAB_ratio': 0,
        'GABAA_default_conductance':0.0007,

        'celsius':34.0,
    },

    'rat':{
        'AMPANMDA_e': 0,
        'tau_r_AMPA':0.2,
        'tau_d_AMPA':1.7,
        'tau_r_NMDA':0.29,
        'tau_d_NMDA':43,
        'gamma':0.062,
        'NMDA_ratio':0.0003/0.0004,
        'AMPA_default_conductance':0.0004,
        
        'GABAA_e': -80,
        'tau_r_GABAA':0.2,
        'tau_d_GABAA':8,
        'GABAB_ratio': 0,
        'GABAA_default_conductance':0.0007,

        'celsius':34.0,
    },

    'rat_human_gamma':{
        'AMPANMDA_e': 0,
        'tau_r_AMPA':0.2,
        'tau_d_AMPA':1.7,
        'tau_r_NMDA':0.29,
        'tau_d_NMDA':43,
        'gamma':0.078,
        'NMDA_ratio':0.0003/0.0004,
        'AMPA_default_conductance':0.0004,
        
        'GABAA_e': -80,
        'tau_r_GABAA':0.2,
        'tau_d_GABAA':8,
        'GABAB_ratio': 0,
        'GABAA_default_conductance':0.0007,

        'celsius':34.0,
    },
}

# def create_synapses(cell, parameter_set_name):
#     params = PARAMETER_SETS[parameter_set_name]

#     logger.info(f'Creating synapses for parameter set: {parameter_set_name}')

#     dend_secs = ['dend','apic']
#     num_segments = 0
#     all_segments = []
#     seg_lens  = []
#     for sec in cell.all: 
#         if sum([1 for i in dend_secs if i in sec.name()]):
#             num_segments+= sec.nseg
#             for seg in sec:
#                 all_segments.append(seg)
#                 seg_lens.append(seg.sec.L/sec.nseg)


#     # Create excitatory and inhibitory synapses per segment
#     exc_synapses = []
#     exc_netcons = []
#     inh_synapses = []
#     inh_netcons =[]
#     for seg in all_segments:
#         if 'old_impl' in params and params['old_impl']:
#             AMPANMDA = h.ProbAMPANMDA2(seg)
#             AMPANMDA.tau_r_AMPA = params['tau_r_AMPA']
#             AMPANMDA.tau_d_AMPA = params['tau_d_AMPA']
#             AMPANMDA.tau_r_NMDA = params['tau_r_NMDA']
#             AMPANMDA.tau_d_NMDA = params['tau_d_NMDA']
#             if 'old_weight' in params and params['old_weight']:
#                 AMPANMDA.gmax = params['AMPA_default_conductance']
#             else:
#                 AMPANMDA.gmax = 1
#             AMPANMDA.e = params['AMPANMDA_e']
#             AMPANMDA.Use = 1
#             AMPANMDA.u0 = 0
#             AMPANMDA.Dep = 0
#             AMPANMDA.Fac = 0
#             AMPANMDA_ncon = h.NetCon(None, AMPANMDA)
#             if 'old_weight' in params and params['old_weight']:
#                 AMPANMDA_ncon.weight[0] = 1
#             else:
#                 AMPANMDA_ncon.weight[0] = params['AMPA_default_conductance']
#         else:
#             AMPANMDA = h.AMPANMDA_EMS(seg)
#             AMPANMDA.e = params['AMPANMDA_e']
#             AMPANMDA.tau_r_AMPA = params['tau_r_AMPA']
#             AMPANMDA.tau_d_AMPA = params['tau_d_AMPA']
#             AMPANMDA.tau_r_NMDA = params['tau_r_NMDA']
#             AMPANMDA.tau_d_NMDA = params['tau_d_NMDA']
#             AMPANMDA.gamma = params['gamma']
#             AMPANMDA.NMDA_ratio = params['NMDA_ratio']
#             AMPANMDA_ncon = h.NetCon(None, AMPANMDA)
#             AMPANMDA_ncon.weight[0] = params['AMPA_default_conductance']

#         exc_synapses.append(AMPANMDA)
#         exc_netcons.append(AMPANMDA_ncon)

#     # for naming, it is better to run it twice
#     for seg in all_segments:
#         if 'old_impl' in params and params['old_impl']:
#             GABAAB = h.ProbUDFsyn2(seg)
#             GABAAB.tau_r = params['tau_r_GABAA']
#             GABAAB.tau_d = params['tau_d_GABAA']
#             GABAAB.e = params['GABAA_e']
#             if 'old_weight' in params and params['old_weight']:
#                 GABAAB.gmax = params['GABAA_default_conductance']
#             else:
#                 GABAAB.gmax = 1
#             GABAAB.Use = 1
#             GABAAB.u0 = 0
#             GABAAB.Dep = 0
#             GABAAB.Fac = 0
#             GABAAB_ncon = h.NetCon(None, GABAAB)
#             if 'old_weight' in params and params['old_weight']:
#                 GABAAB_ncon.weight[0] = 1
#             else:
#                 GABAAB_ncon.weight[0] = params['GABAA_default_conductance']
#         else:
#             GABAAB = h.GABAAB_EMS(seg)
#             GABAAB.e_GABAA = params['GABAA_e']
#             GABAAB.tau_r_GABAA = params['tau_r_GABAA']
#             GABAAB.tau_d_GABAA = params['tau_d_GABAA']
#             GABAAB.GABAB_ratio = params['GABAB_ratio']
#             GABAAB_ncon = h.NetCon(None, GABAAB)
#             GABAAB_ncon.weight[0] = params['GABAA_default_conductance']

#         inh_synapses.append(GABAAB)
#         inh_netcons.append(GABAAB_ncon)
        
#     syns = pd.DataFrame({'segments':all_segments,'seg_lens':seg_lens, 'exc_synapses':exc_synapses, 'exc_netcons':exc_netcons,
#                         'inh_synapses':inh_synapses, 'inh_netcons':inh_netcons})
                   

#     logger.info(f"Setting temperature to be {params['celsius']} degree celsius")
#     h.celsius = params['celsius']

#     return syns

# In my_model_utils.py

def create_synapses(cell, parameter_set_name):
    params = PARAMETER_SETS[parameter_set_name]

    logger.info(f'Creating synapses for parameter set: {parameter_set_name}')

    # --- START: NEW LOGIC FOR LOG-NORMAL WEIGHTS ---

    # 1. Define parameters for the log-normal distribution.
    #    You can easily adjust these values for your experiments.
    target_mode_exc_g = params['AMPA_default_conductance']  # e.g., 0.0004 µS
    sigma_exc = 1  # Controls the tail heaviness for excitatory weights

    target_mode_inh_g = params['GABAA_default_conductance'] # e.g., 0.0007 µS
    sigma_inh = 1  # Controls the tail heaviness for inhibitory weights
    
    # 2. Calculate the underlying mu parameter needed by numpy's lognormal function.
    mu_exc = np.log(target_mode_exc_g) + (sigma_exc ** 2)
    mu_inh = np.log(target_mode_inh_g) + (sigma_inh ** 2)
    
    logger.info(f"Synaptic strengths will be drawn from log-normal distributions.")
    logger.info(f"Excitatory mode ~{target_mode_exc_g:.5f} µS, sigma={sigma_exc}")
    logger.info(f"Inhibitory mode ~{target_mode_inh_g:.5f} µS, sigma={sigma_inh}")

    # --- END OF NEW LOGIC ---

    dend_secs = ['dend','apic']
    all_segments = []
    seg_lens  = []
    for sec in cell.all: 
        if sum([1 for i in dend_secs if i in sec.name()]):
            for seg in sec:
                all_segments.append(seg)
                seg_lens.append(sec.L/sec.nseg)

    # --- SAMPLE THE WEIGHTS BEFORE THE LOOP ---
    num_syns = len(all_segments)
    exc_conductances = np.random.lognormal(mean=mu_exc, sigma=sigma_exc, size=num_syns)
    inh_conductances = np.random.lognormal(mean=mu_inh, sigma=sigma_inh, size=num_syns)
    logger.info(f"Sampled {num_syns} conductances. Exc mean={np.mean(exc_conductances):.6f}, Inh mean={np.mean(inh_conductances):.6f}")

    # Create excitatory and inhibitory synapses per segment
    exc_synapses = []
    exc_netcons = []
    inh_synapses = []
    inh_netcons =[]
    
    # We now use one loop and an index `i` to get the pre-sampled weights
    for i, seg in enumerate(all_segments):
        # Create Excitatory Synapse
        AMPANMDA = h.AMPANMDA_EMS(seg)
        AMPANMDA.e = params['AMPANMDA_e']
        AMPANMDA.tau_r_AMPA = params['tau_r_AMPA']
        AMPANMDA.tau_d_AMPA = params['tau_d_AMPA']
        AMPANMDA.tau_r_NMDA = params['tau_r_NMDA']
        AMPANMDA.tau_d_NMDA = params['tau_d_NMDA']
        AMPANMDA.gamma = params['gamma']
        AMPANMDA.NMDA_ratio = params['NMDA_ratio']
        AMPANMDA_ncon = h.NetCon(None, AMPANMDA)
        
        # ** THE KEY CHANGE IS HERE **
        # Assign the unique, randomly sampled conductance
        AMPANMDA_ncon.weight[0] = exc_conductances[i]

        exc_synapses.append(AMPANMDA)
        exc_netcons.append(AMPANMDA_ncon)

        # Create Inhibitory Synapse
        GABAAB = h.GABAAB_EMS(seg)
        GABAAB.e_GABAA = params['GABAA_e']
        GABAAB.tau_r_GABAA = params['tau_r_GABAA']
        GABAAB.tau_d_GABAA = params['tau_d_GABAA']
        GABAAB.GABAB_ratio = params['GABAB_ratio']
        GABAAB_ncon = h.NetCon(None, GABAAB)
        
        # ** THE KEY CHANGE IS HERE **
        GABAAB_ncon.weight[0] = inh_conductances[i]

        inh_synapses.append(GABAAB)
        inh_netcons.append(GABAAB_ncon)
        
    # This part is now identical to the author's original code
    syns = pd.DataFrame({'segments':all_segments,'seg_lens':seg_lens, 'exc_synapses':exc_synapses, 'exc_netcons':exc_netcons,
                        'inh_synapses':inh_synapses, 'inh_netcons':inh_netcons})
                   
    logger.info(f"Setting temperature to be {params['celsius']} degree celsius")
    h.celsius = params['celsius']

    # The function returns a DataFrame, just like the original
    return syns