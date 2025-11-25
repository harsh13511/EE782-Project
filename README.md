# EE782-Project
GLM vs GRU vs TCN on cortical neuron computational depth

# Benchmarking Computational Depth of Cortical Neurons

## Overview
This project benchmarks diverse machine learning architectures (GLM, GRU, TCN) to approximate the input-output function of a Layer 5 Pyramidal Cortical Neuron (L5PC).

## Architectures
- **GLM:** Generalized Linear Model (Baseline, shallow)
- **GRU:** Gated Recurrent Unit (Deep, dynamical)
- **TCN:** Temporal Convolutional Network (Reference)

## Results
Preliminary results show that while GLMs capture the mean membrane potential, deep recurrent architectures (GRUs) are required to capture high-frequency spike timing and sub-threshold fluctuations.

## Usage
The main training logic is in `Training_Notebook.ipynb`.
