# Time: O(klogk) / O(dlogd)
# Space: O(k) / O(d)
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
#
# RLE Run:
# Time: O(n + dlogd + Br)
# Space: O(d + Br)
#
# RLE Both:
# Time: O(nk + klogk + dlogd + Bb)
# Space: O(k + d + Bb)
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

