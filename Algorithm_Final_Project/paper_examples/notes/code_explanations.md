# Numbered Code Explanations

## 00 — Shared Setup

This section contains the setup and helper functions used by the rest of the
algorithms. We define the A/B alphabet, convert each character to a bit, count
symbol frequencies, and provide functions for converting arithmetic-coding
intervals into binary strings. It also contains the shared Huffman codebook and
output-formatting functions. Keeping these tools together allows the later
sections to focus on the actual compression algorithms.

## 01 — Run-Length Encoding

This section implements the base run-length encoding algorithm. The `RLE`
function scans the input and groups consecutive copies of the same character
into runs containing a character and a count. The encoder stores each character
using one bit and each run count using a fixed number of bits based on the
largest run. The decoder reads these pairs and repeats each character the
specified number of times to reconstruct the original input.

## 02 — RLE with Huffman Coding

This section combines run-length encoding with Huffman coding. The Huffman tree
assigns shorter codes to values that appear more frequently and longer codes to
values that appear less frequently. We test three versions: Huffman-coded
characters with fixed-width run counts, fixed-width characters with
Huffman-coded run counts, and Huffman coding for both values. The code also
prints the character frequencies, run-length frequencies, and codebooks needed
by the decoder.

## 03 — Static Arithmetic Coding

This section implements arithmetic coding using a static probability model. We
count the frequencies of A and B before encoding and use those frequencies to
divide the interval from 0 to 1 into proportional ranges. Every character
narrows the interval until the entire message is represented by one binary
value inside the final interval. Because the probabilities remain fixed, the
decoder must use the same frequency table and message length to recover the
input.

## 04 — Dynamic Arithmetic Coding

This section changes arithmetic coding so that the probability model updates
while the message is processed. A and B both begin with a count of one so
neither character starts with a probability of zero. After a character is
encoded, its count increases, allowing the model to gradually learn which
symbols are more common. The decoder performs the same updates in the same
order, which allows it to reconstruct the message without receiving the
completed frequency table.

## 05 — Predictive Arithmetic Coding

This section uses the previous character to predict the probability of the next
character. Instead of maintaining only one frequency table, we maintain
separate tables for the beginning of the message, a previous A, and a previous
B. This allows the model to learn transition patterns such as A being followed
by B. It works especially well on predictable sequences such as
`ABABABABABAB`, even though that same sequence does not work well with RLE.

## 06 — Full Experiment

This section provides one function that runs every compression method on the
same input. It calls the base RLE, RLE-Huffman, static arithmetic, dynamic
arithmetic, and predictive arithmetic functions in order. This gives every
algorithm the same data and produces a consistent report, making their
compressed payload sizes and decoding results easier to compare. The reported
payload sizes do not include metadata stored separately for decoding.

## 07 — A/B Test Inputs

This section defines the three A/B inputs used in the smaller experiments.
`AAABBAAA` contains several repeated runs and helps demonstrate RLE and Huffman
coding. `BBBA` is a short input with an uneven character distribution that
demonstrates dynamic arithmetic coding. `ABABABABABAB` has no repeated runs,
but its strong transition pattern demonstrates the advantage of predictive
arithmetic coding. Running all algorithms on these different structures shows
that compression performance depends on the pattern in the data rather than
only its length.
