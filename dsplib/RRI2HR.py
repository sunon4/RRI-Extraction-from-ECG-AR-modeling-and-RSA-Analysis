import numpy as np

def convert_rri_to_hr(rri, unit='s'):
    """
    Converts a list of R-R intervals to an instantaneous heart rate.

    Parameters:
    ----------
    rri : np.array or list
        The list of R-R intervals.
    unit : str, optional
        The unit of the input RRI ('s' for seconds, 'ms' for milliseconds).
        Default is 's'.

    Returns:
    -------
    np.array
        An array of instantaneous heart rate (BPM).
    """
    if unit == 'ms':
        return 60000 / np.array(rri)
    elif unit == 's':
        return 60 / np.array(rri)
    else:
        # It's good practice to tell the user they made a mistake
        raise ValueError("Unit must be 's' or 'ms'")