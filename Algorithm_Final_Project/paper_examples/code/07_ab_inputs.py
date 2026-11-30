Al = ["A", "A", "A", "B", "B", "A", "A", "A"]
print_report_heading('Example 1: AAABBAAA')
full_exp(Al)

dynamic_example = ["B", "B", "B", "A"]
print_report_heading('Example 2: BBBA')
full_exp(dynamic_example)

predictive_example = list("ABABABABABAB")
print_report_heading('Example 3: ABABABABABAB')
full_exp(predictive_example)
