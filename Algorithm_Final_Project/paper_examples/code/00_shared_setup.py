from heapq import heappop, heappush, heapify
from fractions import Fraction
from math import ceil

ALPHABET = "AB"
CHAR_TO_BITS_DICT = {"A": 0, "B": 1}
BITS_TO_CHAR_DICT = {bit: char for char, bit in CHAR_TO_BITS_DICT.items()}
BITS_PER_SYMBOL = 1
REPORT_WIDTH = 72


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

