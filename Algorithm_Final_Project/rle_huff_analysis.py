from heapq import heappop, heappush, heapify
from fractions import Fraction
from math import ceil
from pathlib import Path
from random import Random

ALPHABET = "AB"
CHAR_TO_BITS_DICT = {"A": 0, "B": 1}
BITS_TO_CHAR_DICT = {bit: char for char, bit in CHAR_TO_BITS_DICT.items()}
BITS_PER_SYMBOL = 1
REPORT_WIDTH = 72

# n = number of characters in string
# r = number of runs
# M = maximum run length
# b = bits needed for runs = ceil(log(M + 1))
# k = number of characters in the universally used alphabet
# c = number of bits per character = ceil(logk)
# d = number of distinct runs

# Time: O(D) where D ~ ceil(-logw)
def interval_to_bits(low, high):
    places = 1
    
    while True:
        denominator = 2 ** places
        numerator = ceil(low * denominator)
        
        if numerator < high * denominator:
            return f'{numerator:0{places}b}'
        places += 1
    
# Time: O(B) where B is the amount of bits in the passed param
def bits_to_interval(bit_str):
    numerator = int(bit_str, 2)
    denominator = 2 ** len(bit_str)
    return Fraction(numerator, denominator)

# Time: O(nk)
# Size: O(k)
def find_char_weights(A):
    weights = {}
    for char in ALPHABET:
        weights[char] = A.count(char)
    return weights


def raw_bit_length(A):
    return len(A) * BITS_PER_SYMBOL


def format_text(data):
    return ''.join(data)


def print_report_heading(title):
    print(f'\n{"=" * REPORT_WIDTH}')
    print(title)
    print(f'{"=" * REPORT_WIDTH}')


def print_section_heading(title):
    print(f'\n{title}')
    print('-' * len(title))


def print_field(label, value):
    print(f'{label:<28}: {value}')


def format_runs(payload_list):
    return ', '.join(f'{char}×{count}' for char, count in payload_list)


def print_huffman_metadata(payload_list, weights_char, weights_run,
                           char_codes, run_codes, bits_runs):
    print_section_heading('Stored Huffman Decoder Metadata')
    if not payload_list:
        print('No runs or codebooks are needed for an empty input.')
        return

    print_field('RLE runs', format_runs(payload_list))
    print_field('Fixed run-count width', f'{bits_runs} bit(s)')
    print('Character codebook')
    print('  symbol  frequency  code')
    for char in ALPHABET:
        print(f'  {char:^6}  {weights_char[char]:^9}  {char_codes[char]}')

    print('Run-length codebook')
    print('  length  frequency  code')
    for count in sorted(run_codes):
        print(f'  {count:^6}  {weights_run[count]:^9}  {run_codes[count]}')


def bits_needed(num):
    width = 1
    largest = 1
    while largest < num:
        width += 1
        largest = largest * 2 + 1
    return width


def codebook(node, path="", codebook_dict=None):
    if codebook_dict is None:
        codebook_dict = {}
    if not isinstance(node, tuple):
        codebook_dict[node] = path if path else "0"
    else:
        codebook(node[0], path + "0", codebook_dict)
        codebook(node[1], path + "1", codebook_dict)
    return codebook_dict

# Base RLE: 
#   Time: O(n + rb) -> O(n)
# Char and Run Huffman Tree RLE:
#   Time: O(nk) / O(n)

def RLE(A):
    weights_char = find_char_weights(A)
    weights_run = {}
    if len(A) == 0:
        return (0, [], weights_char, weights_run)
    l = []
    current_char = A[0]
    count = 1
    max_count = 1
    for i in range(1, len(A)):
        if A[i] == current_char:
            count += 1
        else:
            l.append((current_char, count))
            weights_run[count] = weights_run.get(count, 0) + 1
            current_char = A[i]
            count = 1
        if max_count < count:
            max_count = count
    l.append((current_char, count))
    weights_run[count] = weights_run.get(count, 0) + 1

    return (max_count, l, weights_char, weights_run)

