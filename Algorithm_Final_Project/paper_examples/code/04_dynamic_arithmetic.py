# Time: O(nk + D)
# Space: O(k + Bd)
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

