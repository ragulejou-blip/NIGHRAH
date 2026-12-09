import sys
import os
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(os.path.abspath('src'))

import simulation
import signal_processing

def generate_sample_dataset(n=20):
    data = []
    print(f"Generating {n} samples...")
    for i in range(n // 2):
        # Normal
        sig = simulation.generate_track_audio('normal')
        feats = signal_processing.extract_features(sig)
        feats['CONDITION'] = 'NORMAL'
        data.append(feats)
        
        # Defective
        sig = simulation.generate_track_audio('defective')
        feats = signal_processing.extract_features(sig)
        feats['CONDITION'] = 'DEFECTIVE'
        data.append(feats)
        
    df = pd.DataFrame(data)
    # Reorder columns
    cols = ['CONDITION', 'peak_freq', 'spectral_energy', 'rms', 'kurtosis', 'spectral_centroid']
    df = df[cols]
    return df

if __name__ == "__main__":
    df = generate_sample_dataset(10)
    print("\nSAMPLE_DATASET_EXCERPT:")
    print(df.to_string(index=False))
    
    # Calculate stats
    print("\nFEATURE_STATISTICS_BY_CONDITION:")
    stats = df.groupby('CONDITION').mean()
    print(stats.to_string())
