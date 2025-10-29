# ECG Signal Processing, RRI Extraction and RSA Analysis
# ECG信号处理、RRI提取与RSA分析

[English](./README_EN.md) | [中文](./README_CN.md)

---

## 📖 Choose Your Language / 选择语言

### [🇬🇧 English Documentation](./README_EN.md)
Complete documentation in English including:
- Custom utility functions for ECG signal processing
- RR interval (RRI) extraction methodology
- Respiratory Sinus Arrhythmia (RSA) detection and analysis
- Technical implementation details
- Usage examples and API reference

### [🇨🇳 中文文档](./README_CN.md)
完整的中文文档，包括：
- ECG信号处理的自定义工具函数
- RR间期（RRI）提取方法
- 呼吸性窦性心律不齐（RSA）检测与分析
- 技术实现细节
- 使用示例和API参考

---

## Quick Overview / 快速概览

This project implements ECG signal processing, RR interval extraction, and Respiratory Sinus Arrhythmia (RSA) analysis in Python.

本项目使用Python实现了ECG信号处理、RR间期提取以及呼吸性窦性心律不齐（RSA）分析。

### Key Features / 主要特性
- ✅ ECG signal processing and R-peak detection / ECG信号处理和R峰检测
- ✅ RR Interval (RRI) extraction / RR间期（RRI）提取
- ✅ Heart Rate calculation and smoothing / 心率计算和平滑
- ✅ Time series analysis (ACF/PACF, AR modeling) / 时间序列分析（ACF/PACF、AR建模）
- ✅ Power Spectral Density (PSD) analysis / 功率谱密度（PSD）分析
- ✅ Respiratory Sinus Arrhythmia (RSA) detection / 呼吸性窦性心律不齐（RSA）检测

---

## Project Structure / 项目结构

```
SSPI/
├── dsplib/                    # Custom utility functions for signal processing
│   ├── ECG_to_RRI.py         # ECG to RR interval conversion
│   ├── RRI2HR.py             # RR interval to heart rate conversion
│   ├── outliers.py           # Outlier detection
│   └── Tumbling_Window.py    # Tumbling window aggregation
├── data/                      # ECG data files
│   └── Group_30_2025-01-23-091849_EEG.csv
├── notebook_test/             # Jupyter notebooks for analysis
│   └── index.ipynb
└── README.md
```

---

## Custom Utility Functions (`dsplib/`)

### 1. **`ECG_to_RRI.py`** - ECG to RR Interval Conversion

**Purpose**: Converts raw ECG time series data into RR interval (RRI) time series.

**Key Features**:
- **Bandpass Filtering**: Filters ECG signal (default: 5-20 Hz) to isolate QRS complex
- **R-Peak Detection**: Automatically detects R peaks using amplitude and time thresholds
- **Auto-threshold Detection**: Automatically determines appropriate amplitude threshold (3.4 × standard deviation)
- **Anomaly Detection**: Identifies and removes physiologically implausible RR intervals
- **Signal Inversion Test**: Detects if ECG signal is inverted using skewness analysis
- **Interpolation**: Uses PCHIP (Piecewise Cubic Hermite Interpolating Polynomial) for smooth RRI time series

**Main Function**:
```python
ECG_to_RRI(xECG, fsECG, hpECG=5, lpECG=20, fsRRI=4, 
           ampthresh=0.5e-3, timethresh=0.4, anomalyparam=0.3,
           ampthresh_autodetect=True, interactive=False)
```

**Parameters**:
- `xECG`: ECG time series (microvolt range)
- `fsECG`: ECG sampling frequency (Hz)
- `fsRRI`: Output RRI sampling frequency (default: 4 Hz)
- `ampthresh`: Minimum R-peak amplitude
- `timethresh`: Minimum time between R-peaks (seconds)
- `anomalyparam`: Anomaly detection sensitivity (default: 0.3)

**Returns**: RRI time series, sampling frequency, and time vector

---

### 2. **`RRI2HR.py`** - RR Interval to Heart Rate Conversion

