"""
Project 4 Q1: Variable elimination for P(B | +j) on the alarm network.

Factors start as the local CPTs with evidence selected. For each hidden
variable (M, A, E), join all factors mentioning it and sum it out,
Then join what remains and normalize. Eliminating M first keeps factors
small. All formulas and steps taken directly from process outlined in the slides.
"""

QUERY_VAR = "B" # Burglary
EVIDENCE = {"J": "+j"} # john called
#order for variable elim, M first because there is no evidence given about it, 
# so summing it out of P(M|A) gives a table of all 1s at no cost
ELIMINATION_ORDER = ["M", "A", "E"] 

def make_factor(vars, table):
    #A factor is a list of variables and a table mapping each row of values to a probability
    return {"vars":vars, "table": table}

def init_factors():
    #Local CPTs of the alarm network from the project instructions
    p_b = make_factor(["B"], {
        ("+b",): 0.001,
        ("-b",): 0.999})

    p_e = make_factor(["E"], {
        ("+e",): 0.002,
        ("-e",): 0.998})

    p_a = make_factor(["B", "E", "A"], {
        ("+b", "+e", "+a"): 0.95,
        ("+b", "+e", "-a"): 0.05,
        ("+b", "-e", "+a"): 0.94,
        ("+b", "-e", "-a"): 0.06,
        ("-b", "+e", "+a"): 0.29,
        ("-b", "+e", "-a"): 0.71,
        ("-b", "-e", "+a"): 0.001,
        ("-b", "-e", "-a"): 0.999})

    p_j = make_factor(["A", "J"], {
        ("+a", "+j"): 0.9,
        ("+a", "-j"): 0.1,
        ("-a", "+j"): 0.05,
        ("-a", "-j"): 0.95})

    p_m = make_factor(["A", "M"], {
        ("+a", "+m"): 0.7,
        ("+a", "-m"): 0.3,
        ("-a", "+m"): 0.01,
        ("-a", "-m"): 0.99})

    return [p_b, p_e, p_a, p_j, p_m]

#First step of variable elimination
def select_evidence(factor, evidence):
    #Keep only the rows that agree with observed evidence
    new_table = {}

    for row, prob in factor["table"].items():
        keep_row = True
        for i in range(len(factor["vars"])):
            var = factor["vars"][i]
            if var and evidence and row[i] != evidence[var]:
                keep_row = False

        if keep_row:
            new_table[row] = prob
    return make_factor(factor["vars"], new_table)

def join_factors(factor1, factor2, join_var):
    # Similar to database join, takes two factors and combines them based on the join variable
    return
def marginalize(factor, var):
    #takes in a factor and sums out the given variable
    return
def normalize():
    return