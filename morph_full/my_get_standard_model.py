# # my_get_standard_model.py (Revised)

# from neuron import h
# import os
# import logging

# # Import the new, custom utility function from the file we created
# from my_model_utils import create_synapses

# logger = logging.getLogger(__name__)

# def create_cell(path_to_hoc, max_segment_length=None):
#     """
#     Loads the 'projfull.hoc' model, instantiates it, and attaches synapses.
    
#     Args:
#         path_to_hoc (str): The full path to your 'projfull.hoc' file.
#         max_segment_length (float, optional): This argument is kept for API 
#             compatibility but is not used, as 'projfull.hoc' handles its own
#             segmentation.
            
#     Returns:
#         cell: A container object holding references to the neuron's sections.
#         syns: The SynapseContainer object cataloging the cell's synapses.
#     """
#     logger.info(f"Loading HOC file: {path_to_hoc}")
#     h.load_file(path_to_hoc)
    
#     # Your 'projfull.hoc' file executes and creates many SectionLists and a `soma`
#     # section in the top-level 'h' namespace. We will create a simple container 
#     # object to hold them, which will act as our 'cell'.
    
#     class CellContainer:
#         def __init__(self):
#             # These components are created and populated by projfull.hoc
#             # This makes them accessible via `cell.soma`, `cell.apical_list`, etc.
            
#             # The soma is a single section, not a list
#             self.soma = h.soma 
            
#             # These are SectionList objects
#             self.apical_list = h.apical_list
#             self.basal_list = h.basal_list
#             self.all = h.all # The 'all' list is useful for some generic operations

#     cell = CellContainer()
#     logger.info("Cell from projfull.hoc loaded and wrapped in a Python container.")
    
#     # The HOC file has already set all biophysics and ion channels.
#     # Now, we call our utility to add the standard set of synapses.
#     syns = create_synapses(cell)

#     logger.info(f"Temperature is {h.celsius} degrees celsius")
    
#     return cell, syns



# get_standard_model.py (NEW CONTENTS)

# my_get_standard_model.py (Final and Corrected)

import os
import logging
import pandas as pd
from neuron import h
# We no longer need to import 'nrn'
from my_model_utils import create_synapses

logger = logging.getLogger(__name__)

def create_cell(path_to_hoc, max_segment_length=None):
    """
    Loads the 'projfull.hoc' model, ensures mechanisms are loaded,
    and attaches synapses.
    """
    
    # --- The GUARANTEED Fix ---
    # Change the current working directory to where the HOC file is.
    # This is crucial so that NEURON can find the x86_64 folder.
    model_dir = os.path.dirname(os.path.abspath(path_to_hoc))
    os.chdir(model_dir)
    
    # This standard HOC command loads GUI tools, but its most important
    # side-effect is that it forces NEURON to load compiled mechanisms
    # from the current working directory. THIS is the robust way.
    h.load_file('nrngui.hoc')
    # --- End of Fix ---

    hoc_filename = os.path.basename(path_to_hoc)
    logger.info(f"Loading HOC file: {hoc_filename}")
    h.load_file(hoc_filename)
    
    class CellContainer:
        def __init__(self):
            self.soma = h.soma 
            self.apical_list = h.apical_list
            self.basal_list = h.basal_list
            self.all = h.all
            
    cell = CellContainer()
    logger.info("Cell from projfull.hoc loaded.")
    
    # The 'rat' parameter set is defined in my_model_utils.py
    syns = create_synapses(cell, 'rat')
    
    return cell, syns