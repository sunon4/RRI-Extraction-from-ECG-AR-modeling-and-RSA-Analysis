# ECG信号处理、RRI提取与RSA分析

[🏠 返回主页](./README.md) | [English](./README_EN.md)

本项目包含了使用Python实现的完整ECG（心电图）信号处理、RR间期（RRI）提取以及呼吸性窦性心律不齐（RSA）检测与分析。

## 项目结构

```
SSPI/
├── dsplib/                    # 信号处理自定义工具函数
│   ├── ECG_to_RRI.py         # ECG到RR间期转换
│   ├── RRI2HR.py             # RR间期到心率转换
│   ├── outliers.py           # 异常值检测
│   └── Tumbling_Window.py    # 滚动窗口聚合
├── data/                      # ECG数据文件
│   └── Group_30_2025-01-23-091849_EEG.csv
├── notebook_test/             # Jupyter笔记本分析
│   └── index.ipynb
└── README.md
```

---

## 自定义工具函数 (`dsplib/`)

### 1. **`ECG_to_RRI.py`** - ECG到RR间期转换

**用途**：将原始ECG时间序列数据转换为RR间期（RRI）时间序列。

**主要特性**：
- **带通滤波**：对ECG信号进行滤波（默认：5-20 Hz）以分离QRS波群
- **R峰检测**：使用幅度和时间阈值自动检测R峰
- **自动阈值检测**：自动确定适当的幅度阈值（3.4 × 标准差）
- **异常检测**：识别并移除生理上不合理的RR间期
- **信号反转测试**：使用偏度分析检测ECG信号是否反转
- **插值**：使用PCHIP（分段三次Hermite插值多项式）生成平滑的RRI时间序列

**主要函数**：
```python
ECG_to_RRI(xECG, fsECG, hpECG=5, lpECG=20, fsRRI=4, 
           ampthresh=0.5e-3, timethresh=0.4, anomalyparam=0.3,
           ampthresh_autodetect=True, interactive=False)
```

**参数**：
- `xECG`：ECG时间序列（微伏范围）
- `fsECG`：ECG采样频率（Hz）
- `fsRRI`：输出RRI采样频率（默认：4 Hz）
- `ampthresh`：最小R峰幅度
- `timethresh`：R峰之间的最小时间间隔（秒）
- `anomalyparam`：异常检测灵敏度（默认：0.3）

**返回值**：RRI时间序列、采样频率和时间向量

---

### 2. **`RRI2HR.py`** - RR间期到心率转换

**用途**：将RR间期转换为瞬时心率，单位为每分钟心跳数（BPM）。

**主要特性**：
- 支持秒和毫秒两种输入单位
- 简单高效的转换：HR = 60 / RRI

**主要函数**：
```python
convert_rri_to_hr(rri, unit='s')
```

**公式**：
- 秒：`HR (BPM) = 60 / RRI`
- 毫秒：`HR (BPM) = 60000 / RRI`

---

### 3. **`outliers.py`** - 异常值检测

**用途**：使用统计方法识别信号中的异常值。

**主要特性**：
- 使用均值和标准差进行异常值检测
- 阈值：距离均值3个标准差
- 返回异常值及其索引

**主要函数**：
```python
find_outlier(signal)
```

**返回值**：第一个异常值及其索引（如果未检测到异常值则返回None）

---

### 4. **`Tumbling_Window.py`** - 滚动窗口聚合

**用途**：应用非重叠（滚动）窗口聚合来平滑信号。

**主要特性**：
- 非重叠窗口技术
- 可自定义聚合函数（均值、中位数、求和等）
- 包含末尾的部分窗口
- 降低噪声并提供更平滑的信号表示

**主要函数**：
```python
apply_tumbling_window(signal, window_size, agg_func=np.mean)
```

**使用示例**：
- 平滑心率数据
- 信号降采样
- 计算移动统计量

---

## 数据分析工作流程 (`notebook_test/index.ipynb`)

### 1. **数据加载和预处理**

- 从CSV文件加载ECG数据（`Group_30_2025-01-23-091849_EEG.csv`）
- 从CH1列提取ECG信号
- 可视化原始ECG信号（采样频率：500 Hz）

### 2. **信号分段**

将ECG数据分成三个实验试验：
- **试验1**（样本50,000-100,000）：无约束呼吸（自然对照）
- **试验2**（样本175,000-225,000）：快速呼吸（50次/分钟）
- **试验3**（样本300,000-350,000）：慢速呼吸（15次/分钟）

### 3. **RR间期提取**

- 对每个试验应用`ECG_to_RRI()`函数
- 使用自动幅度阈值检测R峰
- 移除RR间期中的异常值
- 生成4 Hz的规则采样RRI时间序列

### 4. **心率计算和平滑**

- 使用`convert_rri_to_hr()`将RRI转换为瞬时心率
- 应用滚动窗口平滑（窗口大小：10个样本）
- 测试加权平滑（权重因子：0.6）
- 可视化所有三个试验的平滑心率

### 5. **概率密度估计**

