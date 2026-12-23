# HW14：用 Lean 4 重做 Lambda Calculus

**AI 使用聲明：本專案的程式及 README 由 ChatGPT 協助撰寫。**

選擇建議專案第一項：以 Lean 4 實作未定型 Lambda Calculus 的化簡器。無須 Mathlib。

## 1. 問題與設計

Lambda Calculus 只有變數、函數抽象及函數應用三種語法。例如 (λx.x) y 的求值結果為 y。本專案採用無名稱的 De Bruijn index：0 表示最近一層綁定的變數，1 表示再外一層，以此類推。沒有相應 binder 的索引為自由變數。

| 有名稱的式子 | 無名稱的式子 |
|---|---|
| λx.x | λ.0 |
| λx.λy.x | λ.λ.1 |
| λx.λy.y | λ.λ.0 |
| λf.λx.f(f x) | λ.λ.(1 (1 0)) |

這樣 α 等價的式子會有相同結構，不須另行更名。

## 2. 資料結構

Term 是 Lean 的歸納型別，三個建構子如下：

~~~lean
inductive Term where
  | var : Nat → Term
  | lam : Term → Term
  | app : Term → Term → Term
  deriving Repr, DecidableEq
~~~

此結構是一棵語法樹。每個函數可以依照這三種情況遞迴處理子樹。

## 3. β 化簡與變數捕獲

在 (λ.M) N 中，移除最外層 λ 並將 M 中指向此綁定的變數替換為 N。

- lift(t, cutoff, amount)：保護局部綁定的變數，僅提高大於等於 cutoff 的索引。
- substRemove(t, depth, arg)：當索引等於 depth，以提升 depth 層的 arg 替換。
- 索引比 depth 大，代表指向被移除 binder 之外的變數，需減一。
- 索引較小，代表內層綁定，維持原值。
- 每進入一層 λ，depth 增加一。

例如 ((λ.λ.1) 0) → λ.1。其中輸入 0 是自由變數，放到內層 λ 時必須提升成 1，才不會被錯誤捕獲。

## 4. 計算策略

step 每次做一次最左最外的 β 化簡。如果整個應用是 β redex，直接代換。否則先搜尋左側函數，再搜尋右側引數；遇到抽象則深入其函數本體。沒有可化簡項時回傳 none。

此為正規序（normal order）化簡。若存在 β 正規形，未加步數限制的正規序會找到它。但未定型 Lambda Calculus 不保證停止，所以 reduceTrace 使用 fuel 限制最多化簡步數，保留每個中間項。到達限制並不等於已經證明不會終止。

## 5. 範例與預期結果

### 恆等函數

~~~text
((λ.0) 0)
→ 0
~~~

### 常數函數

~~~text
(((λ.(λ.1)) 0) 1)
→ ((λ.1) 1)
→ 0
~~~

### Church 數字

Church 1 = λf.λx.f x，Church 2 = λf.λx.f(f x)。將 Church successor 應用至 1，正規序化簡預期得到 Church 2，即 (λ.(λ.(1 (1 0))))。

### 不停止的例子

~~~text
Ω = ((λ.(0 0)) (λ.(0 0)))
→ ((λ.(0 0)) (λ.(0 0)))
→ ...
~~~

fuel = 4 時預期印出五項（初始項與四次化簡）。此具體 Ω 會反覆回到同一項。

## 6. 複雜度

令 N 為目前語法樹大小，A 為代換引數大小。搜尋 redex 最壞需 O(N) 節點。若代換位置有 k 個，且升高索引須遍歷引數，單次代換最壞 O(N + kA)。代換可能複製引數並使語法樹快速膨脹，不能只由初始 N 保證多項式時間。完整紀錄會保留各步語法樹，記憶體取決於每步大小與 fuel。

## 7. Lean 的證明與測試

程式內有六個 example，使用 rfl 檢查具體化簡結果與預期相等，包括恆等、常數函數、避免捕獲、降低自由變數索引、Ω 與 Church 數字正規形。#eval 則展示四組計算過程。

rfl 用於驗證可透過定義化簡相等的兩個項。這些例子是特定測試的形式化等式，並不代表已經證明化簡器對所有 Lambda 項皆正確。

## 8. 執行方式

安裝 Lean 4 後，在資料夾中執行：

~~~bash
lean Lambda.lean
~~~

或使用 VS Code 與 Lean 4 擴充套件開啟檔案，查看 #eval 結果及各 example 是否通過。此環境未安裝 Lean，未實際編譯；以上皆為預期測試結果，需在本機確認。

## 9. 結論

本專案把變數作用域、遞迴語法樹、代換及正規序化簡實作成 Lean 函數。既可執行程式，也可以再進一步形式化證明其性質。這將函數式程式設計與形式化數學連結起來。

## 參考資料

- [Lean 4 — Inductive Types](https://lean-lang.org/theorem_proving_in_lean4/Inductive-Types/)（已查閱）
- [Lean 安裝手冊](https://lean-lang.org/install/manual/)
- [課程 week14-lean](https://github.com/ccc115a/alg/tree/main/_more/homework/week14-lean)（本次無法取得正文）
- [minimath](https://github.com/ccc-lean/minimath)（課程補充連結）