**Purpose**: Converts RR intervals to instantaneous heart rate in beats per minute (BPM).

**Key Features**:
- Supports both seconds and milliseconds input units
- Simple and efficient conversion: HR = 60 / RRI

**Main Function**:
```python
convert_rri_to_hr(rri, unit='s')
```

**Formula**:
- For seconds: `HR (BPM) = 60 / RRI`
- For milliseconds: `HR (BPM) = 60000 / RRI`

---

### 3. **`outliers.py`** - Outlier Detection

**Purpose**: Identifies outlier values in a signal using statistical methods.

**Key Features**:
- Uses mean and standard deviation for outlier detection
- Threshold: 3 standard deviations from the mean
- Returns both outlier values and their indices

**Main Function**:
```python
find_outlier(signal)
```

**Returns**: First outlier value and its index (or None if no outliers detected)

---

### 4. **`Tumbling_Window.py`** - Tumbling Window Aggregation

**Purpose**: Applies non-overlapping (tumbling) window aggregation to smooth signals.

**Key Features**:
- Non-overlapping windowing technique
- Customizable aggregation function (mean, median, sum, etc.)
- Includes partial windows at the end
- Reduces noise and provides smoother signal representation

**Main Function**:
```python
apply_tumbling_window(signal, window_size, agg_func=np.mean)
```

**Example Use Cases**:
- Smoothing heart rate data
- Downsampling signals
- Computing moving statistics

---

## Data Analysis Workflow (`notebook_test/index.ipynb`)

### 1. **Data Loading and Preprocessing**

- Loaded ECG data from CSV file (`Group_30_2025-01-23-091849_EEG.csv`)
- Extracted ECG signal from CH1 column
- Visualized raw ECG signal (sampling frequency: 500 Hz)

### 2. **Signal Segmentation**

Segmented ECG data into three experimental trials:
- **Trail 1** (samples 50,000-100,000): Unconstrained breathing (natural control)
- **Trail 2** (samples 175,000-225,000): Fast breathing (50 breaths/min)
- **Trail 3** (samples 300,000-350,000): Slow breathing (15 breaths/min)

### 3. **RR Interval Extraction**

- Applied `ECG_to_RRI()` function to each trial
- Detected R-peaks using automatic amplitude threshold
- Removed anomalies in RR intervals
- Generated regularly sampled RRI time series at 4 Hz

### 4. **Heart Rate Calculation and Smoothing**

- Converted RRI to instantaneous heart rate using `convert_rri_to_hr()`
- Applied tumbling window smoothing (window size: 10 samples)
- Tested weighted smoothing (weight factor: 0.6)
- Visualized smoothed heart rate for all three trials

### 5. **Probability Density Estimation**

- Used **Kernel Density Estimation (KDE)** to model heart rate distribution
- Compared distributions between:
  - Raw heart rate
  - Smoothed heart rate
  - Weighted smoothed heart rate
- **Finding**: Weighting reduces density magnitude proportionally (e.g., 100 → 60 BPM with 0.6 weight)

### 6. **Time Series Analysis - ACF and PACF**

**Autocorrelation Function (ACF)**:
- Computed ACF for RRI data (up to 200 lags)
- Generated confidence intervals (95% confidence level)
- **Observation**: Gradual correlation decay suggests **AR (Autoregressive) process** rather than MA (Moving Average)

**Partial Autocorrelation Function (PACF)**:
- Computed PACF to determine AR model order
- **Finding**: PACF magnitude approaches 0 after lag 2-4, confirming AR process
- Suggested AR model order: **2 to 4** depending on trial

### 7. **Model Order Selection**

Implemented information criteria for optimal AR model selection:

**Criteria Used**:
- **AIC** (Akaike Information Criterion): `AIC = log(E_p) + 2p/N`
- **AICc** (Corrected AIC for small samples): `AICc = AIC + 2p(p+1)/(N-p-1)`
- **BIC/MDL** (Bayesian IC / Minimum Description Length): `BIC = log(E_p) + (p·log(N))/N`