# Time: O(n + rb)
# Space: O(r[c + b])
def encode(A):
    max_count, payload_list, _, _ = RLE(A)
    bits_runs = bits_needed(max_count)

    payload = ''
    for char, count in payload_list:
        payload += f'{CHAR_TO_BITS_DICT[char]}{count:0{bits_runs}b}'
    return payload, bits_runs

# Time: O(r + n) 
# Note: Loop through B with step b + c => B/(b+c) = r(b+c)/(b+c) = r; +n writes
# Space: O(n) (output space included)
#        O(1) (not included)
def decode(payload, bits_runs):
    decrypt_str = ''
    for i in range(0, len(payload), bits_runs + BITS_PER_SYMBOL):
        symbol_bits = payload[i:i + BITS_PER_SYMBOL]
        count_bits = payload[i + BITS_PER_SYMBOL:i + BITS_PER_SYMBOL + bits_runs]
        symbol = BITS_TO_CHAR_DICT[int(symbol_bits, 2)]
        count = int(count_bits, 2)
        decrypt_str += symbol * count

    return decrypt_str


def run_rle(A):
    bits_str, bits_runs = encode(A)
    decrypted_str = decode(bits_str, bits_runs)
    source_text = format_text(A)
    print_report_heading('Run-Length Encoding (RLE)')
    print_field('Original text', source_text)
    print_field('Original size', f'{raw_bit_length(A)} bits')
    print_field('Run-count width', f'{bits_runs} bit(s)')
    print_section_heading('Encoded Payload')
    print_field('Bit string', bits_str)
    print_field('Payload size', f'{len(bits_str)} bits')
    print_section_heading('Decoding Check')
    print_field('Decoded text', decrypted_str)
    print_field('Round trip', 'passed' if decrypted_str == source_text else 'failed')

# Bc = number of encoded bits for character tree
#    = summation from i = 1 to r of lc(mi) + b 
#       where lc(xi) is the varying bit length for each character

# Br = number of encoded bits for run tree
#    = summation from i = 1 to r of c + lr(mi)
#       where lr(mi) is the varying bit length for each run

# Bb = number of encoded bits for both the run and character tree
#    = summation from i = 1 to r of lc(xi) + lr(mi)



# Time: O(klogk) / O(dlogd)(tree method you get k-1 merges * logk insertions) 
# Space: O(k) / O(d) (k-1 + k space)
def huffman_tree(weights):
    heap = [(weights[s], i, s) for i, s in enumerate(weights)]
    heapify(heap)
    serial = len(heap)
    while len(heap) > 1:
        a, _, left = heappop(heap)
        b, _, right = heappop(heap)
        heappush(heap, (a + b, serial, (left, right)))
        serial += 1
    return heap[0][2]

# RLE Character Huffman Tree Model
# Time: O(nk + klogk + Bc)
#   nk: time for RLE
#   klogk: time for Huffman tree
#   Bc: Encoded bit lengths for character tree

# RLE Run:
#   Time: O(n + dlogd + Br)
#   Space: O(d + Br)

# RLE Both:
#   Time: O(nk + klogk + dlogd + Bb)
#   Space: O(k + d + Bb)
def encode_huffman(A):
    max_count, payload_list, weights_char, weights_run = RLE(A)
    payload_char = ''
    payload_run = ''
    payload_both = ''
    bits_runs = bits_needed(max_count)
    if not payload_list:
        return '', '', '', {}, {}, bits_runs

    huff_tree_char = huffman_tree(weights_char)
    huff_tree_run = huffman_tree(weights_run)
    huff_codebook_char = codebook(huff_tree_char)
    huff_codebook_run = codebook(huff_tree_run)

    for char, count in payload_list:
        payload_char += f'{huff_codebook_char[char]}{count:0{bits_runs}b}'
        payload_run += f'{CHAR_TO_BITS_DICT[char]}{huff_codebook_run[count]}'
        payload_both += f'{huff_codebook_char[char]}{huff_codebook_run[count]}'

    return payload_char, payload_run, payload_both, huff_codebook_char, huff_codebook_run, bits_runs


