"""
ECG_to_RRI.py
Converted from MATLAB code by David Looney (daveloon@gmail.com)
Python conversion date: October 2025

Converts ECG time series input to RR interval time series.

Steps:
1. The ECG is bandpass filtered (suggested range 5 - 20 Hz)
2. The R peaks are estimated using amplitude and time thresholds
3. User reviews detected peaks and can adjust parameters
4. Anomalies are detected and user can manually review/correct them
5. RR intervals are sampled at regular intervals to generate RRI
6. Final RRI is plotted with anomalies highlighted

Author: Converted to Python
"""

import numpy as np
from scipy import signal, interpolate, stats
import matplotlib.pyplot as plt
import warnings


def ECG_to_RRI(xECG, fsECG, hpECG=5, lpECG=20, fsRRI=4, ampthresh=0.5e-3, 
               timethresh=0.4, anomalyparam=0.3, ampthresh_autodetect=True,
               interactive=False):
    """
    Convert ECG time series to RR interval time series.
    
    Parameters
    ----------
    xECG : array-like
        ECG time series. Expected voltage range is microvolt.
        At least 10 s of ECG is required.
    fsECG : float
        Sampling frequency of the ECG (must be >= 32 Hz, recommended >= 120 Hz).
    hpECG : float, optional
        High pass ECG filter cutoff (in Hz). Default is 5.
    lpECG : float, optional
        Low pass ECG filter cutoff (in Hz). Default is 20.
    fsRRI : float, optional
        Sampling frequency of the RRI. Default is 4.
    ampthresh : float, optional
        Minimum R peak amplitude. Default is 0.5e-3.
    timethresh : float, optional
        Minimum time distance between R peaks (in s). Default is 0.4.
    anomalyparam : float, optional
        Controls sensitivity of anomaly detection. Larger = less sensitive.
        Default is 0.3.
    ampthresh_autodetect : bool, optional
        If True, automatically detect appropriate amplitude threshold.
        Default is True.
    interactive : bool, optional
        If True, enables interactive parameter adjustment and anomaly review.
        Default is False (non-interactive mode for automated processing).
    
    Returns
    -------
    xRRI : ndarray
        RR interval time series, sampled at regular intervals.
    fsRRI : float
        Sampling frequency of the RRI.
    TQ : ndarray
        Time vector for the RRI.
    
    Raises
    ------
    ValueError
        If input parameters are invalid or ECG data is insufficient.
    """
    
    # Validate inputs
    xECG, fsECG = _validate_inputs(xECG, fsECG, hpECG, lpECG, fsRRI, 
                                    ampthresh, timethresh, anomalyparam,
                                    ampthresh_autodetect)
    
    # Perform inversion test
    _inversion_test(xECG, fsECG)
    
    # Generate filter coefficients and filter ECG
    sos = signal.butter(4, [hpECG, lpECG], btype='bandpass', 
                        fs=fsECG, output='sos')
    # signal.butter syntax(order of filter, critical frequencies, filtertype, fs, output format)
    # sos is second-order sections representation of the filter,
    # because higher order filter can be stack of second-order filters.
    # returns the filter coefficients.

    yECG = signal.sosfiltfilt(sos, xECG)
    # sosfiltfilt applies the filter forward and backward to avoid phase distortion.
    # look up  zero phase filter for more info if you like.
    
    
    # Auto-detect amplitude threshold if requested
    if ampthresh_autodetect:
        ampthresh = 3.4 * np.std(yECG)
        print(f"Auto-detected amplitude threshold: {ampthresh:.6e}")
    
    # Calculate RRI
    TQ, xRRI = _get_RRI(yECG, fsECG, fsRRI, ampthresh, timethresh, 
                        anomalyparam, interactive)
    
    return xRRI, fsRRI, TQ


