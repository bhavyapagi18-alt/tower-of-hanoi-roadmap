# 🗼 Tower of Hanoi: Mathematical Roadmap & Algorithmic Studio

An academic research suite, interactive visualizer, and rigorous algorithmic engine exploring the **Tower of Hanoi** problem across discrete mathematics, recurrence relations, graph theory, binary invariants, and multi-peg extensions.

---

## 🌟 Project Architecture & File Layout

```text
Tower_of_Hanoi_Roadmap/
│
├── hanoi_core.py            # Pure mathematical engine & solvers (annotated with theorem names)
├── app.py                   # Streamlit web studio (7 interactive tabs with modern dark-glass UI)
├── tests.py                 # Rigorous unit tests verifying all 10 theorems & invariants
├── presentation_slides.md   # Complete 12-slide viva presentation deck & script
└── README.md                # Comprehensive documentation, execution steps, and math roadmap
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure Python 3.9+ is installed along with the required libraries:
```bash
pip install streamlit matplotlib networkx pandas numpy altair
```

### 2. Run the Automated Test Suite
To verify all 10 theorems, recurrence equivalences, BFS geodesics, and Frame-Stewart sequences:
```bash
python tests.py
```
*Expected Output:*
```text
............
----------------------------------------------------------------------
Ran 12 tests in 0.005s

OK
```

### 3. Launch the Streamlit Interactive Studio
Launch the web interface locally:
```bash
python -m streamlit run app.py
```
Open your browser to `http://localhost:8501` (or whichever port Streamlit assigns).

---

## 🎯 Feature Matrix by Tier

| Tier | # | Feature Description | Implemented In | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Tier 1 (Core)** | 1 | Recursive solver for input $n$, full move list `(disk, from, to)` | `hanoi_core.py`, Tab 1 | ✅ **Complete** |
| | 2 | Show $T(n)$ three ways: Recurrence, Closed form $2^n - 1$, Actual count | `hanoi_core.py`, Tab 1 | ✅ **Complete** |
| | 3 | Step-through animation with scrubber slider, Play/Next/Prev/Reset | `app.py` Tab 1 | ✅ **Complete** |
| | 4 | State graph $H_n$ and BFS shortest path for $n \le 5$, compared with $2^n - 1$ | `hanoi_core.py`, Tab 3 | ✅ **Complete** |
| | 5 | Table of $n$ vs moves with linear & log scale growth charts | `app.py` Tab 5 | ✅ **Complete** |
| | 6 | Mathematical Induction panel (interactive base case & step) | `app.py` Tab 4 | ✅ **Complete** |
| **Tier 2 (Should-Have)** | 7 | Binary/Gray code link: Disk moved is LSB $(k \ \& \ -k)$ with live binary register | `hanoi_core.py`, Tab 1 | ✅ **Complete** |
| | 8 | Sierpiński-style state graph with highlighted shortest path & degree analysis | `app.py` Tab 3 | ✅ **Complete** |
| | 9 | Moves-per-disk verification table: Disk $i$ moves $2^{n-i}$ times | `hanoi_core.py`, Tab 5 | ✅ **Complete** |
| | 10 | Interactive Play Mode: manual moves, rule legality checks, move efficiency counter | `app.py` Tab 2 | ✅ **Complete** |
| | 11 | Alternative Doubling Proof: $T(n) + 1 = 2(T(n-1) + 1)$, geometric doubling | `app.py` Tab 4 | ✅ **Complete** |
| **Tier 3 (Stretch)** | 12 | Iterative 2-rule automaton solution verified against recursive moves | `hanoi_core.py`, `tests.py` | ✅ **Complete** |
| | 13 | Solve from any arbitrary legal configuration using BFS | `hanoi_core.py`, Tab 3 | ✅ **Complete** |
| | 14 | Move log export to CSV format (`step, disk, from, to, binary, gray`) | `app.py` Tab 1 | ✅ **Complete** |
| | 15 | Speed slider, undo/redo move history | `app.py` Tabs 1 & 2 | ✅ **Complete** |
| | 16 | Empirical complexity panel: $O(2^n)$ time, live benchmark for $n = 1..20$ | `app.py` Tab 5 | ✅ **Complete** |
| | 17 | 4-peg Reve's puzzle (Frame-Stewart algorithm, BFS minimums 1, 3, 5, 9, 13, 17) | `hanoi_core.py`, Tab 6 | ✅ **Complete** |
| | 18 | Cyclic Hanoi (clockwise-only moves $A \to B \to C \to A$) and recurrence | `hanoi_core.py`, Tab 6 | ✅ **Complete** |
| | 19 | Real-world application: Grandfather-Father-Son (GFS) tape backup schedule | `hanoi_core.py`, Tab 6 | ✅ **Complete** |