# Time: O(k + Bc + n)
# Space: O(k + n)
def char_output(char_bin, char_codebook, bits_runs):
    decrypt_char_codebook = {v: k for k, v in char_codebook.items()}
    char_out = ''
    pass_str = ''
    i = 0
    while i < len(char_bin):
        key = pass_str + char_bin[i]
        if key in decrypt_char_codebook:
            run_str = char_bin[i + 1:i + 1 + bits_runs]
            char_out += decrypt_char_codebook[key] * int(run_str, 2)
            i += bits_runs + 1
            pass_str = ''
        else:
            pass_str += char_bin[i]
            i += 1

    return char_out

# Time: O(d + Br + n)
# Space: O(d + n)
def run_output(run_bin, run_codebook):
    decrypt_run_codebook = {v: k for k, v in run_codebook.items()}
    run_out = ''
    i = 0
    while i < len(run_bin):
        char_i = BITS_TO_CHAR_DICT[int(run_bin[i], 2)]
        i += 1
        pass_str = ''
        run_num = 0
        while run_num == 0:
            pass_str += run_bin[i]
            i += 1
            if pass_str in decrypt_run_codebook:
                run_num = decrypt_run_codebook[pass_str]
        run_out += char_i * run_num
    return run_out

# Time: O(k + d + Bb + n)
# Space: O(k + d + n)
def both_output(both_bin, char_codebook, run_codebook):
    decrypt_char_codebook = {v: k for k, v in char_codebook.items()}
    decrypt_run_codebook = {v: k for k, v in run_codebook.items()}
    both_out = ''
    i = 0
    while i < len(both_bin):
        run_num = 0
        char_str = ''
        pass_str_run = ''
        pass_str_char = ''
        while char_str == '':
            pass_str_char += both_bin[i]
            i += 1
            if pass_str_char in decrypt_char_codebook:
                char_str = decrypt_char_codebook[pass_str_char]

        while run_num == 0:
            pass_str_run += both_bin[i]
            i += 1
            if pass_str_run in decrypt_run_codebook:
                run_num = decrypt_run_codebook[pass_str_run]

        both_out += char_str * run_num

    return both_out

# Times above
def decode_huffman(bits_tuple, huff_char_codebook, huff_run_codebook, bits_runs):
    char_huff_bin = bits_tuple[0]
    run_huff_bin = bits_tuple[1]
    both_huff_bin = bits_tuple[2]

    char_out = char_output(char_huff_bin, huff_char_codebook, bits_runs)
    run_out = run_output(run_huff_bin, huff_run_codebook)
    both_out = both_output(both_huff_bin, huff_char_codebook, huff_run_codebook)

    return (char_out, run_out, both_out)


def run_rle_huff(A):
    char_bits, run_bits, both_bits, char_codes, run_codes, bits_runs = encode_huffman(A)
    encoded = (char_bits, run_bits, both_bits)
    decoded = decode_huffman(encoded, char_codes, run_codes, bits_runs)
    _, payload_list, weights_char, weights_run = RLE(A)
    source_text = format_text(A)
    print_report_heading('RLE with Huffman Coding')
    print_field('Original text', source_text)
    print_field('Original size', f'{raw_bit_length(A)} bits')
    print_huffman_metadata(payload_list, weights_char, weights_run,
                           char_codes, run_codes, bits_runs)
    print('\nPayload bit counts exclude the displayed decoder metadata.')

    print_section_heading('Character Huffman + Fixed-Width Run Counts')
    print_field('Bit string', encoded[0])
    print_field('Payload size', f'{len(encoded[0])} bits')
    print_field('Decoded text', decoded[0])
    print_field('Round trip', 'passed' if decoded[0] == source_text else 'failed')

    print_section_heading('Fixed-Width Characters + Run Huffman')
    print_field('Bit string', encoded[1])
    print_field('Payload size', f'{len(encoded[1])} bits')
    print_field('Decoded text', decoded[1])
    print_field('Round trip', 'passed' if decoded[1] == source_text else 'failed')

    print_section_heading('Character Huffman + Run Huffman')
    print_field('Bit string', encoded[2])
    print_field('Payload size', f'{len(encoded[2])} bits')
    print_field('Decoded text', decoded[2])
    print_field('Round trip', 'passed' if decoded[2] == source_text else 'failed')

# 

