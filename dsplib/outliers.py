# Finding the outlier value in the signal
def find_outlier(signal):
    """
    This function finds the outlier value in a given signal.
    
    Parameters:
    signal (list or array-like): The input signal from which to find the outlier.
    
    Returns:
    float: The outlier value in the signal.
    """
    import numpy as np
    
    # Convert the signal to a numpy array for easier manipulation
    signal_array = np.array(signal)
    
    # Calculate the mean and standard deviation of the signal
    mean = np.mean(signal_array)
    std_dev = np.std(signal_array)
    
    # Define a threshold for identifying outliers (e.g., 3 standard deviations from the mean)
    threshold = 3 * std_dev
    
    # Identify outliers
    outliers = signal_array[np.abs(signal_array - mean) > threshold]
    
    # Outliers's coordinates
    outlier_indices = np.where(np.abs(signal_array - mean) > threshold)[0]
    
    
    # Return the first outlier found, or None if no outliers exist
    return outliers[0] if len(outliers) > 0 else None, outlier_indices[0] if len(outlier_indices) > 0 else None