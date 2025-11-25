# create_dataset_summaries.py

import os
import pickle
import glob
import logging

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

DATASET_ROOT = "general_dataset"

def create_summary(set_name):
    """
    Creates the top-level summary.pkl for a given data set (e.g., 'train' or 'test').
    """
    set_path = os.path.join(DATASET_ROOT, set_name)
    logging.info(f"Processing set: '{set_path}'")
    
    # Find all simulation subdirectories, sorted to ensure consistency
    sim_folders = sorted(glob.glob(os.path.join(set_path, 'simulation_*')))
    
    if not sim_folders:
        logging.warning(f"No simulation folders found in {set_path}. Skipping summary creation.")
        return

    # --- Create the required summary data ---
    summary_data = {}
    
    # 1. Add 'count_simulations'
    summary_data['count_simulations'] = len(sim_folders)
    
    # 2. Add 'args' by loading it from the first simulation's summary
    #    The training script needs this for parameters like initialization duration.
    try:
        first_sim_summary_path = os.path.join(sim_folders[0], 'summary.pkl')
        with open(first_sim_summary_path, 'rb') as f:
            first_sim_summary = pickle.load(f)
        
        if 'args' in first_sim_summary:
            summary_data['args'] = first_sim_summary['args']
            logging.info(f"  -> Successfully copied 'args' from {first_sim_summary_path}")
        else:
            logging.error(f"  -> CRITICAL: 'args' key not found in {first_sim_summary_path}. Training will fail.")
            return # Stop if this essential key is missing
    except Exception as e:
        logging.error(f"  -> CRITICAL: Could not load summary from {sim_folders[0]}: {e}")
        return

    # 3. (Optional but recommended) Add firing rate information
    firing_rate_info = {'by_index': {}}
    for i, folder in enumerate(sim_folders):
        sim_index = int(os.path.basename(folder).split('_')[1])
        try:
            with open(os.path.join(folder, 'summary.pkl'), 'rb') as f:
                sim_summary = pickle.load(f)
            firing_rate_info['by_index'][sim_index] = sim_summary.get('output_firing_rate_after_initialization', 0)
        except Exception:
            firing_rate_info['by_index'][sim_index] = 0 # Default to 0 if summary is missing/corrupt
            
    summary_data['firing_rate_information'] = firing_rate_info
    logging.info("  -> Added firing rate information.")

    # --- Save the final summary file ---
    summary_path = os.path.join(set_path, 'summary.pkl')
    with open(summary_path, 'wb') as f:
        pickle.dump(summary_data, f)
        
    logging.info(f"Successfully created summary for '{set_name}' set at: {summary_path}")
    logging.info(f"   Summary contains {summary_data['count_simulations']} simulations.")


if __name__ == '__main__':
    create_summary('train')
    create_summary('test')
    print("\nAll dataset summaries have been created.")