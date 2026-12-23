# Lambda Calculus 解譯器（具名版本）

## 一、作業目的

使用 Python 實作 Lambda Calculus（λ 演算）解譯器。程式輸入 Lambda 算式，解析成抽象語法樹（AST），依照正常序逐步進行 β 化簡，並在必要時執行 α 改名以避免變數捕獲。每一步皆會輸出目前完整算式、被化簡的子算式以及最後結果。

本作業使用具名變數（Named Variables），不採用 De Bruijn Index。

## 二、檔案說明

| 檔案 | 說明 |
|---|---|
| [lambda_interpreter.py](lambda_interpreter.py) | 主程式：詞法分析、語法分析、替換、逐步化簡 |
| [examples.txt](examples.txt) | 九個 Lambda Calculus 範例程式 |
| [trace.txt](trace.txt) | 九個範例的完整實際執行過程 |
| [test_interpreter.py](test_interpreter.py) | 16 個自動測試 |
| [AI_PROCESS.md](AI_PROCESS.md) | AI 協助實作過程與測試紀錄 |

## 三、使用方式

需要 Python 3.10 以上，不需要額外套件。將 ZIP 檔解壓縮，在終端機進入資料夾。

### 執行全部範例

~~~bash
python lambda_interpreter.py
~~~

### 執行自行輸入的算式

~~~bash
python lambda_interpreter.py --expr "(λx.x) a"
~~~

也可以使用 ASCII 反斜線代替 λ：

~~~bash
python lambda_interpreter.py --expr "(\x.x) a"
~~~

### 讀取自己的測試檔

~~~bash
python lambda_interpreter.py --file examples.txt
~~~

每行輸入一個完整的 Lambda 算式；以 # 開頭的行為註解或範例標題。

### 設定步數及輸出記錄

~~~bash
python lambda_interpreter.py --expr "(λx.x x) (λx.x x)" --max-steps 4
python lambda_interpreter.py > trace.txt
python test_interpreter.py
~~~

Windows 若使用 Python Launcher，可以將 python 改為 py。建議使用支援 UTF-8 的終端機。

## 四、Lambda Calculus 基本語法

| 類型 | 表示方式 | 意義 |
|---|---|---|
| 變數 | x | 一個具名變數 |
| 抽象（Abstraction） | λx.M | 以 x 為參數、M 為內容的函數 |
| 應用（Application） | M N | 將 M 套用到引數 N |

本程式支援 λ 或反斜線、括號、ASCII 英文字母與底線開頭的變數名稱（之後可接數字），以及多參數簡寫 λx y.M。函數應用由左至右結合，所以 f x y 代表 (f x) y；抽象的函數體則延伸至所在括號的結尾或輸入結尾。

### β 化簡（Beta Reduction）

將函數套用到引數時，把函數體中由該參數綁定的出現替換成引數：

$$(\lambda x.M)N \rightarrow_\beta M[x:=N]$$

例如：

$$((\lambda x.x)a)\rightarrow_\beta a$$

### α 改名（Alpha Conversion）

被綁定的變數可以安全改名，只要不改變變數的綁定關係。若替換可能讓自由變數錯誤地變成綁定變數，就必須先改名。

例如 $(\lambda x.\lambda y.x)y$ 不能直接得到 $\lambda y.y$，否則原本自由的 y 會被內層 λ 綁定。正確做法為：

$$(\lambda x.\lambda y.x)y
\rightarrow_\alpha(\lambda x.\lambda y_1.x)y
\rightarrow_\beta\lambda y_1.y$$

程式將每次局部 α 改名與 β 化簡後的完整算式一併記錄；α 改名不計入 β 步數。

### 正常序（Normal Order）

每次選擇最左側、最外層可以進行 β 化簡的子算式（redex）。若外層已無可化簡的應用，仍會搜尋函數體及引數，讓結果達到完整的 β 正常形，而非只有弱頭正常形。

若已不存在 β redex，就終止。若達到預設 100 次 β 化簡仍有 redex，則顯示步數上限訊息。並非所有 Lambda 算式都有正常形。

## 五、程式架構