# Time: O(k)
# Space: O(k)
def build_prob_ranges(weights):
    ranges = {}
    start = 0
    
    for char, count in weights.items():
        end = start + count
        ranges[char] = (start, end)
        start = end
        
    return ranges, start

# Time: O(nk + D)[interval_to_bits(_,_) for D def]
# Space: O(k + Bs) where Bs is the length of bit_str
def encode_arithmetic(A):
    weights = find_char_weights(A)
    ranges, total = build_prob_ranges(weights)
    low = Fraction(0)
    high = Fraction(1)
    for char in A:
        start, end = ranges[char]
        width = high - low
        new_low = low + width * start / total
        new_high = low + width * end / total
        low, high = new_low, new_high
    
    bit_str = interval_to_bits(low, high)
    return bit_str, ranges, total

# Time: O(Bs + nk)
def decode_arithmetic(bit_str, ranges, total):
    low, high = Fraction(0), Fraction(1)
    frac = bits_to_interval(bit_str)
    out = ''
    for i in range(total):
        width = high - low
        
        for char, (start, end) in ranges.items():
            new_low = low + width * start / total
            new_high = low + width * end / total
            
            if new_low <= frac < new_high:
                out += char
                low, high = new_low, new_high
                break
    return out

def run_arithmetic(A):
    encoded, ranges, total = encode_arithmetic(A)
    decoded = decode_arithmetic(encoded, ranges, total)
    source_text = format_text(A)
    print_report_heading('Static Arithmetic Coding')
    print_field('Original text', source_text)
    print_field('Original size', f'{raw_bit_length(A)} bits')
    print_field('Model symbols', ', '.join(ranges))
    print_section_heading('Encoded Payload')
    print_field('Bit string', encoded)
    print_field('Payload size', f'{len(encoded)} bits')
    print_section_heading('Decoding Check')
    print_field('Decoded text', decoded)
    print_field('Round trip', 'passed' if decoded == source_text else 'failed')
        
# Time: O(nk + D)
# Space: O(k + Bd) where Bd is the encoded bit length of the dynamic arithmetic
def encode_dynamic_arithmetic(A):
    weights = {char: 1 for char in ALPHABET}
    low, high = Fraction(0), Fraction(1)
    
    
    for char in A:
        ranges, total = build_prob_ranges(weights)
        start, end = ranges[char]
        width = high - low
        low, high = low + width * start / total, low + width * end / total
        
        weights[char] += 1
    bit_str = interval_to_bits(low, high)
    return bit_str, len(A)

# Time: O(nk + Bd)
def decode_dynamic_arithmetic(bit_str, total):
    low = Fraction(0)
    high = Fraction(1)
    frac = bits_to_interval(bit_str)
    out = ''
    weights = {char: 1 for char in ALPHABET}
    for i in range(total):
        ranges, total = build_prob_ranges(weights)
        for char, (start, end) in ranges.items():
            width = high - low
            new_low = low + width * start / total
            new_high = low + width * end / total
                        
            if new_low <= frac < new_high:
                out += char
                low, high = new_low, new_high
                weights[char] += 1
                break
    return out

def run_dynamic_arithmetic(A):
    encoded, total = encode_dynamic_arithmetic(A)
    decoded = decode_dynamic_arithmetic(encoded, total)
    source_text = format_text(A)
    print_report_heading('Dynamic Arithmetic Coding')
    print_field('Original text', source_text)
    print_field('Original size', f'{raw_bit_length(A)} bits')
    print_field('Stored message length', total)
    print_section_heading('Encoded Payload')
    print_field('Bit string', encoded)
    print_field('Payload size', f'{len(encoded)} bits')
    print_section_heading('Decoding Check')
    print_field('Decoded text', decoded)
    print_field('Round trip', 'passed' if decoded == source_text else 'failed')
    

# Time: O(nk + Bp)
# Space: O(k^2 + Bp) where Bp is the encoded bit length
def encode_predictive(A):
    weights = {previous: {char: 1 for char in ALPHABET} for previous in [None, *ALPHABET]}
    previous = None
    low, high = Fraction(0), Fraction(1)
    
    for char in A: 
        ranges, total = build_prob_ranges(weights[previous])
        start, end = ranges[char]
        width = high - low
        low, high = low + width * start / total, low + width * end / total
        
        weights[previous][char] += 1
        previous = char
        
    return interval_to_bits(low, high), len(A)

