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
            if var in evidence and row[i] != evidence[var]:
                keep_row = False

        if keep_row:
            new_table[row] = prob
    return make_factor(factor["vars"], new_table)

def join_factors(factor1, factor2):
    # Similar to database join, takes two factors and combines them based on shared variables

    #Build new variables list, starting with factor1's vars and adding factor2's
    new_vars = factor1["vars"].copy()
    for var in factor2["vars"]:
        if var not in new_vars:
            new_vars.append(var)

    new_table = {}
    for row1, prob1 in factor1["table"].items():
        for row2, prob2 in factor2["table"].items():
            #Record each variable's value from row1, then check row2 against it
            combined_vals = {} # assigns each variable to its value for current checked pair (i.e. A: +a)
            for i in range(len(factor1["vars"])):
                combined_vals[factor1["vars"][i]] = row1[i]

            consistent = True #consistent if row1 and row2 agree on every variable (values match)
            for i in range(len(factor2["vars"])):
                var = factor2["vars"][i]
                #Rows that disagree on shared variable cannot be combined
                if var in combined_vals and combined_vals[var] != row2[i]:
                    consistent = False
                combined_vals[var] = row2[i]

            if consistent:
                #Build the new row in new_vars order
                # Each entry is a product i.e. P(+r) * P(+t|+r) = P(+r, +t)
                new_row = tuple(combined_vals[var] for var in new_vars)
                new_table[new_row] = prob1 * prob2
    return make_factor(new_vars, new_table)

def marginalize(factor, var):
    #takes in a factor and sums out the given variable
    #Eliminates by adding together rows that only differ in var's value
    index = factor["vars"].index(var)
    new_vars = factor["vars"][:index] + factor["vars"][index + 1:]

    #remove var's value from row's key

    new_table = {}
    for row, prob in factor["table"].items():
        new_row = row[:index] + row[index + 1:]
        if new_row not in new_table:
            new_table[new_row] = 0.0 #first time a key appears, total starts at 0
        new_table[new_row] += prob #combine probabilities from each row with summed out var
    return make_factor(new_vars, new_table)
    
def normalize(factor):
    #divide every entry by the sum of all entries so the table sums to 1
    # formally, Z = sum over all entries, then divide each entry by Z
    total = sum(factor["table"].values())

    new_table = {}
    for row, prob in factor["table"].items():
        new_table[row] = prob / total
    return make_factor(factor["vars"], new_table)

def variable_elimination(factors, evidence, elim_order):
    #Start with local CPTs with evidence selected
    factors = [select_evidence(factor, evidence) for factor in factors]

    # For each hidden variable, join all factors mentioning it, then sum it out
    for hidden in elim_order:
        #Only factors containing the hidden variable get joined
        with_hidden = []
        remaining = []
        for factor in factors:
            if hidden in factor["vars"]:
                with_hidden.append(factor)
            else:
                remaining.append(factor)

        #Join two factors until one factor over all their vars remains
        joined = with_hidden[0]
        for factor in with_hidden[1:]:
            joined = join_factors(joined, factor)

        new_factor = marginalize(joined, hidden)
        print("Eliminate", hidden + ": joined", len(with_hidden), "factors, new factor over", new_factor["vars"])

        # The new smaller factor replaces the ones that were joined
        remaining.append(new_factor)
        factors = remaining

    #Join all remaining factors and normalize
    result = factors[0]
    for factor in factors[1:]:
        result = join_factors(result, factor)
    return normalize(result)

def print_factor(factor):
    #Print every row of the factor table with its probability
    print(factor["vars"], "P")
    for row, prob in factor["table"].items():
        print(list(row), round(prob, 4))

def main():
    # Build the CPTs, run variable elimination, then print the full table and P(B | +j)
    factors = init_factors()

    print("Run variable elimination for P(B | J = +j)...")
    result = variable_elimination(factors, EVIDENCE, ELIMINATION_ORDER)

    print("\nFinal factor after normalizing:")
    print_factor(result)

    #Print only B's value from each row since J is always +j
    index = result["vars"].index(QUERY_VAR)
    print("\nP(Burglary | John Calls = +j):")
    for row, prob in result["table"].items():
        print("P(" + row[index] + " | +j) =", round(prob, 4))

if __name__ == "__main__":
    main()
