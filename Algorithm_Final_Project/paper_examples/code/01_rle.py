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
# Space: O(n) with output included; O(1) auxiliary space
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

