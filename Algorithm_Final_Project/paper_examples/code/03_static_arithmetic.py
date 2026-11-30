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


# Time: O(nk + D)
# Space: O(k + Bs)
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

