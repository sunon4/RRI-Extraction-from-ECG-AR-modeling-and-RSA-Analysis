That's a great follow-up question. Your intuition about the PACF is correct, but let's formalize it. The calculation for ACF is actually more direct, and the PACF calculation is the more complex one.

Here is the direct breakdown of how they are calculated.

---

## 1. How ACF is Calculated (The Simple Way)

The ACF is just a direct application of the standard correlation formula you already know, $\text{Corr}(X, Y)$, but it's applied to the time series and a shifted version of itself.

### The Math

Let's say you have $n$ data points: $Y_1, Y_2, ..., Y_n$.
The sample ACF at lag $k$, which we call $\hat{\rho}_k$, is calculated as:

$$
\hat{\rho}_k = \frac{\sum_{t=k+1}^{n} (Y_t - \bar{Y})(Y_{t-k} - \bar{Y})}{\sum_{t=1}^{n} (Y_t - \bar{Y})^2}
$$

Let's break this formula down:

1.  **$\bar{Y}$**: This is just the mean (average) of all your data points.
2.  **$\sum_{t=1}^{n} (Y_t - \bar{Y})^2$ (The Denominator)**: This is the **Variance** of the series (multiplied by $n-1$). It's a measure of the total "energy" or spread of the data. **This denominator is the same for all lags.**
3.  **$\sum_{t=k+1}^{n} (Y_t - \bar{Y})(Y_{t-k} - \bar{Y})$ (The Numerator)**: This is the **Autocovariance** at lag $k$. It measures how the series co-varies with itself at that lag.

### The Code Logic

This is what the code is doing step-by-step to find $ACF(2)$:

```python
# Let's say we have our data:
y = [10, 12, 11, 13, 14, 12]

# 1. Calculate the mean of the whole series
y_mean = np.mean(y)  # This is 12.0

# 2. Calculate the total variance (the denominator)
# (y[t] - y_mean)^2 for all t
deviations_sq = [(y_i - y_mean)**2 for y_i in y]
# [ (10-12)^2, (12-12)^2, (11-12)^2, (13-12)^2, (14-12)^2, (12-12)^2 ]
# [ 4, 0, 1, 1, 4, 0 ]
denominator = np.sum(deviations_sq) # 4 + 0 + 1 + 1 + 4 + 0 = 10

# 3. Calculate the autocovariance at lag k=2 (the numerator)
# We need pairs of (Y_t, Y_{t-2})
# t=3: (Y_3, Y_1) -> (11, 10)
# t=4: (Y_4, Y_2) -> (13, 12)
# t=5: (Y_5, Y_3) -> (14, 11)
# t=6: (Y_6, Y_4) -> (12, 13)
y_t = y[2:]       # [11, 13, 14, 12]
y_t_minus_2 = y[:-2]  # [10, 12, 11, 13]

# (Y_t - y_mean) * (Y_{t-k} - y_mean)
numerator_parts = [
    (11 - 12) * (10 - 12),  # (-1) * (-2) = 2
    (13 - 12) * (12 - 12),  # ( 1) * ( 0) = 0
    (14 - 12) * (11 - 12),  # ( 2) * (-1) = -2
    (12 - 12) * (13 - 12)   # ( 0) * ( 1) = 0
]
numerator = np.sum(numerator_parts) # 2 + 0 - 2 + 0 = 0

# 4. Calculate the final ACF(2)
# acf_2 = numerator / denominator
acf_2 = 0 / 10  # This is 0.0

# The statsmodels.tsa.stattools.acf(y) function
# just repeats this process in a loop for k=1, 2, 3, ...
```
So, to answer your question: **No, ACF is not calculated using an AR model.** It is calculated *directly* using the correlation formula.

---

## 2. How PACF is Calculated (The "Smart" Way)

Your intuition is exactly right. The PACF is calculated by fitting a series of AR models and grabbing the *last* coefficient each time.

This method is commonly called the **Ordinary Least Squares (OLS) method** for estimating PACF.

### The Math / Algorithm

To find the PACF plot for lags 1 to $p$:
* **Step 1: Find $PACF(1)$**
    1.  Fit the model: $Y_t = \boldsymbol{\phi_{11}} Y_{t-1} + \epsilon_t$
    2.  The result is: $PACF(1) = \hat{\phi}_{11}$ (the estimated coefficient)

* **Step 2: Find $PACF(2)$**
    1.  Fit the model: $Y_t = \phi_{21} Y_{t-1} + \boldsymbol{\phi_{22}} Y_{t-2} + \epsilon_t$
    2.  The result is: $PACF(2) = \hat{\boldsymbol{\phi}}_{22}$ (the coefficient for the *newest* lag)

* **Step 3: Find $PACF(3)$**
    1.  Fit the model: $Y_t = \phi_{31} Y_{t-1} + \phi_{32} Y_{t-2} + \boldsymbol{\phi_{33}} Y_{t-3} + \epsilon_t$
    2.  The result is: $PACF(3) = \hat{\boldsymbol{\phi}}_{33}$ (the coefficient for the *newest* lag)

* ...and so on up to **Step p**.

This is *literally* the algorithm that `statsmodels.tsa.stattools.pacf(y, method='ols')` runs.

### A More Efficient Way: Yule-Walker Equations

Running $p$ separate regressions is computationally slow. In practice, most software uses a more clever algorithm.

It turns out that all these coefficients are mathematically linked through the **ACF values** (which we already calculated). This relationship is defined by the **Yule-Walker Equations**.

The system of equations looks like this (using $\rho_k$ for the *true* ACF):

* **For $PACF(1)$:**
    $\rho_1 = \phi_{11}$
    (So $PACF(1)$ is just $ACF(1)$)

* **For $PACF(2)$:**
    We solve this system for $\phi_{22}$:
    $\rho_1 = \phi_{21} \cdot 1 + \phi_{22} \cdot \rho_1$
    $\rho_2 = \phi_{21} \cdot \rho_1 + \phi_{22} \cdot 1$
    Solving this gives: $PACF(2) = \phi_{22} = \frac{\rho_2 - \rho_1^2}{1 - \rho_1^2}$

* **For $PACF(3)$:**
    We solve this 3x3 system for $\phi_{33}$:
    $\rho_1 = \phi_{31} + \phi_{32}\rho_1 + \phi_{33}\rho_2$
    $\rho_2 = \phi_{31}\rho_1 + \phi_{32} + \phi_{33}\rho_1$
    $\rho_3 = \phi_{31}\rho_2 + \phi_{32}\rho_1 + \phi_{33}$
    (This gets very complex to solve by hand!)

Software uses an efficient recursive algorithm (like the **Durbin-Levinson algorithm**) to solve this system step-by-step, which is much faster than running all the regressions.

But for understanding, the **regression method is the correct intuition**. The Yule-Walker method is just a fast, mathematical shortcut to get the exact same numbers.

***

[This video provides a great code example](https://www.youtube.com/watch?v=y8opUEd05Dg) for generating and plotting ACF and PACF, which can help visualize the result of these calculations.
http://googleusercontent.com/youtube_content/1