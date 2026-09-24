#!/bin/bash
#SBATCH --job-name=mpi_nyc_taxi
#SBATCH --output=mpi.out
#SBATCH --error=mpi.err
#SBATCH --ntasks=12  # Number of MPI processes
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=10G
#SBATCH --account=class-dsci2022

# Load Miniconda
module load miniconda3
# Load Open MPI
module load openmpi

# Source Conda environment
source activate mpi_env

# Display SLURM job information
echo "Running on $(hostname)"
echo "SLURM Job ID: $SLURM_JOB_ID"
echo "SLURM Node List: $SLURM_NODELIST"
echo "SLURM CPUS on Node: $SLURM_CPUS_ON_NODE"

# Use mpirun instead of srun to launch the MPI program
mpirun -np 12 python mpi_nyc_taxi.py
