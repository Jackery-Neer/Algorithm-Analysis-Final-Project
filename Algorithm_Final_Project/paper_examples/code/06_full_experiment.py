def full_exp(A):
    print('Payload sizes exclude any decoder metadata stored separately.')
    run_rle(A)
    run_rle_huff(A)
    run_arithmetic(A)
    run_dynamic_arithmetic(A)
    run_predictive(A)

