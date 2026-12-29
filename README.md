# Performance Benchmark of String Matching Algorithms for Message Search

[![Python QA](https://github.com/nguyenhailoc11-source/vietnamese-chat-string-matching/actions/workflows/ci.yml/badge.svg)](https://github.com/nguyenhailoc11-source/vietnamese-chat-string-matching/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/nguyenhailoc11-source/vietnamese-chat-string-matching/blob/main/notebooks/String_Matching_Benchmark_Demo.ipynb)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Algorithms](https://img.shields.io/badge/Domain-Design%20%26%20Analysis%20of%20Algorithms-0F172A)
![Unicode](https://img.shields.io/badge/Datasets-Vietnamese%20%2B%20Emoji%20%2B%20Spam%20(20K%20lines)-16A34A)

An empirical and theoretical study comparing four foundational **String Matching Algorithms**—**Brute Force**, **Boyer-Moore**, **Rabin-Karp**, and **Suffix Tree**—for real-world chat message search workloads. Developed for the *Design and Analysis of Algorithms* coursework at **VNU University of Science (VNU-HUS)**.

---

## 1. Problem Formulation

Given a chat message archive modeled as text $T[0 \dots n-1]$ over a Unicode alphabet $\Sigma$ (including Vietnamese diacritics, emojis, and punctuation) and a user search query $P[0 \dots m-1]$ ($m \le n$), identify all valid shifts $s \in [0, n - m]$ such that:

$$T[s + j] = P[j] \quad \forall j \in \{0, 1, \dots, m - 1\}$$

Each chat record follows the structured pipe-delimited log format:

```text
Timestamp | Sender_Name | Detailed_Message_Content
```

---

## 2. Algorithmic Paradigms & Pseudocode

Each algorithm represents a distinct design paradigm in stringology:

| Algorithm | Core Paradigm | Preprocessing Time | Search Time (Best / Avg / Worst) | Auxiliary Space |
| :--- | :--- | :--- | :--- | :--- |
| **Brute Force** | Direct sliding-window scan | $O(1)$ | $O(n)$ / $O(n)$ / $O(nm)$ | $O(1)$ |
| **Boyer-Moore** | Right-to-left scan + *Bad Character* & *Good Suffix* skips | $O(m + \|\Sigma\|)$ | $O(n/m)$ / $O(n)$ / $O(nm)$ | $O(m + \|\Sigma\|)$ |
| **Rabin-Karp** | Modular rolling hash ($d=256, q=101$) | $O(m)$ | $O(n+m)$ / $O(n+m)$ / $O(nm)$ | $O(1)$ |
| **Suffix Tree** | Pre-indexed compressed suffix trie | $O(n)$–$O(n^2)$ | $O(m)$ query lookup | $O(n)$–$O(20n)$ |

<details>
<summary><b>Click to expand Theoretical Pseudocode (Algorithms 1–4 from Report)</b></summary>

### Algorithm 1: Brute Force String Matching
```text
Input:  Text T of length n, Pattern P of length m
Output: All starting positions i where P appears in T

for i <- 0 to n - m do
    match <- TRUE
    for j <- 0 to m - 1 do
        if T[i + j] != P[j] then
            match <- FALSE
            break
    if match = TRUE then
        output position i
```

### Algorithm 2: Boyer-Moore String Matching
```text
Input:  Text T of length n, Pattern P of length m
Output: All starting positions s where P appears in T

BC <- PreprocessBadCharacter(P)      // Rightmost index of each char in P (default -1)
GS <- PreprocessGoodSuffix(P)        // 3-case strong Good Suffix shift table
s <- 0
while s <= n - m do
    j <- m - 1
    while j >= 0 and P[j] = T[s + j] do
        j <- j - 1
    if j < 0 then
        output position s
        s <- s + GS[0]
    else
        s <- s + max(1, j - BC[T[s + j]], GS[j])
```

### Algorithm 3: Rabin-Karp Rolling Hash
```text
Input:  Text T of length n, Pattern P of length m, radix d = 256, prime q = 101
Output: All starting positions i where P appears in T

h <- d^(m - 1) mod q
hashP <- ComputeHash(P[0 .. m - 1])
hashT <- ComputeHash(T[0 .. m - 1])
for i <- 0 to n - m do
    if hashP = hashT then
        if T[i .. i + m - 1] = P then
            output position i
    if i < n - m then
        hashT <- (d * (hashT - T[i] * h) + T[i + m]) mod q
```

### Algorithm 4: Suffix Tree Pattern Matching
```text
Input:  Root node of Compressed Suffix Tree, Pattern P of length m
Output: All occurrences stored in the matched subtree (or empty if absent)

currentNode <- Root
i <- 0
while i < m do
    edge <- FindEdge(currentNode, P[i])
    if edge = NULL then return EMPTY
    label <- edge.label
    j <- 0
    while j < length(label) and i < m do
        if label[j] != P[i] then return EMPTY
        i <- i + 1; j <- j + 1
    currentNode <- edge.target
return CollectSubtreeOccurrences(currentNode)
```
</details>

---

## 3. Experimental Design

To evaluate how theoretical bounds behave on realistic messaging traffic, all four algorithms are benchmarked across **3 simulated chat datasets** and **5 query scenarios**:

### Datasets
1. **`data_daily/` (`354` – `15,000` lines)**: Everyday Vietnamese conversations with standard diacritics, varied vocabulary, and medium sentence lengths.
2. **`data_noisy/` (`372` – `20,000` lines)**: Modern noisy chat streams packed with multi-byte Unicode emojis (`😭`, `🔥`, `😂`), chat abbreviations, and irregular punctuation (wide effective alphabet $|\Sigma|$).
3. **`data_spam/` (`25` – `16,225` lines)**: Promotional/spam message logs exhibiting repetitive template structures and dense keyword repetition.

### Query Scenarios
- **`NORMAL`**: Common conversational phrase (`5–10` characters).
- **`SHORT_WORD`**: High-frequency short token (`1–3` characters).
- **`LONG_WORD`**: Long, specific multi-word phrase (`15–30` characters).
- **`NOT_FOUND`**: Absent pattern forcing a full-corpus sweep.
- **`REPETITIVE`**: Pattern with periodic internal repetition (`"hahaha hahaha"`, `"SALE SALE SALE"`).

---

## 4. Empirical Results & Trade-off Analysis

### A. Natural Vietnamese Chat (`DATA_DAILY` — `LONG_WORD`)
![DATA_DAILY LONG_WORD Benchmark](./assets/data_daily_long_word.svg)

- **Boyer-Moore leads online scanning**: For long queries (`15–30` chars) on natural Vietnamese text, *Bad Character* and *Good Suffix* heuristics skip large chunks of text ($O(n/m)$ sublinear behavior), clearly separating from Brute Force and Rabin-Karp as logs grow to `15,000` lines.
- **Short-word crossover**: Under `SHORT_WORD` (`1–3` chars), heuristic skips shrink and preprocessing overhead makes **Brute Force** the most practical choice.

### B. Noisy Unicode & Emoji Streams (`DATA_NOISY` — `NORMAL`)
![DATA_NOISY NORMAL Benchmark](./assets/data_noisy_normal.svg)

- **Why Brute Force & Rabin-Karp outperform Boyer-Moore on noisy logs**: Dense emojis and diverse Unicode tokens expand the character table overhead while inducing immediate **first-character mismatches** (`j = 0`), turning theoretical worst cases (`NOT_FOUND`) into near-best-case $O(n)$ early exits for Brute Force. Meanwhile, **Rabin-Karp** maintains consistent throughput because its $O(1)$ modular rolling hash is insensitive to alphabet size $|\Sigma|$.

### C. Repetitive Spam Logs (`DATA_SPAM` — `NOT_FOUND`)
![DATA_SPAM NOT_FOUND Benchmark](./assets/data_spam_not_found.svg)

- **Periodic templates degrade Boyer-Moore**: Repetitive spam templates collapse Boyer-Moore's jump distances, making it slower than both Brute Force and Rabin-Karp.
- **Sub-2ms Static Archive Retrieval via Suffix Tree**: Across all three datasets up to `20,000` lines, once the **Suffix Tree** index is built, pure query lookup consistently completes in **`< 2 ms`** ($O(m)$, independent of archive length $n$). However, its high construction cost and $10\times$–$20\times$ RAM footprint make it unsuitable for rapidly mutating mobile chat clients.

---

## 5. Practical Selection Matrix for Chat Systems

| Workload Scenario | Recommended Algorithm | Engineering Rationale |
| :--- | :--- | :--- |
| **Natural Vietnamese chat, medium/long queries ($\ge 5$ chars)** | **Boyer-Moore** | Large heuristic skips deliver peak single-pattern scan speed |
| **Ultra-short queries ($1\text{–}3$ chars)** | **Brute Force** | Zero preprocessing overhead; immediate early-mismatch exits |
| **Emoji-heavy / wide-Unicode noisy streams** | **Rabin-Karp** / **Brute Force** | Rolling hash is alphabet-size agnostic; avoids wide BC table overhead |
| **Spam filtering & multi-keyword moderation** | **Rabin-Karp** | Computes window rolling hash once to match against a set of banned pattern hashes |
| **Server-side frozen / historical chat archives** | **Suffix Tree** | **`< 2 ms`** $O(m)$ lookup amortized over heavy repeated queries |

---

## 6. Repository Structure & Quickstart

```text
vietnamese-chat-string-matching/
├── assets/                     # Logarithmic benchmark comparison charts (SVG)
├── data_daily/                 # Daily Vietnamese chat logs (354.txt, 15000.txt)
├── data_noisy/                 # Emoji & noisy Unicode chat logs (372.txt, 20000.txt)
├── data_spam/                  # Repetitive spam message logs (25.txt, 16225.txt)
├── tests/
│   └── test_algorithms.py      # Pytest unit & cross-algorithm parity suite
├── Brute_Force.py              # Algorithm 1: Sliding-window naive search
├── Boyer_Moore.py              # Algorithm 2: Bad Character + Good Suffix search
├── Rabin_Karp.py               # Algorithm 3: Modular Rolling Hash (d=256, q=101)
├── Suffix_Tree.py              # Algorithm 4: Compressed Generalized Suffix Tree
├── test_code.py                # Single-file CLI tester with ANSI keyword highlighting
├── benchmark.py                # Automated 3-dataset x 5-scenario benchmark & PNG plotter
├── generate_datasets.py        # Deterministic dataset generator (seed=42)
└── requirements.txt
```

### Installation
```bash
pip install -r requirements.txt
```

### 1. Run Interactive Single-File Search (`test_code.py`)
```bash
python test_code.py --file data_daily/354.txt --keyword "họp nhóm" --algo Boyer_Moore
python test_code.py --file data_noisy/372.txt --keyword "deadline 😭" --algo Rabin_Karp
```

### 2. Run Full 4-Algorithm Benchmark Suite (`benchmark.py`)
```bash
python benchmark.py
```
Outputs per-dataset timing tables to the console and exports logarithmic comparison charts into `benchmark_charts/`.

### 3. Run Automated Unit & Parity Tests
```bash
pytest -v
```

---

## Authors & Academic Supervision

Conducted at the *Faculty of Mathematics, Mechanics and Informatics — VNU University of Science (VNU-HUS)*:
- **Team Members**: Tran Quang Vu, **Nguyen Hai Loc**, Tran Manh Toan, Kim Nguyen Thai Truong
- **Advisors**: Assoc. Prof. Dr. Dang Thi Oanh, M.Sc. Tran Ba Tuan
