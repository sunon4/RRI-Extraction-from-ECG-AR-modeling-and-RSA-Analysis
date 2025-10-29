Here is a deep-dive refresher on AR and MA processes, focusing on the core concepts that distinguish them.

The fundamental idea of both models is to explain a time series value, $Y_t$, based on its *past*. The "deep part" lies in *what* part of the past they use.

* An **Autoregressive (AR)** process assumes the present value is a weighted sum of its **past values**.
* A **Moving Average (MA)** process assumes the present value is a weighted sum of **past forecast errors (shocks)**.

---

## 1. The AR(p) Process: "Memory" of Past Values

An Autoregressive process of order $p$, or **AR(p)**, is a regression of the variable against its own past.

### The Math

The model for an **AR(1)** process is:
$$
Y_t = c + \phi_1 Y_{t-1} + \epsilon_t
$$
Where:
* $Y_t$ is the value at time $t$.
* $c$ is a constant (related to the mean of the process).
* $Y_{t-1}$ is the value at the previous time step (the "lag-1" value).
* $\phi_1$ is the coefficient that determines how much "memory" $Y_t$ has of $Y_{t-1}$.
* $\epsilon_t$ is the **white noise error** at time $t$. This is the "shock" or "innovation" that is unpredictable.

The general **AR(p)** model extends this to $p$ lags:
$$
Y_t = c + \phi_1 Y_{t-1} + \phi_2 Y_{t-2} + \dots + \phi_p Y_{t-p} + \epsilon_t
$$

### The "Deep Part": Stationarity

This is the most critical concept for AR models. A time series is **stationary** if its mean, variance, and autocorrelation are constant over time.

* An AR(p) process is **not** guaranteed to be stationary.
* For an **AR(1)** model, the condition for stationarity is **$|\phi_1| < 1$**.
    * If $\phi_1 = 1$, the process is a **Random Walk**. A shock ($\epsilon_t$) at any point *permanently* affects all future values. The variance grows to infinity. This is non-stationary.
    * If $|\phi_1| > 1$, the process is "explosive" and non-stationary.
* For a general **AR(p)** model, the condition for stationarity is that all the roots of its **characteristic equation** ($1 - \phi_1 z - \phi_2 z^2 - \dots - \phi_p z^p = 0$) must lie *outside* the unit circle. This is the mathematical formalization of the same stability concept.

### The "Bell-Ringer" Signature (ACF & PACF)

* **Autocorrelation Function (ACF):** A shock at time $t-k$ affects $Y_{t-k}$, which in turn affects $Y_{t-k+1}$, and so on, all the way to $Y_t$. This chain reaction means the correlation between $Y_t$ and $Y_{t-k}$ fades slowly. The **ACF of an AR(p) process decays exponentially** (or as a damped sine wave).
* **Partial Autocorrelation Function (PACF):** The PACF measures the correlation between $Y_t$ and $Y_{t-k}$ *after* removing the linear effects of the intervening lags ($Y_{t-1}, \dots, Y_{t-k+1}$). By its very definition, an AR(p) model has *no direct* relationship with lags beyond $p$. Therefore, the **PACF of an AR(p) process cuts off sharply after lag $p$**.

---

## 2. The MA(q) Process: "Memory" of Past Shocks

A Moving Average process of order $q$, or **MA(q)**, is *not* a "moving average" in the data smoothing sense. It is a model based on a weighted sum of past white noise errors.

### The Math

The model for an **MA(1)** process is:
$$
Y_t = \mu + \theta_1 \epsilon_{t-1} + \epsilon_t
$$
Where:
* $\mu$ is the mean of the process.
* $\epsilon_t$ is the white noise error at time $t$.
* $\epsilon_{t-1}$ is the white noise error from the *previous* time step.
* $\theta_1$ is the coefficient that determines how much "memory" $Y_t$ has of the *past shock*.

The general **MA(q)** model extends this to $q$ past shocks:
$$
Y_t = \mu + \theta_1 \epsilon_{t-1} + \theta_2 \epsilon_{t-2} + \dots + \theta_q \epsilon_{t-q} + \epsilon_t
$$

### The "Deep Part": Stationarity & Invertibility

* **Stationarity:** An MA(q) process is *always* stationary (as long as $q$ is finite). It is a finite, weighted sum of white noise terms (which are stationary by definition). Its mean is $\mu$ and its variance is constant. No conditions are needed.
* **Invertibility:** This is the key "deep" concept for MA models. An MA(q) process is **invertible** if it can be re-written as an *infinite* AR($\infty$) process.
    * This is a desirable property. It means that the impact of past *values* ($Y_{t-k}$) on the current value ($Y_t$) declines as $k$ gets larger.
    * The condition for invertibility is parallel to the AR stationarity condition: all roots of the **MA characteristic equation** ($1 + \theta_1 z + \theta_2 z^2 + \dots + \theta_q z^q = 0$) must lie *outside* the unit circle. For an MA(1), this is **$|\theta_1| < 1$**.

### The "Bell-Ringer" Signature (ACF & PACF)

* **Autocorrelation Function (ACF):** By definition, $Y_t$ is a sum of shocks up to $\epsilon_{t-q}$. $Y_{t-k}$ is a sum of shocks up to $\epsilon_{t-k-q}$. If $k > q$, the two sets of shocks are *completely independent* (since $\epsilon$ is white noise). Therefore, the correlation is zero. The **ACF of an MA(q) process cuts off sharply after lag $q$**.
* **Partial Autocorrelation Function (PACF):** Because an invertible MA(q) process can be represented as an AR($\infty$), its PACF will *not* cut off. The **PACF of an MA(q) process decays exponentially**.

---

## 3. Summary & Duality

The two processes are **duals** of each other. This is the main "bell ringer."

| Property | AR(p) Process (Autoregressive) | MA(q) Process (Moving Average) |
| :--- | :--- | :--- |
| **Model** | $Y_t$ is a function of past **values** ($Y_{t-p}$) | $Y_t$ is a function of past **errors** ($\epsilon_{t-q}$) |
| **ACF** | **Decays exponentially** | **Cuts off** after lag $q$ |
| **PACF**| **Cuts off** after lag $p$ | **Decays exponentially** |
| **Key Condition** | **Stationarity** (Roots of AR poly $\Phi(z)$ outside unit circle) | **Invertibility** (Roots of MA poly $\Theta(z)$ outside unit circle) |

### The "Advanced" Bell Ringer: Lag Operator Notation

If you *really* learned this before, this notation will bring it all back.
Let $L$ be the **lag operator** such that $L Y_t = Y_{t-1}$.

An **AR(p)** model is:
$$
(1 - \phi_1 L - \phi_2 L^2 - \dots - \phi_p L^p) Y_t = c + \epsilon_t
$$
Or $\Phi(L)Y_t = c + \epsilon_t$

An **MA(q)** model is:
$$
Y_t = \mu + (1 + \theta_1 L + \theta_2 L^2 + \dots + \theta_q L^q) \epsilon_t
$$
Or $Y_t = \mu + \Theta(L)\epsilon_t$

An **ARMA(p, q)** model simply combines them:
$$
\Phi(L)Y_t = c + \Theta(L)\epsilon_t
$$