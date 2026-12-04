# Compression Algorithms & Complexity Analysis

My final project for Introduction to Algorithms and Complexity at UMKC: lossless compression algorithms implemented from scratch in Python, then compared both empirically and by asymptotic complexity. Every encoder has a matching decoder, every example is round-trip checked, and each function is annotated with its time and space complexity.

| Algorithm | Implementation |
|---|---|
| **Run-Length Encoding (RLE)** | Fixed-width run counts sized to the longest run, `b = ⌈log₂(M+1)⌉` |
| **RLE + Huffman** | Three variants: Huffman-coded characters, Huffman-coded run lengths, or both. The Huffman trees are built with a min-heap |
| **Static arithmetic coding** | Exact rational intervals (`fractions.Fraction`) built from the symbol frequencies |
| **Dynamic (adaptive) arithmetic coding** | Updates the frequency model after each symbol, so no frequency table has to be stored |
| **Predictive arithmetic coding** | A context model that predicts the next symbol from the previous one |
| **Finite-precision arithmetic coding** | A 32-bit integer coder with underflow (pending-bit) handling, which scales to real text |

The analysis runs in two parts:

1. **Binary A/B strings** (`AAABBAAA`, `BBBA`, `ABABABABABAB`) chosen to show where each method wins or loses: long runs favor RLE, skewed frequencies favor Huffman and static arithmetic, and alternating patterns favor the predictive model.
2. **Scaling to text**: a 32-symbol alphabet run on a sentence, a multi-line file, and a 10,000-character randomized sample (50,000 raw bits), comparing payload size and bits per symbol for each model.

## Running

```bash
python3 Algorithm_Final_Project/rle_huff_analysis.py
```

No dependencies; Python 3.10+ standard library only.

[`Algorithm_Final_Project/paper_examples/`](Algorithm_Final_Project/paper_examples) splits the A/B portion of the analysis into numbered snippets, with notes, as used in the written paper.
