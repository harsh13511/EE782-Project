# export_distances.py (Corrected)

from neuron import h
import numpy as np

# We do NOT load mechanisms here, because we know projfull.hoc will do it.
# nrn.load_mechanisms('.') # DELETE OR COMMENT OUT THIS LINE

# Load the HOC file. It will load the morphology AND the mechanisms.
h.load_file('projfull.hoc')
print("HOC file loaded.")

# The rest of the script is the same...

# Calculate distances for apical dendrites
apical_distances = []
for sec in h.apical_list:
    for seg in sec:
        apical_distances.append(h.distance(seg))

# Calculate distances for basal dendrites
basal_distances = []
for sec in h.basal_list:
    for seg in sec:
        basal_distances.append(h.distance(seg))

# Calculate distances for the apical trunk
trunk_distances = []
for sec in h.apical_trunk_list:
    for seg in sec:
        trunk_distances.append(h.distance(seg))

np.savetxt('apical_distances.txt', np.array(apical_distances))
np.savetxt('basal_distances.txt', np.array(basal_distances))
np.savetxt('trunk_distances.txt', np.array(trunk_distances))

print("Distance files saved successfully.")