# Time: O(nk + Bp)
def decode_predictive(bit_str, total):
    weights = {previous: {char: 1 for char in ALPHABET} for previous in [None, *ALPHABET]}
    previous = None
    low, high = Fraction(0), Fraction(1)
    frac = bits_to_interval(bit_str)
    out = ''
    
    for i in range(total):
        ranges, total = build_prob_ranges(weights[previous])
        for char, (start, end) in ranges.items():
            width = high - low
            new_low, new_high = low + width * start / total, low + width * end / total
            
            if new_low <= frac < new_high:
                out += char
                low, high = new_low, new_high
                weights[previous][char] += 1
                previous = char
                break
    return out

def run_predictive(A):
    encoded, total = encode_predictive(A)
    decoded = decode_predictive(encoded, total)
    source_text = format_text(A)
    print_report_heading('Predictive Arithmetic Coding')
    print_field('Original text', source_text)
    print_field('Original size', f'{raw_bit_length(A)} bits')
    print_field('Stored message length', total)
    print_section_heading('Encoded Payload')
    print_field('Bit string', encoded)
    print_field('Payload size', f'{len(encoded)} bits')
    print_section_heading('Decoding Check')
    print_field('Decoded text', decoded)
    print_field('Round trip', 'passed' if decoded == source_text else 'failed')
        
    
def full_exp(A):
    print('Payload sizes exclude any decoder metadata stored separately.')
    run_rle(A)
    run_rle_huff(A)
    run_arithmetic(A)
    run_dynamic_arithmetic(A)
    run_predictive(A)
    

# ============================================================================
# LARGE-ALPHABET ARITHMETIC / PREDICTIVE EXAMPLES START HERE
#
# This separate section is for scaling the probability models from the binary
# alphabet above to ordinary lower-case text.  It intentionally does NOT call
# RLE or Huffman, because those earlier demonstrations use the fixed A/B
# alphabet and one-bit character representation.
# ============================================================================

TEXT_ALPHABET = "abcdefghijklmnopqrstuvwxyz ,.!?\n"
TEXT_BITS_PER_SYMBOL = 5  # ceil(log2(32)); TEXT_ALPHABET has 32 symbols.
TEXT_INDEX = {char: index for index, char in enumerate(TEXT_ALPHABET)}
ARITHMETIC_CODE_BITS = 32
ARITHMETIC_MAX = (1 << ARITHMETIC_CODE_BITS) - 1
ARITHMETIC_HALF = 1 << (ARITHMETIC_CODE_BITS - 1)
ARITHMETIC_FIRST_QUARTER = ARITHMETIC_HALF >> 1
ARITHMETIC_THIRD_QUARTER = ARITHMETIC_FIRST_QUARTER * 3


def find_text_char_weights(text):
    """Count every symbol in the separate 32-character text alphabet."""
    weights = {}
    for char in TEXT_ALPHABET:
        weights[char] = text.count(char)
    return weights


def encode_text_arithmetic(text):
    """Static arithmetic coding using TEXT_ALPHABET, not the binary alphabet."""
    weights = find_text_char_weights(text)
    ranges, total = build_prob_ranges(weights)
    low, high = Fraction(0), Fraction(1)

    for char in text:
        start, end = ranges[char]
        width = high - low
        low, high = low + width * start / total, low + width * end / total

    return interval_to_bits(low, high), ranges, total


def decode_text_arithmetic(bit_str, ranges, message_length):
    """Decode one static large-alphabet arithmetic-coded message."""
    low, high = Fraction(0), Fraction(1)
    point = bits_to_interval(bit_str)
    output = ''

    for _ in range(message_length):
        width = high - low
        for char, (start, end) in ranges.items():
            new_low = low + width * start / message_length
            new_high = low + width * end / message_length
            if new_low <= point < new_high:
                output += char
                low, high = new_low, new_high
                break

    return output


