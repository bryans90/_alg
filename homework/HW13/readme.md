# HW13：Lean 數學證明

**AI 使用聲明：本文與 Proofs.lean 由 ChatGPT 協助撰寫。** 本文參考 Lean 4 官方教材，以五個例子解釋形式化證明。此環境未安裝 Lean，附錄程式未經 Lean 編譯器實際驗證；提交前應自行執行確認。

## 一、Lean 是什麼？

Lean 是以相依型別理論為基礎的程式語言與互動式定理證明器。手寫證明常省略推理步驟，但 Lean 要求論證能表達成具有正確型別的證明項（proof term）。使用者、tactic 或 AI 可以提出證明，最後由 Lean 的核心（kernel）檢查其型別。

## 二、命題即型別

Curry–Howard 對應將邏輯命題視為型別，證明視為該型別的一個項：

| 邏輯 | Lean | 對應 |
|---|---|---|
| 命題 P | P : Prop | 命題型別 |
| P 的證明 | hp : P | 型別 P 的項 |
| P 蘊含 Q | P → Q | 將 P 的證明轉為 Q 的證明的函數 |
| P 且 Q | P ∧ Q | 包含兩個證明的結構 |
| P 或 Q | P ∨ Q | 左證明或右證明 |
| 非 P | ¬ P | P → False |

因此，證明 P → Q 可以理解為寫一個函數，當輸入 P 的證明時，輸出 Q 的證明。這也解釋了 Lambda Calculus 和邏輯證明的關係。

## 三、例子 1：肯定前件（Modus Ponens）

~~~lean
theorem implication_demo (P Q : Prop) (hp : P) (h : P → Q) : Q := by
  exact h hp
~~~

已知 hp 是 P 的證明，h 是將 P 證明轉成 Q 證明的函數。把 hp 傳入 h，得到 h hp : Q，正好符合目標 Q，因此證明完畢。這不是測試 P、Q 的真假，而是對任意命題 P、Q 的一般推理。

## 四、例子 2：且的交換律

~~~lean
theorem and_swap_demo (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  exact And.intro h.right h.left
~~~

初始目標 P ∧ Q → Q ∧ P。intro h 假設 P ∧ Q，剩餘目標 Q ∧ P。h.right : Q，h.left : P。And.intro 先取得 Q 的證明再取得 P 的證明，即建構 Q ∧ P。exact 把這個證明項提交給目標，沒有剩餘子目標。

等價的函數式寫法是 fun h => And.intro h.right h.left，直接對應 Lambda Calculus 的函數抽象。

## 五、例子 3：蘊含的傳遞性

~~~lean
theorem trans_demo (P Q R : Prop) (hpq : P → Q) (hqr : Q → R) :
    P → R := by
  intro hp
  exact hqr (hpq hp)
~~~

hpq hp 產生 Q 的證明，hqr 再產生 R 的證明。因此 P → R 成立。這與函數合成 g(f(x)) 的形式相同。

## 六、例子 4：自然數計算

~~~lean
theorem arithmetic_demo : (2 : Nat) + 3 = 5 := by
  rfl
~~~

Lean 依自然數及加法的定義化簡兩側，兩側可化簡為相同值。rfl 利用定義相等性完成證明，證明的是此明確算式的等式。

## 七、例子 5：數學歸納法

~~~lean
theorem zero_add_demo (n : Nat) : 0 + n = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [Nat.add_succ, ih]
~~~

1. 基礎情況 n=0：0+0=0 由定義化簡。
2. 歸納假設 ih：0+n=n。
3. 歸納步驟：0+(n+1) = (0+n)+1 = n+1，使用 Nat.add_succ 和 ih 重寫。
4. 由 Nat 的歸納原理，可得對所有自然數 n 成立，而非有限次實驗。

## 八、為何這樣就算「證明完畢」？

Lean elaborator 將證明及 tactic 轉換為證明項。每個 tactic 改變或關閉目標；所有目標清除後，kernel 必須驗證證明項具有宣告的命題型別。若未使用未證明假設或不適當公理，且成功通過檢查，該命題便在所使用的型別理論及公理下獲得形式證明。

Lean 可以接受 axiom 或含 sorry 的宣告，因此只看到編譯完成不一定足夠。應檢查 sorry 警告及 #print axioms，確認依賴符合預期。#eval 得到某個計算結果也不等同一般定理的證明。若形式化規格寫錯，可能證明的是另一個問題，Lean 不會替人選擇正確命題。

## 九、執行方式

1. 參考 [Lean 官方安裝指南](https://lean-lang.org/install/) 安裝 Lean 4，建議使用 VS Code 的 Lean 4 擴充套件。
2. 終端機進入資料夾執行：

~~~bash
lean Proofs.lean
~~~

3. 檢查沒有錯誤、無 sorry 警告，並查看每個 #print axioms 結果。附檔未在本環境實際編譯，不應宣稱已通過。

## 十、心得與結論

Lean 證明不是只寫出答案，而是構造符合命題型別的證明項。函數應用對應蘊含推理，構造子對應邏輯連接詞，歸納法能證明無限多個自然數的共同性質。這些原理將數學、邏輯、程式及計算理論連結在一起。AI 可以協助提出證明，但是否正確仍要由 Lean 核心檢查。

## 參考資料

- [Theorem Proving in Lean 4 — Propositions and Proofs](https://lean-lang.org/theorem_proving_in_lean4/Propositions-and-Proofs/)（已查閱）
- [Lean 官方安裝](https://lean-lang.org/install/manual/)
- [課程計算理論](https://github.com/ccc115a/alg/tree/main/04-%E7%90%86%E8%AB%96/01-%E8%A8%88%E7%AE%97%E7%90%86%E8%AB%96)
- [lean-minilib](https://github.com/ccc-lean/lean-minilib/)
- [minilib Logic](https://ccc-lean.github.io/lean-minilib-books/book/html/Logic.html)（本次無法取得正文）