def _validate_inputs(xECG, fsECG, hpECG, lpECG, fsRRI, ampthresh, 
                     timethresh, anomalyparam, ampthresh_autodetect):
    """Validate all input parameters."""
    
    # Convert to numpy array
    xECG = np.asarray(xECG)
    
    if xECG.ndim != 1:
        raise ValueError("'xECG' must be a 1D array/vector.")
    
    if not np.isscalar(fsECG):
        raise ValueError("'fsECG' must be a scalar.")
    
    if fsECG < 32:
        raise ValueError("ECG sampling frequency is too low (<32 Hz).")
    
    if fsECG < 120:
        warnings.warn("ECG sampling frequency is below recommended value (<120 Hz).")
    
    if np.ceil(len(xECG) / fsECG) < 10:
        raise ValueError("At least 10 s of ECG are required to calculate RRI.")
    
    # Validate other parameters
    if not np.isscalar(hpECG):
        raise ValueError("'hpECG' must be a scalar.")
    if not np.isscalar(lpECG):
        raise ValueError("'lpECG' must be a scalar.")
    if not np.isscalar(fsRRI):
        raise ValueError("'fsRRI' must be a scalar.")
    if not np.isscalar(ampthresh):
        raise ValueError("'ampthresh' must be a scalar.")
    if not np.isscalar(timethresh):
        raise ValueError("'timethresh' must be a scalar.")
    if not np.isscalar(anomalyparam):
        raise ValueError("'anomalyparam' must be a scalar.")
    
    return xECG, fsECG


def _inversion_test(x, fs):
    """
    Test if ECG signal may be inverted.
    
    The code filters the signal to isolate the QRS complex and then checks its asymmetry.
    If the skew is negative,
    it assumes the R-waves are pointing down (having negative values), 
    and the signal is inverted.
    """
    
    # Generate highpass filter
    sos = signal.butter(4, 1, btype='high', fs=fs, output='sos')
    y = signal.sosfiltfilt(sos, x)
    
    if stats.skew(y) < 0:
        warnings.warn("The ECG may be inverted.")


def _ECG_peak_detection(x_ECG, T_ECG, fs, MINPEAKHEIGHT, MINPEAKDISTANCE):
    """
    Detect R peaks in ECG signal.
    
    Parameters
    ----------
    x_ECG : ndarray
        Filtered ECG signal.
    T_ECG : ndarray
        Time vector for ECG.
    fs : float
        Sampling frequency.
    MINPEAKHEIGHT : float
        Minimum peak height.
    MINPEAKDISTANCE : float
        Minimum distance between peaks (in seconds).
    
    Returns
    -------
    y_peak : ndarray
        Peak amplitudes.
    T_peak : ndarray
        Peak times (in seconds).
    """
    
    MINPEAKDISTANCE_samples = int(np.ceil(MINPEAKDISTANCE * fs))
    
    # Find peaks
    peak_indices, properties = signal.find_peaks(
        x_ECG, 
        height=MINPEAKHEIGHT,
        distance=MINPEAKDISTANCE_samples
    )
    
    if len(peak_indices) == 0:
        warnings.warn("No peaks were identified. Adjust the parameters.")
        return np.array([]), np.array([])
    
    y_peak = x_ECG[peak_indices]
    T_peak = peak_indices / fs
    
    # Calculate and check heart rate
    number_seconds = np.ceil(len(x_ECG) / fs)
    num_peaks = len(y_peak)
    bpm = int(np.ceil(60 * num_peaks / number_seconds))
    
    if bpm < 20:
        warnings.warn("A small number of peaks were identified. "
                     "Recommend adjusting the parameters.")
    
    if bpm > 300:
        warnings.warn("A large number of peaks were identified. "
                     "Recommend adjusting the parameters.")
    
    print(f"Detected {num_peaks} peaks, estimated heart rate: {bpm} BPM")
    
    # Plot results
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
    
    ax1.plot(T_ECG, x_ECG, 'k', label='Filtered ECG')
    ax1.plot(T_peak, y_peak, 'r.', markersize=10, label='Estimated R peaks')
    ax1.axhline(y=MINPEAKHEIGHT, color='b', linestyle='--', 
                linewidth=2, label='ampthresh')
    ax1.set_ylabel('ECG', fontsize=14)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    if len(T_peak) > 1:
        ax2.plot(T_peak[1:], np.diff(T_peak), 'k')
        ax2.set_ylabel('Difference between R peaks (s)', fontsize=14)
        ax2.set_xlabel('Time (s)', fontsize=14)
        ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return y_peak, T_peak