---

## 📐 Mathematical Theorems & Proofs Summary

### 1. Recurrence Relation & Closed Form
$$\begin{cases} T(0) = 0 \\ T(n) = 2T(n-1) + 1 & \text{for } n \ge 1 \end{cases}$$
Unrolling the recurrence yields the sum of a geometric series:
$$T(n) = \sum_{j=0}^{n-1} 2^j = 2^n - 1$$

### 2. Shifted Recurrence (Doubling Invariant)
Add $1$ to both sides:
$$T(n) + 1 = 2T(n-1) + 2 = 2(T(n-1) + 1)$$
Let $U(n) = T(n) + 1$. Then $U(n) = 2U(n-1)$ with $U(0) = 1$. Hence $U(n) = 2^n \implies T(n) = 2^n - 1$.

### 3. State Graph Topology ($H_n$)
- Total vertices: $|V| = 3^n$.
- Total edges: $|E| = \frac{3(3^n - 1)}{2}$.
- Corner vertices (`AAA`, `BBB`, `CCC`): Degree **2** (only Disk 1 can move).
- Interior vertices: Degree **3** (Disk 1 has 2 moves; the other two pegs have 1 legal move).
- Handshaking lemma: $\sum_{v \in V} \deg(v) = 3 \times 2 + (3^n - 3) \times 3 = 3(3^n - 1) = 2|E|$.

### 4. Lowest Set Bit & Ruler Sequence
At step $k \in \{1, 2, \dots, 2^n - 1\}$, the disk moved is:
$$\text{Disk}(k) = \nu_2(k) + 1 = \text{bit\_length}(k \ \& \ -k)$$
For $n=3$, the moving disks follow the ruler sequence: `[1, 2, 1, 3, 1, 2, 1]`.

### 5. Disk Movement Frequency
In an optimal $n$-disk solution, disk $i$ ($1 \le i \le n$, where $1$ is smallest) moves:
$$M(i) = 2^{n - i} \text{ times}$$
Summing over all disks: $\sum_{i=1}^n 2^{n-i} = 2^n - 1$.

---

## 📊 Sample Output (Execution Demonstration)

### 3-Way Count Agreement ($n = 4$):
- Recurrence $T(4)$: `15`
- Closed Form $2^4 - 1$: `15`
- Generated Moves: `15`
- Result: **✓ 100% Agreement**

### Lowest Set Bit & Ruler Sequence ($n = 3$):
```text
Step 1: k=001_2 | LSB=1 -> Disk 1 (A -> C)
Step 2: k=010_2 | LSB=2 -> Disk 2 (A -> B)
Step 3: k=011_2 | LSB=1 -> Disk 1 (C -> B)
Step 4: k=100_2 | LSB=4 -> Disk 3 (A -> C)
Step 5: k=101_2 | LSB=1 -> Disk 1 (B -> A)
Step 6: k=110_2 | LSB=2 -> Disk 2 (B -> C)
Step 7: k=111_2 | LSB=1 -> Disk 1 (A -> C)
Disk Sequence: [1, 2, 1, 3, 1, 2, 1] (Matches Lowest Set Bit formula exactly)
```

### Moves Per Disk ($n = 4$):
```text
Disk 1: 2^(4-1) = 8 moves (53.3%)
Disk 2: 2^(4-2) = 4 moves (26.7%)
Disk 3: 2^(4-3) = 2 moves (13.3%)
Disk 4: 2^(4-4) = 1 moves (6.7%)
Total: 8 + 4 + 2 + 1 = 15 moves = 2^4 - 1
```

---

## 🎓 Viva Voce Quick Cheat Sheet

1. **Why $T(n) = 2T(n-1) + 1$ and not $2T(n-1)$?**  
   The $+1$ is the mandatory move of the largest disk (Disk $n$) from source to target. The two $T(n-1)$ terms move the remaining $n-1$ disks out of the way and back.
2. **Why do corner vertices have degree 2 and others degree 3?**  
   In corner vertices (e.g. `AAA`), all disks are stacked on one peg; only Disk 1 is free to move (to 2 possible pegs). In all other states, Disk 1 can move to 2 pegs, and exactly 1 legal move exists between the remaining two pegs ($2 + 1 = 3$).
3. **What is the difference between 3-peg and 4-peg Hanoi?**  
   3-peg has a unique rigid optimal sequence of length $2^n - 1$ ($O(2^n)$). 4-peg (Frame-Stewart) partitions the disks, achieving sub-exponential $O(2^{\sqrt{2n}})$ complexity (e.g., $n=10$ drops from 1,023 moves to just 49 moves!).