def encode_text_dynamic_arithmetic(text):
    """Dynamic arithmetic coding with one starting count per text symbol."""
    weights = {char: 1 for char in TEXT_ALPHABET}
    low, high = Fraction(0), Fraction(1)

    for char in text:
        ranges, total = build_prob_ranges(weights)
        start, end = ranges[char]
        width = high - low
        low, high = low + width * start / total, low + width * end / total
        weights[char] += 1

    return interval_to_bits(low, high), len(text)


def decode_text_dynamic_arithmetic(bit_str, message_length):
    """Decode one dynamic large-alphabet arithmetic-coded message."""
    weights = {char: 1 for char in TEXT_ALPHABET}
    low, high = Fraction(0), Fraction(1)
    point = bits_to_interval(bit_str)
    output = ''

    for _ in range(message_length):
        ranges, model_total = build_prob_ranges(weights)
        width = high - low
        for char, (start, end) in ranges.items():
            new_low = low + width * start / model_total
            new_high = low + width * end / model_total
            if new_low <= point < new_high:
                output += char
                low, high = new_low, new_high
                weights[char] += 1
                break

    return output


def encode_text_predictive(text):
    """First-order predictive arithmetic coding over TEXT_ALPHABET."""
    weights = {previous: {char: 1 for char in TEXT_ALPHABET}
               for previous in [None, *TEXT_ALPHABET]}
    previous = None
    low, high = Fraction(0), Fraction(1)

    for char in text:
        ranges, total = build_prob_ranges(weights[previous])
        start, end = ranges[char]
        width = high - low
        low, high = low + width * start / total, low + width * end / total
        weights[previous][char] += 1
        previous = char

    return interval_to_bits(low, high), len(text)


def decode_text_predictive(bit_str, message_length):
    """Decode one first-order predictive large-alphabet arithmetic message."""
    weights = {previous: {char: 1 for char in TEXT_ALPHABET}
               for previous in [None, *TEXT_ALPHABET]}
    previous = None
    low, high = Fraction(0), Fraction(1)
    point = bits_to_interval(bit_str)
    output = ''

    for _ in range(message_length):
        ranges, model_total = build_prob_ranges(weights[previous])
        width = high - low
        for char, (start, end) in ranges.items():
            new_low = low + width * start / model_total
            new_high = low + width * end / model_total
            if new_low <= point < new_high:
                output += char
                low, high = new_low, new_high
                weights[previous][char] += 1
                previous = char
                break

    return output


def append_bit_and_pending(bits, bit, pending_bits):
    """Write one stable bit and resolve any deferred underflow bits."""
    bits.append(bit)
    bits.extend(('1' if bit == '0' else '0') * pending_bits)


def encode_text_finite_arithmetic(text, get_weights, update_weights):
    """Encode text with a 32-bit integer arithmetic-coding interval."""
    low, high = 0, ARITHMETIC_MAX
    bits = []
    pending_bits = 0

    for char in text:
        weights = get_weights()
        symbol_index = TEXT_INDEX[char]
        total = sum(weights)
        start = sum(weights[:symbol_index])
        end = start + weights[symbol_index]
        width = high - low + 1
        high = low + width * end // total - 1
        low = low + width * start // total

        while True:
            if high < ARITHMETIC_HALF:
                append_bit_and_pending(bits, '0', pending_bits)
                pending_bits = 0
            elif low >= ARITHMETIC_HALF:
                append_bit_and_pending(bits, '1', pending_bits)
                pending_bits = 0
                low -= ARITHMETIC_HALF
                high -= ARITHMETIC_HALF
            elif low >= ARITHMETIC_FIRST_QUARTER and high < ARITHMETIC_THIRD_QUARTER:
                pending_bits += 1
                low -= ARITHMETIC_FIRST_QUARTER
                high -= ARITHMETIC_FIRST_QUARTER
            else:
                break

            low <<= 1
            high = (high << 1) + 1

        update_weights(char)

    pending_bits += 1
    if low < ARITHMETIC_FIRST_QUARTER:
        append_bit_and_pending(bits, '0', pending_bits)
    else:
        append_bit_and_pending(bits, '1', pending_bits)

    return ''.join(bits)


