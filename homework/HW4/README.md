# 迭代法作業：非線性電路求解與通用迭代框架

## 作業內容

| 檔案 | 說明 |
|---|---|
| [iterative_circuit.py](iterative_circuit.py) | 習題一：自訂非線性電路問題，使用不動點迭代法求電流 |
| [iter_framework_explanation.md](iter_framework_explanation.md) | 習題二：通用迭代框架與九種演算法的完整說明，包含 Hopfield 與 RBM 補充 |
| README.md | 問題推導、執行方式、結果與參考資料 |

## 習題一：使用不動點迭代法求解非線性電路

### 1. 問題描述

假設有一個 5 V 的直流電源，串聯一個 1 kΩ 電阻和一個假設的非線性元件。非線性元件的電壓模型為 $V_N=0.2I^2$，其中 $I$ 的數值以 mA 代入，$V_N$ 的單位為 V。求正向電流 $I$。

### 2. 迭代公式

根據克希荷夫電壓定律（KVL）：

$$5=I+0.2I^2$$

將方程式改寫為：

$$I=\frac{5}{1+0.2I}$$

得到迭代更新公式：

$$I_{k+1}=\frac{5}{1+0.2I_k}$$

初始值取 $I_0=2.5$ mA，最多更新 100 次。停止時須同時滿足：

- 前後兩次電流差小於 $10^{-6}$ mA；
- 原始電壓方程式的殘差 $|I+0.2I^2-5|$ 小於 $10^{-6}$ V。

### 3. 收斂性分析

令 $g(I)=5/(1+0.2I)$，則

$$g'(I)=-\frac{1}{(1+0.2I)^2}$$

在 $I\in[2,5]$ 時，$g(I)\in[2.5,3.571429]$，仍在原區間內，而 $|g'(I)|\le 1/(1.4)^2\approx0.5102<1$，因此此區間內的初值可收斂到唯一不動點。由於導數為負，估計值會在真解兩側交替逼近。

### 4. 執行方式

需要 Python 3，不需要其他套件。

下載並解壓縮作業，開啟終端機，進入檔案所在的資料夾：

```bash
python iterative_circuit.py
```

如 Windows 系統的 Python 指令為 `py`，也可使用：

```bash
py iterative_circuit.py
```

### 5. 執行結果

下表為程式實際輸出的部分迭代紀錄。

| 次數 | 電流 (mA) | 前後差 (mA) | 電壓殘差 (V) |
|---:|---:|---:|---:|
| 0 | 2.500000000 | — | 1.250e+00 |
| 1 | 3.333333333 | 8.333e-01 | 5.556e-01 |
| 2 | 3.000000000 | 3.333e-01 | 2.000e-01 |
| 3 | 3.125000000 | 1.250e-01 | 7.812e-02 |
| 4 | 3.076923077 | 4.808e-02 | 2.959e-02 |
| 10 | 3.090128755 | 1.490e-04 | 9.210e-05 |
| 15 | 3.090170279 | 1.212e-06 | 7.488e-07 |
| 16 | 3.090169816 | 4.628e-07 | 2.860e-07 |

```text
Converged: True
Current = 3.090169816 mA
Iterations = 16
Residual = 2.860e-07 V
```

因此電路的正向電流近似為 **3.090170 mA**。

用二次方程式的正根驗證，$I=(-1+\sqrt{5})/0.4\approx3.090169944$ mA，與程式結果相差約 $1.28\times10^{-7}$ mA。由此可確認迭代值接近解析解。

## 習題二：通用迭代框架

教師提供的 `iter_framework.py` 把初始狀態、更新公式與終止條件抽象化，讓不同的演算法共用同一個迴圈。

完整說明請見 [iter_framework_explanation.md](iter_framework_explanation.md)。

若要執行教師原始範例，可由下方 GitHub 連結下載原檔，安裝 NumPy 後執行：

```bash
python -m pip install numpy
python iter_framework.py
```

原始教師範例不包含在此作業包內。

## 結論

本作業以非線性電路為例，利用初始值、狀態推進公式與誤差判定求得近似解。迭代法不只適用於求根，也應用於線性方程組、矩陣特徵值、數值積分、機器學習與神經網路。

## 參考資料

- [教材（恰當版）](https://share.gemini.google/SZ2xAZLqmTTd)
- [教材（最後更新版）](https://share.gemini.google/7AVZ6xD58VF9)
- [iterative3.py](https://github.com/ccc115a/alg/blob/main/02-%E6%96%B9%E6%B3%95/03-%E8%BF%AD%E4%BB%A3%E6%B3%95/01a-equation/iterative3.py)
- [iter_framework.py](https://github.com/ccc115a/alg/blob/main/02-%E6%96%B9%E6%B3%95/03-%E8%BF%AD%E4%BB%A3%E6%B3%95/05-framework/iter_framework.py)
- [iter_nobel_nn.py](https://github.com/ccc115a/alg/blob/main/02-%E6%96%B9%E6%B3%95/03-%E8%BF%AD%E4%BB%A3%E6%B3%95/05-framework/iter_nobel_nn.py)
