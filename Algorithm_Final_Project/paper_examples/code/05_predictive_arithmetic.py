# Time: O(nk + Bp)
# Space: O(k^2 + Bp)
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

