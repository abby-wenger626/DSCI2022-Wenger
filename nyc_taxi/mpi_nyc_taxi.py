from mpi4py import MPI
import pandas as pd
import numpy as np

# Initialize MPI
comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

# Ensure we have exactly 12 ranks to process the 12 months
if size != 12:
    if rank == 0:
        print("Error: This program requires exactly 12 ranks to process 12 months.")
        MPI.Finalize()
        exit()
        
# Map each rank to a specific month in 2023
months = [
    "2023-01", "2023-02", "2023-03", "2023-04",
    "2023-05", "2023-06", "2023-07", "2023-08",
    "2023-09", "2023-10", "2023-11", "2023-12"
]

# Define the file path for each rank (month)
file_path = \
    f'/reference/ptolemy/class/dsci2022/mpi/data/yellow_tripdata_{months[rank]}.parquet'


def process_chunk(df):
    # Calculate average trip duration and distance
    df['trip_duration'] = pd.to_datetime(df['tpep_dropoff_datetime']) - \
        pd.to_datetime(df['tpep_pickup_datetime'])
    df['trip_duration'] = df['trip_duration'].dt.total_seconds() / 60.0 # Convert to minutes
    
    avg_duration = df['trip_duration'].mean()
    avg_distance = df['trip_distance'].mean()
    
    return avg_duration, avg_distance
    
    
def read_and_process_data(rank, file_path):
    try:
        df = pd.read_parquet(file_path)
    except FileNotFoundError:
        print(f"File not found: {file_path} on rank {rank}")
        return None, None
    except Exception as e:
        print(f"Error on rank {rank}: {e}")
        return None, None
        
        
    # Process the entire month's data
    avg_duration, avg_distance = process_chunk(df)
    
    # Show local results for each rank
    print(f"Rank {rank} - Processed {months[rank]} - Avg Duration: {avg_duration:.2f} ", end='')
    print(f"min, Avg Distance: {avg_distance:.2f} miles")
    
    return avg_duration, avg_distance


# Each process reads and processes its month's data 
local_results = read_and_process_data(rank, file_path) 

# Use point-to-point communication (message passing) to send results to rank 0 
if rank != 0: 
    # Send the results from each process to rank 0 
    print(f"Rank {rank} sending results to Rank 0.") 
    comm.send(local_results, dest=0, tag=rank)
else: 
    # Rank 0 receives results from all other ranks 
    all_results = [local_results] # Include rank 0's own results 
    
    cumulative_duration = local_results[0] 
    cumulative_distance = local_results[1] 
    print(f"Rank 0 - Initial Cumulative Avg Duration: {cumulative_duration:.2f}, Cumulative Avg Distance: {cumulative_distance:.2f}") 
    
    for i in range(1, size): 
        data = comm.recv(source=i, tag=i) 
        print(f"Rank 0 received results from Rank {i}: {data}") 
        
        # Incrementally update the cumulative averages 
        all_results.append(data) 
        cumulative_duration = np.mean([result[0] for result in all_results]) 
        cumulative_distance = np.mean([result[1] for result in all_results])
        
        print(f"Rank 0 - Updated Cumulative Avg Duration: {cumulative_duration:.2f}, Cumulative Avg Distance: {cumulative_distance:.2f}") 
    
    # Final output 
    print(f"\nFinal Overall Average Trip Duration: {cumulative_duration:.2f} minutes") 
    print(f"Final Overall Average Trip Distance: {cumulative_distance:.2f} miles")
    