**Method**:
- Tested AR models with orders 1-10
- Calculated AIC, AICc, and BIC for each order
- Selected model with minimum criterion value

**Results**:
- AIC and AICc typically selected slightly higher orders
- BIC/MDL selected simpler models (stronger complexity penalty)
- Optimal order varied by trial and criterion

### 8. **Power Spectral Density (PSD) Analysis**

**Respiratory Sinus Arrhythmia (RSA) Detection**:

RSA refers to the natural modulation of heart rate by breathing:
- Heart rate **increases** during inspiration (breathing in)
- Heart rate **decreases** during expiration (breathing out)

**PSD Estimation Methods**:
1. **Standard Periodogram**: Direct FFT-based PSD estimation
2. **Welch's Method (50s window)**: Averaged periodogram with 50% overlap
3. **Welch's Method (150s window)**: Longer window for smoother estimate

**Key Findings**:
- **Trail 1** (natural breathing): Broad frequency distribution
- **Trail 2** (50 breaths/min = 0.83 Hz): Peak at ~0.4 Hz (harmonics visible)
- **Trail 3** (15 breaths/min = 0.25 Hz): Peak at ~0.13 Hz

**Interpretation**:
- Faster breathing → higher frequency components in heart rate variability
- Slower breathing → lower frequency components
- PSD peaks correspond to breathing rate, confirming RSA phenomenon

---

## Key Concepts Explained

### Respiratory Sinus Arrhythmia (RSA)
RSA is the natural variation in heart rate that occurs during breathing. It's a healthy sign of cardiovascular function:
- **Physiological mechanism**: Vagal nerve activity modulates heart rate
- **Clinical significance**: Stronger RSA indicates better cardiovascular health
- **Measurement**: Detected through spectral analysis of RRI/HR data

### Information Criteria Trade-offs
- **AIC**: Balances fit and complexity, may favor slightly complex models
- **AICc**: Better for small samples, stronger penalty prevents overfitting
- **BIC**: Prefers simpler models, especially with large datasets

### Tumbling vs. Sliding Windows
- **Tumbling**: Non-overlapping windows, reduces data size significantly
- **Sliding**: Overlapping windows, preserves temporal resolution
- **Use case**: Tumbling windows are efficient for smoothing and downsampling

---

## Requirements

```python
numpy
scipy
matplotlib
pandas
seaborn
statsmodels
```

## Installation

```bash
pip install numpy scipy matplotlib pandas seaborn statsmodels
```

## Usage Example

```python
# Import custom utilities
from dsplib.ECG_to_RRI import ECG_to_RRI
from dsplib.RRI2HR import convert_rri_to_hr
from dsplib.Tumbling_Window import apply_tumbling_window

# Load ECG data
import pandas as pd
ecg_data = pd.read_csv('data/Group_30_2025-01-23-091849_EEG.csv')
ecg_signal = ecg_data['CH1'].values

# Extract RR intervals
rri, fs_rri, time_vector = ECG_to_RRI(ecg_signal, fs_ecg=500)

# Convert to heart rate
hr = convert_rri_to_hr(rri, unit='s')

# Smooth heart rate
hr_smooth = apply_tumbling_window(hr, window_size=10, agg_func=np.mean)
```

---

## Technical Details

### Signal Processing Pipeline
1. **Preprocessing**: Bandpass filtering (5-20 Hz)
2. **Peak Detection**: Amplitude + time threshold
3. **Anomaly Removal**: Median-based outlier detection
4. **Interpolation**: PCHIP for regular sampling
5. **Analysis**: Time-domain and frequency-domain metrics

### Frequency Bands of Interest
- **VLF** (Very Low Frequency): 0.003-0.04 Hz
- **LF** (Low Frequency): 0.04-0.15 Hz
- **HF** (High Frequency): 0.15-0.4 Hz (respiratory influence)

---

## References

- Original MATLAB code by David Looney (daveloon@gmail.com)
- Python conversion: October 2025
- Methodology based on standard HRV analysis guidelines

---

## Author

Signal Processing Project - October 2025

## License

Educational project for signal processing and physiological data analysis.
