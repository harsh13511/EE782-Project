
import os
import subprocess
import numpy as np
import time

DATASET_ROOT = "general_dataset" 


NUM_TRAIN_SIMULATIONS = 300
NUM_TEST_SIMULATIONS = 50


def generate_set(set_name, num_sims, start_index=0):
    """Generates a set of simulations (e.g., 'train' or 'test')."""
    
    print(f"\n--- Generating {set_name} set with {num_sims} simulations ---")
    
    output_dir = os.path.join(DATASET_ROOT, set_name)
    
    for i in range(num_sims):
        sim_index = i + start_index
        sim_folder = os.path.join(output_dir, f"simulation_{sim_index}")
        
        print(f"\n[{time.ctime()}] Running simulation {i+1}/{num_sims} -> {sim_folder}")
        

        exc_rate_max = np.random.uniform(0.05, 0.2)
  
        inh_rate_max = 4 * exc_rate_max * np.random.uniform(0.8, 1.2)
        

        command = [
            "python", "my_simulate_neuron.py",
            "--simulation_folder", sim_folder,
            "--simulation_duration_in_seconds", "3",
            "--count_exc_spikes_per_synapse_per_100ms_range", "0.0", f"{exc_rate_max:.4f}",
            "--count_inh_spikes_per_synapse_per_100ms_range", f"{inh_rate_max:.4f}", f"{inh_rate_max:.4f}",
            "--save_plots", "False" # IMPORTANT: Turn off plotting to speed up generation
        ]

        try:
            
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                
                print(line, end='')
            process.wait()
            if process.returncode != 0:
                print(f"!!! ERROR running simulation {i+1}. Return code: {process.returncode}")
                
                break
            else:
                print(f"Successfully finished simulation {i+1}")

        except Exception as e:
            print(f"!!! FATAL ERROR launching subprocess for simulation {i+1}: {e}")
            break


if __name__ == '__main__':
    # Generate the training set
    generate_set("train", NUM_TRAIN_SIMULATIONS)
    
    # Generate the test set
    generate_set("test", NUM_TEST_SIMULATIONS)
    
    print(f"\n--- [{time.ctime()}] Dataset Generation Complete! ---")