~~~mermaid
flowchart TD
    A[讀取 Lambda 算式] --> B[詞法分析 tokenize]
    B --> C[語法分析 parse]
    C --> D[建立 AST]
    D --> E[尋找最左最外層 redex]
    E --> F{存在 redex?}
    F -->|否| G[輸出正常形]
    F -->|是| H{達到步數上限?}
    H -->|是| I[停止並顯示尚未完成化簡]
    H -->|否| J[必要時 alpha 改名]
    J --> K[替換並執行 beta 化簡]
    K --> L[顯示完整算式與步數]
    L --> E
~~~

| 函式 | 功能 |
|---|---|
| tokenize | 將輸入字串分成語法單元 |
| parse | 建立 Var、Abs、App 三種 AST 節點 |
| free_vars | 計算自由變數集合 |
| rename_bound | 修改特定 λ 綁定的變數名稱 |
| substitute | 避免變數捕獲的遞迴替換 |
| reduce_once | 執行一次正常序 β 化簡 |
| evaluate | 重複化簡、列印完整過程及停止狀態 |

## 六、範例與實際執行結果

### 範例：兩個參數

輸入：

~~~text
(λx y.x) a b
~~~

實際輸出：

~~~text
Step 0: (((λx.(λy.x)) a) b)
  Redex: ((λx.(λy.x)) a)
Step 1 [β]: ((λy.a) b)
  Redex: ((λy.a) b)
Step 2 [β]: a
Result: a
Beta steps: 2
Status: normal form
~~~

### 範例：避免變數捕獲

~~~text
Input: (λx.λy.x) y
Step 0: ((λx.(λy.x)) y)
  Redex: ((λx.(λy.x)) y)
  α: (λy.x) → (λy_1.x)
Step 1 [β]: (λy_1.y)
Result: (λy_1.y)
Beta steps: 1
Status: normal form
~~~

### Church 數字與運算

純 Lambda Calculus 沒有內建整數，可以利用重複套用函數的次數表示數字：

- 2 = λf x.f (f x)
- 3 = λf x.f (f (f x))
- ADD = λm n f x.m f (n f x)
- MUL = λm n f.m (n f)

2 + 3 化簡後為 λf x.f (f (f (f (f x))))，表示 5。

### 全部九個範例的測試摘要

| 範例 | 最終正常形或意義 | β 步數 |
|---|---|---:|
| Identity | a | 1 |
| Two arguments | a | 2 |
| Function composition | a | 4 |
| Capture avoidance | λy_1.y | 1 |
| Church TRUE | a | 5 |
| Church addition 2 + 3 | Church 5 | 6 |
| Church multiplication 2 × 3 | Church 6 | 7 |
| Normal order | a | 1 |
| Reduce inside abstraction | λx.x | 1 |

完整未省略的運算記錄請見 [trace.txt](trace.txt)。

## 七、限制與結論

這是一個教學用的純 Lambda Calculus 解譯器，支援 β 化簡與必要的 α 改名，不主動進行 η 化簡，也不提供型別檢查、內建數字運算、變數宣告或巨集。像 Ω = (λx.x x)(λx.x x) 的運算不會終止，因此需要設定步數上限；非常大型的算式仍可能受到 Python 遞迴深度與記憶體限制。

經由本次實作可以理解，Lambda Calculus 如何利用函數抽象、函數應用及遞迴替換，將計算表示為一系列符號化簡過程。

## 八、AI 協助與參考資料

本作業由 ChatGPT 協助設計、撰寫與驗證；可提交 [AI_PROCESS.md](AI_PROCESS.md) 作為題目允許的過程文件。

題目所提供的教材及參考解答連結（本次無法取得其網頁正文，程式為獨立實作）：

- [Lambda Calculus](https://share.gemini.google/kOqdgNH2hQVa)
- [函數式程式語言](https://share.gemini.google/PsU6DjlcCH2s)
- [Python 實作](https://github.com/ccc115a/alg/tree/main/02-%E6%96%B9%E6%B3%95/04c-LambdaCalculus)
- [解譯器參考解答](https://github.com/ccc115a/alg/tree/main/02-%E6%96%B9%E6%B3%95/04c-LambdaCalculus/_js)
- [原參考解答的 Gemini 對話紀錄](https://share.gemini.google/6EJkQDo2YB4D)
