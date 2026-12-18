---
title: "Binary search ¶"
source: "CP-Algorithms"
source_url: "https://cp-algorithms.com/num_methods/binary_search.html"
category: "searching"
license: "CC BY-SA 4.0"
---

# Binary search ¶

Source: https://cp-algorithms.com/num_methods/binary_search.html

Original content from CP-Algorithms, licensed under
CC BY-SA 4.0. Extracted and converted to Markdown by AceCode.

---

Last update: September 19, 2026 Created: June 3, 2022 
[Original](../tags.html#tag:original)

# Binary search[¶](#binary-search "Permanent link")

**Binary search** is a method that allows for quicker search of something by splitting the search interval into two. Its most common application is searching values in sorted arrays, however the splitting idea is crucial in many other typical tasks.

## Search in sorted arrays[¶](#search-in-sorted-arrays "Permanent link")

The most typical problem that leads to the binary search is as follows. You're given a sorted array $A\_0 \leq A\_1 \leq \dots \leq A\_{n-1}$, check if $k$ is present within the sequence. The simplest solution would be to check every element one by one and compare it with $k$ (a so-called linear search). This approach works in $O(n)$, but doesn't utilize the fact that the array is sorted.

![](https://upload.wikimedia.org/wikipedia/commons/8/83/Binary_Search_Depiction.svg)
  
*Binary search of the value $7$ in an array*.
  
*The [image](https://commons.wikimedia.org/wiki/File:Binary_Search_Depiction.svg) by [AlwaysAngry](https://commons.wikimedia.org/wiki/User:AlwaysAngry) is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.en)* license.

Now assume that we know two indices $L < R$ such that $A\_L \leq k \leq A\_R$. Because the array is sorted, we can deduce that $k$ either occurs among $A\_L, A\_{L+1}, \dots, A\_R$ or doesn't occur in the array at all. If we pick an arbitrary index $M$ such that $L < M < R$ and check whether $k$ is less or greater than $A\_M$. We have two possible cases:

1. $A\_L \leq k \leq A\_M$. In this case, we reduce the problem from $[L, R]$ to $[L, M]$;
2. $A\_M \leq k \leq A\_R$. In this case, we reduce the problem from $[L, R]$ to $[M, R]$.

When it is impossible to pick $M$, that is, when $R = L + 1$, we directly compare $k$ with $A\_L$ and $A\_R$. Otherwise we would want to pick $M$ in such manner that it reduces the active segment to a single element as quickly as possible *in the worst case*.

Since in the worst case we will always reduce to larger segment of $[L, M]$ and $[M, R]$. Thus, in the worst case scenario the reduction would be from $R-L$ to $\max(M-L, R-M)$. To minimize this value, we should pick $M \approx \frac{L+R}{2}$, then

$$
M-L \approx \frac{R-L}{2} \approx R-M.
$$

In other words, from the worst-case scenario perspective it is optimal to always pick $M$ in the middle of $[L, R]$ and split it in half. Thus, the active segment halves on each step until it becomes of size $1$. So, if the process needs $h$ steps, in the end it reduces the difference between $R$ and $L$ from $R-L$ to $\frac{R-L}{2^h} \approx 1$, giving us the equation $2^h \approx R-L$.

Taking $\log\_2$ on both sides, we get $h \approx \log\_2(R-L) \in O(\log n)$.

Logarithmic number of steps is drastically better than that of linear search. For example, for $n \approx 2^{20} \approx 10^6$ you'd need to make approximately a million operations for linear search, but only around $20$ operations with the binary search.

### Lower bound and upper bound[¶](#lower-bound-and-upper-bound "Permanent link")

It is often convenient to find the position of the first element that is greater or equal than $k$ (called the lower bound of $k$ in the array) or the position of the first element that is greater than $k$ (called the upper bound of $k$) rather than the exact position of the element.

Together, lower and upper bounds produce a possibly empty half-interval of the array elements that are equal to $k$. To check whether $k$ is present in the array it's enough to find its lower bound and check if the corresponding element equates to $k$.

### Implementation[¶](#implementation "Permanent link")

The explanation above provides a rough description of the algorithm. For the implementation details, we'd need to be more precise.

We will maintain a pair $L < R$ such that $A\_L \leq k < A\_R$. Meaning that the active search interval is $[L, R)$. We use half-interval here instead of a segment $[L, R]$ as it turns out to require less corner case work.

When $R = L+1$, we can deduce from definitions above that $R$ is the upper bound of $k$. It is convenient to initialize $R$ with past-the-end index, that is $R=n$ and $L$ with before-the-beginning index, that is $L=-1$. It is fine as long as we never evaluate $A\_L$ and $A\_R$ in our algorithm directly, formally treating it as $A\_L = -\infty$ and $A\_R = +\infty$.

Finally, to be specific about the value of $M$ we pick, we will stick with $M = \lfloor \frac{L+R}{2} \rfloor$.

Then the implementation could look like this:

```
... // a sorted array is stored as a[0], a[1], ..., a[n-1]
int l = -1, r = n;
while (r - l > 1) {
    int m = (l + r) / 2;
    if (k < a[m]) {
        r = m; // a[l] <= k < a[m] <= a[r]
    } else {
        l = m; // a[l] <= a[m] <= k < a[r]
    }
}
```

During the execution of the algorithm, we never evaluate neither $A\_L$ nor $A\_R$, as $L < M < R$. In the end, $L$ will be the index of the last element that is not greater than $k$ (or $-1$ if there is no such element) and $R$ will be the index of the first element larger than $k$ (or $n$ if there is no such element).

**Note.** Calculating `m` as `m = (r + l) / 2` can lead to overflow if `l` and `r` are two positive integers, and this error lived about 9 years in JDK as described in the [blogpost](https://ai.googleblog.com/2006/06/extra-extra-read-all-about-it-nearly.html). Some alternative approaches include e.g. writing `m = l + (r - l) / 2` which always works for positive integer `l` and `r`, but might still overflow if `l` is a negative number. If you use C++20, it offers an alternative solution in the form of `m = std::midpoint(l, r)` which always works correctly.

## Search on arbitrary predicate[¶](#search-on-arbitrary-predicate "Permanent link")

Let $f : \{0,1,\dots, n-1\} \to \{0, 1\}$ be a boolean function defined on $0,1,\dots,n-1$ such that it is monotonously increasing, that is

$$
f(0) \leq f(1) \leq \dots \leq f(n-1).
$$

The binary search, the way it is described above, finds the partition of the array by the predicate $f(M)$, holding the boolean value of $k < A\_M$ expression.
It is possible to use arbitrary monotonous predicate instead of $k < A\_M$. It is particularly useful when the computation of $f(k)$ requires too much time to actually compute it for every possible value.
In other words, binary search finds the unique index $L$ such that $f(L) = 0$ and $f(R)=f(L+1)=1$ if such a *transition point* exists, or gives us $L = n-1$ if $f(0) = \dots = f(n-1) = 0$ or $L = -1$ if $f(0) = \dots = f(n-1) = 1$.

Proof of correctness supposing a transition point exists, that is $f(0)=0$ and $f(n-1)=1$: The implementation maintains the *loop invariant* $f(l)=0, f(r)=1$. When $r - l > 1$, the choice of $m$ means $r-l$ will always decrease. The loop terminates when $r - l = 1$, giving us our desired transition point.

```
... // f(i) is a boolean function such that f(0) <= ... <= f(n-1)
int l = -1, r = n;
while (r - l > 1) {
    int m = (l + r) / 2;
    if (f(m)) {
        r = m; // 0 = f(l) < f(m) = 1
    } else {
        l = m; // 0 = f(m) < f(r) = 1
    }
}
```

### Binary search on the answer[¶](#binary-search-on-the-answer "Permanent link")

Such situation often occurs when we're asked to compute some value, but we're only capable of checking whether this value is at least $i$. For example, you're given an array $a\_1,\dots,a\_n$ and you're asked to find the maximum floored average sum

$$
\left \lfloor \frac{a\_l + a\_{l+1} + \dots + a\_r}{r-l+1} \right\rfloor
$$

among all possible pairs of $l,r$ such that $r-l \geq x$. One of simple ways to solve this problem is to check whether the answer is at least $\lambda$, that is if there is a pair $l, r$ such that the following is true:

$$
\frac{a\_l + a\_{l+1} + \dots + a\_r}{r-l+1} \geq \lambda.
$$

Equivalently, it rewrites as

$$
(a\_l - \lambda) + (a\_{l+1} - \lambda) + \dots + (a\_r - \lambda) \geq 0,
$$

so now we need to check whether there is a subarray of a new array $a\_i - \lambda$ of length at least $x+1$ with non-negative sum, which is doable with some prefix sums.

## Continuous search[¶](#continuous-search "Permanent link")

Let $f : \mathbb R \to \mathbb R$ be a real-valued function that is continuous on a segment $[L, R]$.

Without loss of generality assume that $f(L) \leq f(R)$. From [intermediate value theorem](https://en.wikipedia.org/wiki/Intermediate_value_theorem) it follows that for any $y \in [f(L), f(R)]$ there is $x \in [L, R]$ such that $f(x) = y$. Note that, unlike previous paragraphs, the function is *not* required to be monotonous.

The value $x$ could be approximated up to $\pm\delta$ in $O\left(\log \frac{R-L}{\delta}\right)$ time for any specific value of $\delta$. The idea is essentially the same, if we take $M \in (L, R)$ then we would be able to reduce the search interval to either $[L, M]$ or $[M, R]$ depending on whether $f(M)$ is larger than $y$. One common example here would be finding roots of odd-degree polynomials.

For example, let $f(x)=x^3 + ax^2 + bx + c$. Then $f(L) \to -\infty$ and $f(R) \to +\infty$ with $L \to -\infty$ and $R \to +\infty$. Which means that it is always possible to find sufficiently small $L$ and sufficiently large $R$ such that $f(L) < 0$ and $f(R) > 0$. Then, it is possible to find with binary search arbitrarily small interval containing $x$ such that $f(x)=0$.

## Search with powers of 2[¶](#search-with-powers-of-2 "Permanent link")

Another noteworthy way to do binary search is, instead of maintaining an active segment, to maintain the current pointer $i$ and the current power $k$. The pointer starts at $i=L$ and then on each iteration one tests the predicate at point $i+2^k$. If the predicate is still $0$, the pointer is advanced from $i$ to $i+2^k$, otherwise it stays the same, then the power $k$ is decreased by $1$.

This paradigm is widely used in tasks around trees, such as finding lowest common ancestor of two vertices or finding an ancestor of a specific vertex that has a certain height. It could also be adapted to e.g. find the $k$-th non-zero element in a Fenwick tree.

## Parallel Binary Search[¶](#parallel-binary-search "Permanent link")

When we are faced with multiple queries that can each be solved with a binary search, it is sometimes too slow to solve them one by one. Parallel Binary Search is a technique that allows us to solve all of these queries simultaneously, often leading to a significant performance improvement. The main idea is to perform the binary search for all queries at the same time (in parallel), step by step. This is particularly effective when the check function for the binary search is costly and can be optimized by processing queries in batches.

Consider a scenario where we have $Q$ queries, and for each query $q$, we need to find the smallest value $x$ that satisfies a certain condition $P(q, x)$. If $P(q, x)$ is monotonic on $x$, we can use binary search for each query. This would result in a total complexity of $O(Q \cdot \log(range) \cdot T\_{check})$, where $T\_{check}$ is the time to evaluate $P(q, x)$.

Parallel binary search optimizes this by changing the order of operations. Instead of processing each query independently, we process all queries simultaneously, step by step. In each step of the binary search, we compute the middle points $m\_i$ for all queries and group the queries by their middle point. This is particularly powerful if the check function $P(q, x)$ has a structure that allows for efficient batching or updates.

Specifically, the major performance gain comes from two scenarios:

1. **Batching expensive checks:** If multiple queries need to check the same value $m$ in a given step, we can perform the expensive part of the check only once and reuse the result.
2. **Efficiently updatable checks:** Often, the check for a value $m$ (e.g., "process the first $m$ events") can be performed much faster if we have already computed the state for $m-1$. By processing the check values $m$ in increasing order, we can update the state from one check to the next, instead of recomputing from scratch each time. This is a very common pattern in problems involving time or a sequence of updates.

This "offline" processing of queries, where we collect all queries and answer them together in a way that is convenient for our data structures, is the core idea behind parallel binary search.

### Implementation[¶](#implementation_1 "Permanent link")

Imagine that we want to answer $Z$ queries about the index of the largest value less than or equal to some $X\_i$ (for $i=1,2,\ldots,Z$) in a sorted 0-indexed array $A$. Naturally, each query can be answered using binary search.

Specifically, let us consider the following array $A = [1,3,5,7,9,9,13,15]$
with queries: $X = [8,11,4,5]$. We can use binary search for each query sequentially.

| Query | $ X\_1 = 8 $ | $ X\_2 = 11 $ | $ X\_3 = 4 $ | $ X\_4 = 5 $ |
| --- | --- | --- | --- | --- |
| **Step 1** | Answer in $[0,8)$   Check $ A\_4 $   $ X\_1 < A\_4 = 9 $ | Answer in $[0,8)$   Check $ A\_4 $   $ X\_2 \geq A\_4 = 9 $ | Answer in $[0,8)$   Check $ A\_4 $   $ X\_3 < A\_4 = 9 $ | Answer in $[0,8)$   Check $ A\_4 $   $ X\_4 < A\_4 = 9 $ |
| **Step 2** | Answer in $[0,4)$   Check $ A\_2 $   $ X\_1 \geq A\_2 = 5 $ | Answer in $[4,8)$   Check $ A\_6 $   $ X\_2 < A\_6 = 13 $ | Answer in $[0,4)$   Check $ A\_2 $   $ X\_3 < A\_2 = 5 $ | Answer in $[0,4)$   Check $ A\_2 $   $ X\_4 \geq A\_2 = 5 $ |
| **Step 3** | Answer in $[2,4)$   Check $ A\_3 $   $ X\_1 \geq A\_3 = 7 $ | Answer in $[4,6)$   Check $ A\_5 $   $ X\_2 \geq A\_5 = 9 $ | Answer in $[0,2)$   Check $ A\_1 $   $ X\_3 \geq A\_1 = 3 $ | Answer in $[2,4)$   Check $ A\_3 $   $ X\_4 < A\_3 = 7 $ |
| **Step 4** | Answer in $[3,4)$   $ index = 3 $ | Answer in $[5,6)$   $ index = 5 $ | Answer in $[1,2)$   $ index = 1 $ | Answer in $[2,3)$   $ index = 2 $ |

We generally process this table by columns (queries), but notice that in each row we often repeat access to certain values of the array. To limit access to these values, we can process the table by rows (steps). This does not make huge difference in our small example problem (as we can access all elements in $O(1)$), but in more complex problems, where computing these values is more complicated, this might be essential to solve these problems efficiently. Moreover, note that we can arbitrarily choose the order in which we answer questions in a single row. Let us look at the code implementing this approach.

```
// Computes the index of the largest value in a sorted array A less than or equal to X_i for all i.
vector<int> parallel_binary_search(vector<int>& A, vector<int>& X) {
    int N = A.size();
    int Z = X.size();
    vector<int> l(Z, -1), r(Z, N);

    for (int step = 1; step <= ceil(log2(N + 1)); ++step) {
        // A vector of vectors to store indices of queries for each middle point.
        vector<vector<int>> m_to_queries(N);

        // Group queries by their middle point.
        for (int i = 0; i < Z; ++i) {
            if (l[i] < r[i] - 1) {
                int m = l[i] + (r[i] - l[i]) / 2;
                m_to_queries[m].push_back(i);
            }
        }

        // Process each group of queries.
        for (int m = 0; m < N; ++m) {
            if (m_to_queries[m].empty()) {
                continue;
            }
            for (int query : m_to_queries[m]) {
                if (X[query] < A[m]) {
                    r[query] = m;
                } else {
                    l[query] = m;
                }
            }
        }
    }
    return l;
}
```

Example Solution: Meteors

A pretty well known problem using this method is called "Meteors", and is listed in the practice problems. We are given $N$ countries, and for each country, a target number of meteors to collect. We are also given a sequence of $K$ meteor showers, each affecting a range of countries. The goal is to find, for each country, the earliest time (i.e., which meteor shower) they reach their target.

For a single country, we could binary search for the answer from $1$ to $K$. The check for a given time $t$ would involve summing up the meteors from the first $t$ showers for that country. A naive check takes $O(t)$ time, leading to an overall complexity of $O(K \log K)$ for one country, and $O(N \cdot K \log K)$ for all, which is too slow.

With parallel binary search, we search for the answer for all $N$ countries at once. In each of the $O(\log K)$ steps, we have a set of check values $t\_i$ for the countries. We can process these $t\_i$ in increasing order. To perform the check for time $t$, we can use a data structure like a Fenwick tree or a segment tree to maintain the meteor counts for all countries. When moving from checking time $t\_i$ to $t\_{i+1}$, we only need to add the effects of showers from $t\_i+1$ to $t\_{i+1}$ to our data structure. This "update" approach is much faster than recomputing from scratch. The total complexity becomes $O((N+K)\log N \log K)$.

## Practice Problems[¶](#practice-problems "Permanent link")

### Binary Search[¶](#binary-search_1 "Permanent link")

- [LeetCode - Find First and Last Position of Element in Sorted Array](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/)
- [LeetCode - Search Insert Position](https://leetcode.com/problems/search-insert-position/)
- [LeetCode - First Bad Version](https://leetcode.com/problems/first-bad-version/)
- [LeetCode - Valid Perfect Square](https://leetcode.com/problems/valid-perfect-square/)
- [LeetCode - Find Peak Element](https://leetcode.com/problems/find-peak-element/)
- [LeetCode - Search in Rotated Sorted Array](https://leetcode.com/problems/search-in-rotated-sorted-array/)
- [LeetCode - Find Right Interval](https://leetcode.com/problems/find-right-interval/)
- [Codeforces - Interesting Drink](https://codeforces.com/problemset/problem/706/B/)
- [Codeforces - Magic Powder - 1](https://codeforces.com/problemset/problem/670/D1)
- [Codeforces - Another Problem on Strings](https://codeforces.com/problemset/problem/165/C)
- [Codeforces - Frodo and pillows](https://codeforces.com/problemset/problem/760/B)
- [Codeforces - GukiZ hates Boxes](https://codeforces.com/problemset/problem/551/C)
- [Codeforces - Enduring Exodus](https://codeforces.com/problemset/problem/645/C)
- [Codeforces - Chip 'n Dale Rescue Rangers](https://codeforces.com/problemset/problem/590/B)
- [Codeforces - Points on Line](https://codeforces.com/problemset/problem/251/A)

### Parallel Binary Search[¶](#parallel-binary-search_1 "Permanent link")

- [Szkopul - Meteors](https://szkopul.edu.pl/problemset/problem/7JrCYZ7LhEK4nBR5zbAXpcmM/site/?key=statement)
- [AtCoder - Stamp Rally](https://atcoder.jp/contests/agc002/tasks/agc002_d)

Contributors:

- [Oleksandr Kulkov](# "Oleksandr Kulkov") (52.08%)
- [FamALouiz](https://github.com/FamALouiz "FamALouiz") (40.83%)
- [adamant-pwn](https://github.com/adamant-pwn "adamant-pwn") (1.67%)
- [jxu](https://github.com/jxu "jxu") (1.25%)
- [iAngkur](https://github.com/iAngkur "iAngkur") (1.25%)
- [konstantinosalatzas](https://github.com/konstantinosalatzas "konstantinosalatzas") (0.83%)
- [Draac0](https://github.com/Draac0 "Draac0") (0.42%)
- [RomanSteinberg](https://github.com/RomanSteinberg "RomanSteinberg") (0.42%)
- [jakobkogler](https://github.com/jakobkogler "jakobkogler") (0.42%)
- [mbordia-eightfold](https://github.com/mbordia-eightfold "mbordia-eightfold") (0.42%)
- [twfksh](https://github.com/twfksh "twfksh") (0.42%)