def decode_text_finite_arithmetic(bit_str, message_length, get_weights, update_weights):
    """Decode a 32-bit integer arithmetic-coded text message."""
    bit_iterator = iter(bit_str)

    def read_bit():
        return 1 if next(bit_iterator, '0') == '1' else 0

    low, high = 0, ARITHMETIC_MAX
    value = 0
    for _ in range(ARITHMETIC_CODE_BITS):
        value = (value << 1) + read_bit()

    output = []
    for _ in range(message_length):
        weights = get_weights()
        total = sum(weights)
        width = high - low + 1
        scaled_value = ((value - low + 1) * total - 1) // width
        start = 0

        for symbol_index, weight in enumerate(weights):
            end = start + weight
            if scaled_value < end:
                char = TEXT_ALPHABET[symbol_index]
                high = low + width * end // total - 1
                low = low + width * start // total
                break
            start = end
        else:
            raise ValueError('Arithmetic-coded value is outside the model range.')

        while True:
            if high < ARITHMETIC_HALF:
                pass
            elif low >= ARITHMETIC_HALF:
                value -= ARITHMETIC_HALF
                low -= ARITHMETIC_HALF
                high -= ARITHMETIC_HALF
            elif low >= ARITHMETIC_FIRST_QUARTER and high < ARITHMETIC_THIRD_QUARTER:
                value -= ARITHMETIC_FIRST_QUARTER
                low -= ARITHMETIC_FIRST_QUARTER
                high -= ARITHMETIC_FIRST_QUARTER
            else:
                break

            low <<= 1
            high = (high << 1) + 1
            value = (value << 1) + read_bit()

        output.append(char)
        update_weights(char)

    return ''.join(output)


def encode_text_arithmetic_finite(text):
    """Static text arithmetic coding with a fixed-width integer interval."""
    weights = [text.count(char) for char in TEXT_ALPHABET]
    return encode_text_finite_arithmetic(text, lambda: weights, lambda char: None), weights


def decode_text_arithmetic_finite(bit_str, weights, message_length):
    """Decode a static fixed-width text arithmetic-coded message."""
    return decode_text_finite_arithmetic(
        bit_str,
        message_length,
        lambda: weights,
        lambda char: None,
    )


def encode_text_dynamic_arithmetic_finite(text):
    """Dynamic text arithmetic coding with a fixed-width integer interval."""
    weights = [1] * len(TEXT_ALPHABET)

    def update_weights(char):
        weights[TEXT_INDEX[char]] += 1

    return encode_text_finite_arithmetic(text, lambda: weights, update_weights), len(text)


def decode_text_dynamic_arithmetic_finite(bit_str, message_length):
    """Decode a dynamic fixed-width text arithmetic-coded message."""
    weights = [1] * len(TEXT_ALPHABET)

    def update_weights(char):
        weights[TEXT_INDEX[char]] += 1

    return decode_text_finite_arithmetic(
        bit_str,
        message_length,
        lambda: weights,
        update_weights,
    )


def encode_text_predictive_finite(text):
    """First-order predictive coding with a fixed-width integer interval."""
    weights = {previous: [1] * len(TEXT_ALPHABET)
               for previous in [None, *TEXT_ALPHABET]}
    previous = None

    def get_weights():
        return weights[previous]

    def update_weights(char):
        nonlocal previous
        weights[previous][TEXT_INDEX[char]] += 1
        previous = char

    return encode_text_finite_arithmetic(text, get_weights, update_weights), len(text)


def decode_text_predictive_finite(bit_str, message_length):
    """Decode first-order predictive fixed-width text arithmetic coding."""
    weights = {previous: [1] * len(TEXT_ALPHABET)
               for previous in [None, *TEXT_ALPHABET]}
    previous = None

    def get_weights():
        return weights[previous]

    def update_weights(char):
        nonlocal previous
        weights[previous][TEXT_INDEX[char]] += 1
        previous = char

    return decode_text_finite_arithmetic(
        bit_str,
        message_length,
        get_weights,
        update_weights,
    )


