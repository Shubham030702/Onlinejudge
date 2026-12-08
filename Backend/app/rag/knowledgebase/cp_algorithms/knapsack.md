---
title: "Knapsack Problem ¶"
source: "CP-Algorithms"
source_url: "https://cp-algorithms.com/dynamic_programming/knapsack.html"
category: "dynamic_programming"
license: "CC BY-SA 4.0"
---

# Knapsack Problem ¶

Source: https://cp-algorithms.com/dynamic_programming/knapsack.html

Original content from CP-Algorithms, licensed under
CC BY-SA 4.0. Extracted and converted to Markdown by AceCode.

---

Last update: September 18, 2026 Created: May 18, 2024 
[Original](../tags.html#tag:original)

# Knapsack Problem[¶](#knapsack-problem "Permanent link")

Prerequisite knowledge: [Introduction to Dynamic Programming](https://cp-algorithms.com/dynamic_programming/intro-to-dp.html)

## Introduction[¶](#introduction "Permanent link")

Consider the following example:

### [[USACO07 Dec] Charm Bracelet](https://www.acmicpc.net/problem/6144)[¶](#usaco07-dec-charm-bracelet "Permanent link")

There are $n$ distinct items and a knapsack of capacity $W$. Each item has 2 attributes, weight ($w\_{i}$) and value ($v\_{i}$).
You have to select a subset of items to put into the knapsack such that the total weight does not exceed the capacity $W$ and the total value is maximized.

In the example above, each object has only two possible states (taken or not taken),
corresponding to binary 0 and 1. Thus, this type of problem is called the "0-1 knapsack problem".

## 0-1 Knapsack[¶](#0-1-knapsack "Permanent link")

### Explanation[¶](#explanation "Permanent link")

In the example above, the input to the problem is the following: the weight of the $i^{th}$ item $w\_{i}$, the value of the $i^{th}$ item $v\_{i}$, and the total capacity of the knapsack $W$.

Let $f\_{i, j}$ be the dynamic programming state holding the maximum total value the knapsack can carry with capacity $j$, when only the first $i$ items are considered.

Assuming that all states of the first $i-1$ items have been processed, what are the options for the $i^{th}$ item?

- When it is not put into the knapsack, the remaining capacity remains unchanged, and the total value does not change. Therefore, the maximum value in this case is $f\_{i-1, j}$
- When it is put into the knapsack, the remaining capacity decreases by $w\_{i}$, and the total value increases by $v\_{i}$,
  so the maximum value in this case is $f\_{i-1, j-w\_i} + v\_i$

From this we can derive the dp transition equation:

$$f\_{i, j} = \max(f\_{i-1, j}, f\_{i-1, j-w\_i} + v\_i)$$

Further, as $f\_{i}$ is only dependent on $f\_{i-1}$, we can remove the first dimension. We obtain the transition rule

$$f\_j \gets \max(f\_j, f\_{j-w\_i}+v\_i)$$

that should be executed in the **decreasing** order of $j$ (so that $f\_{j-w\_i}$ implicitly corresponds to $f\_{i-1,j-w\_i}$ and not $f\_{i,j-w\_i}$).

**It is important to understand this transition rule, because most of the transitions for knapsack problems are derived in a similar way.**

### Implementation[¶](#implementation "Permanent link")

The algorithm described can be implemented in $O(nW)$ as:

```
for (int i = 1; i <= n; i++)
  for (int j = W; j >= w[i]; j--)
    f[j] = max(f[j], f[j - w[i]] + v[i]);
```

Again, note the order of execution. It should be strictly followed to ensure the following invariant: Right before the pair $(i, j)$ is processed, $f\_k$ corresponds to $f\_{i,k}$ for $k > j$, but to $f\_{i-1,k}$ for $k < j$. This ensures that $f\_{j-w\_i}$ is taken from the $(i-1)$-th step, rather than from the $i$-th one.

## Complete Knapsack[¶](#complete-knapsack "Permanent link")

The complete knapsack model is similar to the 0-1 knapsack; the only difference from the 0-1 knapsack is that an item can be selected an unlimited number of times instead of only once.

We can refer to the idea of 0-1 knapsack to define the state: $f\_{i, j}$, the maximum value the knapsack can obtain using the first $i$ items with maximum capacity $j$.

It should be noted that although the state definition is similar to that of a 0-1 knapsack, its transition rule is different from that of a 0-1 knapsack.

### Explanation[¶](#explanation_1 "Permanent link")

The trivial approach is, for the first $i$ items, to enumerate how many times each item is to be taken. This yields the following transition equation:

$$f\_{i, j} = \max\limits\_{k=0}^{\left\lfloor \frac{j}{w\_i} \right\rfloor}(f\_{i-1, j-k\cdot w\_i} + k\cdot v\_i)$$

The algorithm described can be implemented in $O(nW^2)$ as:

```
for (int i = 1; i <= n; i++)
  for (int j = 0; j <= W; j++)
    for (int k = 0; k * w[i] <= j; k++)
      f[i][j] = max(f[i][j], f[i-1][j - k * w[i]] + k * v[i]);
```

At the same time, it simplifies into a "flat" equation:

$$f\_{i, j} = \max(f\_{i-1, j},f\_{i, j-w\_i} + v\_i)$$

The reason this works is that $f\_{i, j-w\_i}$ has already been updated by $f\_{i, j-2\cdot w\_i}$ and so on.

Similar to the 0-1 knapsack, we can remove the first dimension to optimize the space complexity. This gives us the same transition rule as the 0-1 knapsack.

$$f\_j \gets \max(f\_j, f\_{j-w\_i}+v\_i)$$

The rule is identical, but it must now be executed in the **increasing** order of $j$, which is the only difference between the two problems in this form.
Going upwards, $f\_{j-w\_i}$ has already been updated for item $i$, so it corresponds to $f\_{i,j-w\_i}$ and the item may be taken again; going downwards it would still correspond to $f\_{i-1,j-w\_i}$ and each item could be taken at most once.

### Implementation[¶](#implementation_1 "Permanent link")

The algorithm described can be implemented in $O(nW)$ as:

```
for (int i = 1; i <= n; i++)
  for (int j = w[i]; j <= W; j++)
    f[j] = max(f[j], f[j - w[i]] + v[i]);
```

Despite having the same transition rule, the code above is incorrect for 0-1 knapsack.

Observing the code carefully, we see that for the currently processed item $i$ and the current state $f\_{i,j}$,
when $j\geqslant w\_{i}$, $f\_{i,j}$ will be affected by $f\_{i,j-w\_{i}}$.
This is equivalent to being able to put item $i$ into the backpack multiple times, which is consistent with the complete knapsack problem and not the 0-1 knapsack problem.

## Multiple Knapsack[¶](#multiple-knapsack "Permanent link")

Multiple knapsack is also a variant of the 0-1 knapsack. The main difference is that there are $k\_i$ of each item instead of just $1$.

### Explanation[¶](#explanation_2 "Permanent link")

A very simple idea is: "choose each item $k\_i$ times" is equivalent to "$k\_i$ of the same item is selected one by one". Thus converting it to a 0-1 knapsack model, which can be described by the transition function:

$$f\_{i, j} = \max\_{k=0}^{k\_i}(f\_{i-1,j-k\cdot w\_i} + k\cdot v\_i)$$

The time complexity of this process is $O(W\sum\limits\_{i=1}^{n}k\_i)$

### Binary Grouping Optimization[¶](#binary-grouping-optimization "Permanent link")

We still consider converting the multiple knapsack model into a 0-1 knapsack model for optimization. The time complexity $O(Wn)$ can not be further optimized with the approach above, so we focus on the $O(\sum k\_i)$ component.

Let $A\_{i, j}$ denote the $j^{th}$ item split from the $i^{th}$ item. In the trivial approach discussed above, $A\_{i, j}$ represents the same item for all $j \leq k\_i$. The main reason for our low efficiency is that we are doing a lot of repetitive work. For example, consider selecting $\{A\_{i, 1},A\_{i, 2}\}$, and selecting $\{A\_{i, 2}, A\_{i, 3}\}$. These two situations are completely equivalent. Thus, optimizing the splitting method will greatly reduce the time complexity.

The grouping is made more efficient by using binary grouping.

Specifically, $A\_{i, j}$ holds $2^j$ individual items ($j\in[0,\lfloor \log\_2(k\_i+1)\rfloor-1]$).If $k\_i + 1$ is not an integer power of $2$, another bundle of size $k\_i-(2^{\lfloor \log\_2(k\_i+1)\rfloor}-1)$ is used to make up for it.

Through the above splitting method, it is possible to obtain any sum of $\leq k\_i$ items by selecting a few $A\_{i, j}$'s. After splitting each item in the described way, it is sufficient to use the 0-1 knapsack method to solve the new formulation of the problem.

This optimization gives us a time complexity of $O(W\sum\limits\_{i=1}^{n}\log k\_i)$.

### Implementation[¶](#implementation_2 "Permanent link")

```
index = 0;
for (int i = 1; i <= n; i++) {
  int c = 1, p, h, k;
  cin >> p >> h >> k;
  while (k > c) {
    k -= c;
    list[++index].w = c * p;
    list[index].v = c * h;
    c *= 2;
  }
  list[++index].w = p * k;
  list[index].v = h * k;
}
```

### Monotone Queue Optimization[¶](#monotone-queue-optimization "Permanent link")

In this optimization, we aim to convert the knapsack problem into a [maximum queue](https://cp-algorithms.com/data_structures/stack_queue_modification.html) one.

For convenience of description, let $g\_{x, y} = f\_{i, x \cdot w\_i + y} ,\space g'\_{x, y} = f\_{i-1, x \cdot w\_i + y}$. Then the transition rule can be written as:

$$g\_{x, y} = \max\_{k=0}^{k\_i}(g'\_{x-k, y} + v\_i \cdot k)$$

Further, let $G\_{x, y} = g'\_{x, y} - v\_i \cdot x$. Then the transition rule can be expressed as:

$$g\_{x, y} \gets \max\_{k=0}^{k\_i}(G\_{x-k, y}) + v\_i \cdot x$$

This transforms into a classic monotone queue optimization form. $G\_{x, y}$ can be calculated in $O(1)$, so for a fixed $y$, we can calculate $g\_{x, y}$ in $O(\lfloor \frac{W}{w\_i} \rfloor)$ time.
Therefore, the complexity of finding all $g\_{x, y}$ is $O(\lfloor \frac{W}{w\_i} \rfloor) \times O(w\_i) = O(W)$.
In this way, the total complexity of the algorithm is reduced to $O(nW)$.

## Mixed Knapsack[¶](#mixed-knapsack "Permanent link")

The mixed knapsack problem involves a combination of the three problems described above. That is, some items can only be taken once, some can be taken infinitely, and some can be taken at most $k$ times.

The problem may seem daunting, but as long as you understand the core ideas of the previous knapsack problems and combine them together, you can do it. The pseudo code for the solution is as:

```
for (each item) {
  if (0-1 knapsack)
    Apply 0-1 knapsack code;
  else if (complete knapsack)
    Apply the complete knapsack code;
  else if (multiple knapsack)
    Apply multiple knapsack code;
}
```

## Practise Problems[¶](#practise-problems "Permanent link")

- [Atcoder: Knapsack-1](https://atcoder.jp/contests/dp/tasks/dp_d)
- [Atcoder: Knapsack-2](https://atcoder.jp/contests/dp/tasks/dp_e)
- [LeetCode - 494. Target Sum](https://leetcode.com/problems/target-sum)
- [LeetCode - 416. Partition Equal Subset Sum](https://leetcode.com/problems/partition-equal-subset-sum)
- [LeetCode - 474. Ones and Zeroes](https://leetcode.com/problems/ones-and-zeroes)
- [CSES: Book Shop II](https://cses.fi/problemset/task/1159)
- [DMOJ: Knapsack-3](https://dmoj.ca/problem/knapsack)
- [DMOJ: Knapsack-4](https://dmoj.ca/problem/knapsack4)

Contributors:

- [OverRancid](https://github.com/OverRancid "OverRancid") (82.56%)
- [rickyssj2](https://github.com/rickyssj2 "rickyssj2") (11.79%)
- [adamant-pwn](https://github.com/adamant-pwn "adamant-pwn") (3.59%)
- [Ahmed-Salah-Marouf](https://github.com/Ahmed-Salah-Marouf "Ahmed-Salah-Marouf") (1.03%)
- [tmvalijib24](https://github.com/tmvalijib24 "tmvalijib24") (0.51%)
- [virinci](https://github.com/virinci "virinci") (0.51%)
