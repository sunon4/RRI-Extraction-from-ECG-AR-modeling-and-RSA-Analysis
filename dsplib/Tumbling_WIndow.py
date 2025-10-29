import numpy as np
import math

def apply_tumbling_window(signal, window_size, agg_func=np.mean):
    """
    Applies a non-overlapping (tumbling) window to a signal.

    This function divides the signal into contiguous, non-overlapping
    chunks of a specified size and applies an aggregation
    function (e.g., mean, sum) to each chunk.
    
    This function *includes* partial windows at the end. For example,
    if the signal has 7 samples and window_size=3, it will process
    [1, 2, 3], [4, 5, 6], and [7] as three separate chunks.

    Parameters:
    ----------
    signal : np.array or list
        The 1D signal to process.
    window_size : int
        The number of samples in each window.
    agg_func : function, optional
        The aggregation function to apply to each window.
        Must be a function that accepts a list/array (e.g., np.mean, 
        np.sum, np.median). Default is np.mean.

    Returns:
    -------
    np.array
        A new, shorter array containing the aggregated values from each window.
    """
    # Ensure signal is a numpy array for consistent slicing
    signal = np.array(signal)
    
    # Calculate the number of chunks, rounding UP to include partial chunks
    num_chunks = math.ceil(len(signal) / window_size)
    
    # Use a list comprehension to perform the operation for each chunk
    chunks = [
        agg_func(signal[i * window_size : (i + 1) * window_size]) 
        for i in range(num_chunks)
    ]
    
    return np.array(chunks)