def run_large_alphabet_example(name, text):
    """Compare the three non-RLE models without printing a huge bit string."""
    raw_bits = len(text) * TEXT_BITS_PER_SYMBOL
    static_bits, static_ranges, static_length = encode_text_arithmetic(text)
    dynamic_bits, dynamic_length = encode_text_dynamic_arithmetic(text)
    predictive_bits, predictive_length = encode_text_predictive(text)

    static_ok = decode_text_arithmetic(static_bits, static_ranges, static_length) == text
    dynamic_ok = decode_text_dynamic_arithmetic(dynamic_bits, dynamic_length) == text
    predictive_ok = decode_text_predictive(predictive_bits, predictive_length) == text

    print_report_heading(f'Large-Alphabet Example: {name}')
    print_field('Characters', len(text))
    print_field('Alphabet size', len(TEXT_ALPHABET))
    print_field('Raw fixed-width size', f'{raw_bits} bits')
    print_section_heading('Results')
    print_field('Static arithmetic',
                f'{len(static_bits)} payload bits; round trip: {static_ok}')
    print_field('Dynamic arithmetic',
                f'{len(dynamic_bits)} payload bits; round trip: {dynamic_ok}')
    print_field('Predictive arithmetic',
                f'{len(predictive_bits)} payload bits; round trip: {predictive_ok}')
    print('RLE and Huffman are intentionally skipped for this large alphabet.')


def run_large_alphabet_finite_example(name, text):
    """Scale the text models with 32-bit integer arithmetic coding."""
    raw_bits = len(text) * TEXT_BITS_PER_SYMBOL
    static_bits, static_weights = encode_text_arithmetic_finite(text)
    dynamic_bits, dynamic_length = encode_text_dynamic_arithmetic_finite(text)
    predictive_bits, predictive_length = encode_text_predictive_finite(text)

    static_ok = decode_text_arithmetic_finite(
        static_bits,
        static_weights,
        len(text),
    ) == text
    dynamic_ok = decode_text_dynamic_arithmetic_finite(
        dynamic_bits,
        dynamic_length,
    ) == text
    predictive_ok = decode_text_predictive_finite(
        predictive_bits,
        predictive_length,
    ) == text

    print_report_heading(f'Finite-Precision Large-Alphabet Example: {name}')
    print_field('Characters', len(text))
    print_field('Alphabet size', len(TEXT_ALPHABET))
    print_field('Raw fixed-width size', f'{raw_bits} bits')
    print_field('Arithmetic interval', f'{ARITHMETIC_CODE_BITS}-bit integers')
    print_section_heading('Results')
    print_field('Static arithmetic',
                f'{len(static_bits)} payload bits; round trip: {static_ok}')
    print_field('Dynamic arithmetic',
                f'{len(dynamic_bits)} payload bits; round trip: {dynamic_ok}')
    print_field('Predictive arithmetic',
                f'{len(predictive_bits)} payload bits; round trip: {predictive_ok}')
    print('RLE and Huffman are intentionally skipped for this large alphabet.')


def randomized_text_sample(source, length, seed):
    unsupported_symbols = sorted(set(source) - set(TEXT_ALPHABET))
    if unsupported_symbols:
        raise ValueError(f'Unsupported text symbols: {unsupported_symbols}')

    repeated_source = source * ((length + len(source) - 1) // len(source))
    sample = list(repeated_source[:length])
    Random(seed).shuffle(sample)
    return ''.join(sample)



def main():
    Al = ["A", "A", "A", "B", "B", "A", "A", "A"]
    print_report_heading('Example 1: AAABBAAA')
    full_exp(Al)

    dynamic_example = ["B", "B", "B", "A"]
    print_report_heading('Example 2: BBBA')
    full_exp(dynamic_example)

    predictive_example = list("ABABABABABAB")
    print_report_heading('Example 3: ABABABABABAB')
    full_exp(predictive_example)

    word_example = 'the quick brown fox jumps over the lazy dog, then runs home!'
    run_large_alphabet_example('sentence with many letters', word_example)

    text_path = Path(__file__).parent / 'data' / 'fixtures' / 'compression_scaling_text.txt'
    file_example = text_path.read_text(encoding='utf-8')
    run_large_alphabet_example('multi-line text loaded from a file', file_example)

    randomized_example = randomized_text_sample(file_example, 10_000, seed=2026)
    run_large_alphabet_finite_example(
        '10,000-character randomized discussion text (50,000 raw bits)',
        randomized_example,
    )


if __name__ == "__main__":
    main()