- 使用**核密度估计（KDE）**建模心率分布
- 比较以下分布：
  - 原始心率
  - 平滑心率
  - 加权平滑心率
- **发现**：加权按比例降低密度幅度（例如，使用0.6权重从100 → 60 BPM）

### 6. **时间序列分析 - ACF和PACF**

**自相关函数（ACF）**：
- 计算RRI数据的ACF（最多200个滞后）
- 生成置信区间（95%置信水平）
- **观察**：逐渐的相关衰减表明是**AR（自回归）过程**而不是MA（移动平均）

**偏自相关函数（PACF）**：
- 计算PACF以确定AR模型阶数
- **发现**：PACF幅度在滞后2-4后接近0，确认为AR过程
- 建议的AR模型阶数：根据试验为**2到4**

### 7. **模型阶数选择**

实现信息准则以选择最佳AR模型：

**使用的准则**：
- **AIC**（赤池信息准则）：`AIC = log(E_p) + 2p/N`
- **AICc**（小样本修正AIC）：`AICc = AIC + 2p(p+1)/(N-p-1)`
- **BIC/MDL**（贝叶斯信息准则/最小描述长度）：`BIC = log(E_p) + (p·log(N))/N`

**方法**：
- 测试阶数1-10的AR模型
- 计算每个阶数的AIC、AICc和BIC
- 选择准则值最小的模型

**结果**：
- AIC和AICc通常选择稍高的阶数
- BIC/MDL选择更简单的模型（更强的复杂度惩罚）
- 最佳阶数因试验和准则而异

### 8. **功率谱密度（PSD）分析**

**呼吸性窦性心律不齐（RSA）检测**：

RSA是指呼吸对心率的自然调节：
- 吸气时心率**增加**
- 呼气时心率**降低**

**PSD估计方法**：
1. **标准周期图**：基于FFT的直接PSD估计
2. **Welch方法（50秒窗口）**：50%重叠的平均周期图
3. **Welch方法（150秒窗口）**：更长窗口以获得更平滑的估计

**主要发现**：
- **试验1**（自然呼吸）：宽频率分布
- **试验2**（50次/分钟 = 0.83 Hz）：峰值在~0.4 Hz（可见谐波）
- **试验3**（15次/分钟 = 0.25 Hz）：峰值在~0.13 Hz

**解释**：
- 呼吸越快 → 心率变异性中的高频成分越多
- 呼吸越慢 → 低频成分越多
- PSD峰值对应呼吸速率，证实RSA现象

---

## 关键概念解释

### 呼吸性窦性心律不齐（RSA）
RSA是呼吸过程中发生的心率自然变化，是心血管功能健康的标志：
- **生理机制**：迷走神经活动调节心率
- **临床意义**：更强的RSA表明更好的心血管健康
- **测量方法**：通过RRI/HR数据的频谱分析检测

### 信息准则权衡
- **AIC**：平衡拟合度和复杂度，可能偏向稍复杂的模型
- **AICc**：更适合小样本，更强的惩罚防止过拟合
- **BIC**：偏好更简单的模型，特别是对于大数据集

### 滚动窗口与滑动窗口
- **滚动窗口**：非重叠窗口，显著减少数据大小
- **滑动窗口**：重叠窗口，保持时间分辨率
- **使用场景**：滚动窗口对于平滑和降采样高效

---

## 依赖库

```python
numpy
scipy
matplotlib
pandas
seaborn
statsmodels
```

## 安装

```bash
pip install numpy scipy matplotlib pandas seaborn statsmodels
```

## 使用示例

```python
# 导入自定义工具
from dsplib.ECG_to_RRI import ECG_to_RRI
from dsplib.RRI2HR import convert_rri_to_hr
from dsplib.Tumbling_Window import apply_tumbling_window

# 加载ECG数据
import pandas as pd
ecg_data = pd.read_csv('data/Group_30_2025-01-23-091849_EEG.csv')
ecg_signal = ecg_data['CH1'].values

# 提取RR间期
rri, fs_rri, time_vector = ECG_to_RRI(ecg_signal, fs_ecg=500)

# 转换为心率
hr = convert_rri_to_hr(rri, unit='s')

# 平滑心率
hr_smooth = apply_tumbling_window(hr, window_size=10, agg_func=np.mean)
```

---

## 技术细节

### 信号处理流程
1. **预处理**：带通滤波（5-20 Hz）
2. **峰值检测**：幅度 + 时间阈值
3. **异常移除**：基于中位数的异常值检测
4. **插值**：用于规则采样的PCHIP
5. **分析**：时域和频域指标

### 感兴趣的频率带
- **VLF**（极低频）：0.003-0.04 Hz
- **LF**（低频）：0.04-0.15 Hz
- **HF**（高频）：0.15-0.4 Hz（呼吸影响）

---

## 参考文献

- 原始MATLAB代码由David Looney编写（daveloon@gmail.com）
- Python转换：2025年10月
- 方法论基于标准HRV分析指南

---

## 作者

信号处理项目 - 2025年10月

## 许可证

教育项目，用于信号处理和生理数据分析。