def _get_RRI(ECG, ECG_fs, RRI_fs, ampthresh, timethresh, anomalyparam, 
             interactive=False):
    """
    Calculate RR intervals from filtered ECG.
    
    Parameters
    ----------
    ECG : ndarray
        Filtered ECG signal.
    ECG_fs : float
        ECG sampling frequency.
    RRI_fs : float
        RRI sampling frequency.
    ampthresh : float
        Amplitude threshold for peak detection.
    timethresh : float
        Time threshold between peaks.
    anomalyparam : float
        Anomaly detection parameter.
    interactive : bool
        Enable interactive parameter adjustment.
    
    Returns
    -------
    TQ : ndarray
        Time vector for RRI.
    RR : ndarray
        RR interval time series.
    """
    
    T = np.arange(len(ECG)) / ECG_fs
    T_end = T[-1]
    TQ = np.arange(0, T_end, 1/RRI_fs)
    
    SATISFIED_WITH_PARAMETERS = False
    ANOMALIES_DETECTED = False
    
    while not SATISFIED_WITH_PARAMETERS:
        # Find peaks in ECG data
        y_peak, T_peak = _ECG_peak_detection(ECG, T, ECG_fs, ampthresh, timethresh)
        
        if len(T_peak) == 0:
            raise ValueError("No peaks detected. Cannot calculate RRI.")
        
        if interactive:
            user_input = input("Change parameters (Y/N)? ").upper()
            
            if user_input == 'Y':
                param_choice = input("Which parameter (ampthresh/timethresh/sign)? ").lower()
                
                if param_choice == 'ampthresh':
                    ampthresh = float(input("Enter ampthresh: "))
                elif param_choice == 'timethresh':
                    timethresh = float(input("Enter timethresh: "))
                elif param_choice == 'sign':
                    ECG = ECG * -1
                    print("Sign of ECG has been changed.")
                else:
                    print("Input not recognized.")
            elif user_input == 'N':
                SATISFIED_WITH_PARAMETERS = True
            else:
                print("Input not recognized.")
        else:
            SATISFIED_WITH_PARAMETERS = True
    
    # Calculate RR intervals
    RR_unfiltered = np.diff(T_peak)
    
    NN = 30
    RR_filtered = [RR_unfiltered[0]]
    T_peak_filtered = [T_peak[0]]
    
    # Anomaly detection and correction
    for n in range(1, len(RR_unfiltered)):
        Count = len(RR_filtered)
        start_idx = max(0, Count - NN)
        RR_median = np.median(RR_filtered[start_idx:Count])
        
        upper_bound = (1 + anomalyparam) * RR_median
        lower_bound = max((1 - anomalyparam), 0) * RR_median
        
        if RR_unfiltered[n] > upper_bound or RR_unfiltered[n] < lower_bound:
            ANOMALIES_DETECTED = True
            
            if interactive:
                USER_SATISFACTION = False
                while not USER_SATISFACTION:
                    user_str = input(
                        f"Possible anomaly detected on or after time {T_peak[n]:.2f}, "
                        f"remove (Y/N)? "
                    ).upper()
                    
                    if user_str == 'Y':
                        print("Anomaly corrected.")
                        USER_SATISFACTION = True
                    elif user_str == 'N':
                        print("No change made.")
                        RR_filtered.append(RR_unfiltered[n])
                        T_peak_filtered.append(T_peak[n])
                        USER_SATISFACTION = True
                    else:
                        print("Input not recognized.")
            else:
                # In non-interactive mode, automatically remove anomalies
                print(f"Anomaly detected and removed at time {T_peak[n]:.2f}")
        else:
            RR_filtered.append(RR_unfiltered[n])
            T_peak_filtered.append(T_peak[n])
    
    # Interpolate RR intervals to regular sampling
    RR_filtered = np.array(RR_filtered)
    T_peak_filtered = np.array(T_peak_filtered)
    
    # Use PCHIP interpolation (similar to MATLAB's PCHIP)
    interpolator = interpolate.PchipInterpolator(T_peak_filtered, RR_filtered)
    RR = interpolator(TQ)
    
    # Interpolate unfiltered for comparison
    if len(T_peak) > 1:
        interpolator_unfiltered = interpolate.PchipInterpolator(
            T_peak[:-1], RR_unfiltered
        )
        RR_unfiltered_ts = interpolator_unfiltered(TQ)
    else:
        RR_unfiltered_ts = RR
    
    # Plot results
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if ANOMALIES_DETECTED:
        ax.plot(TQ, RR_unfiltered_ts, 'b-', label='RRI with anomalies', alpha=0.6)
        ax.plot(TQ, RR, 'r--', linewidth=2, label='Output RRI with anomalies removed')
        ax.legend(fontsize=12)
        print(f"Anomalies detected and processed.")
    else:
        print("No anomalies detected.")
        ax.plot(TQ, RR, 'r-', linewidth=2, label='RRI')
        ax.legend(fontsize=12)
    
    ax.set_xlabel('Time (s)', fontsize=14)
    ax.set_ylabel('RR interval (s)', fontsize=14)
    ax.set_title('RR Interval Time Series', fontsize=16)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
    
    return TQ, RR
