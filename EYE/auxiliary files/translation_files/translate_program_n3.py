import re

def parse_datalogmtl_program_txt_file(input_file, headers = True):
    with open(input_file, 'r') as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith('%')]

    if headers :
        rules = [ "@prefix : <http://example.org/> .", 
                "@prefix log: <http://www.w3.org/2000/10/swap/log#> .", 
                "@prefix math: <http://www.w3.org/2000/10/swap/math#> .",
                "@prefix string: <http://www.w3.org/2000/10/swap/string#> ."] # Start with defining the : prefix
    else :
        rules = []
    rule_counter = 0

    predicates = set()

    for line in lines:
        if ':-' not in line:
            continue

        head, body = line.split(':-')
        head = head.strip()
        body_atoms = smart_split_atoms(body)

        # Optimization: if the rule is of the form P(s, o) :- Q(s, o), then no new interval is required
        simple_rule = ( len(body_atoms) == 1 ) & (  None == re.match(r'(Boxplus|Boxminus|Diamondplus|Diamondminus)\[(\d+),(\d+)\]\s*(\w+)\(([^)]+)\)', body_atoms[0]))

        head_match = re.match(r'(\w+)\(([^)]+)\)', head)
        if not head_match:
            # if not temporal_match = re.match(r'(Boxplus|Boxminus)\[(\d+),(\d+)\]\s*(\w+)\(([^)]+)\)', atom)
            continue
        head_pred, head_vars = head_match.groups()
        predicates.add(head_pred)
        head_vars = [v.strip() for v in head_vars.split(',')]

        rule_lines_head = ["{"]
        rule_lines_body = [ "{" ]
        create_arguments_node = False

        if len(head_vars) == 2 :
            # Binary head predicate
            if (simple_rule) : # If rule is of form P(s, o) :- Q(s, o), then there is no new interval created; ?interval1 is reused.
                rule_lines_head.append(f" ?interval1 :includes {{ ?{head_vars[0]} :{head_pred} ?{head_vars[1]} }} .")
            else :
                rule_lines_head.append(f" ?newInterval :includes {{ ?{head_vars[0]} :{head_pred} ?{head_vars[1]} }} ;")
                rule_lines_head.append(f" :from ?start ;")
                rule_lines_head.append(f" :to ?end .")

        
        elif len (head_vars) == 1 :
            # Unary head predicate
            print("ERROR: Unary head predicates not supported in this version.")

        elif len(head_vars) > 2 :
            # N-ary head predicate
            print("ERROR: N-ary head predicates not supported in this version.")

        bind_starts = []
        bind_ends = []
        interval_index = 1

        for atom in body_atoms:
            temporal_match = re.match(r'(Boxplus|Boxminus|Diamondplus|Diamondminus)\[(\d+),(\d+)\]\s*(\w+)\(([^)]+)\)', atom)
            # binary_match = re.match(r'(\w+)\(([^,]+),([^)]+)\)', atom)
            binary_match = re.match(r'^(\w+)\(([^,()]+),([^,()]+)\)$', atom) # binary, non n-ary
            # unary_match = re.match(r'(\w+)\(([^)]+)\)', atom)
            unary_match = re.match(r'^(\w+)\(([^,()]+)\)$', atom)
            n_ary_match = re.match(r'(\w+)\(([^)]+,[^,]+,[^)]+(?:,[^)]+)*)\)', atom)

            if temporal_match:
                op, a, b, pred, args = temporal_match.groups() # script assumes Normal form (i.e. no nested temporal operators)
                args = [arg.strip() for arg in args.split(',')]

                predicates.add(pred)
                
                if len(args) == 2 :
                    # Binary predicate
                    s, o = args[0], args[1]
                    rule_lines_body.extend( body_binary_atom(pred, s, o, interval_index, False) )
                    
                elif len(args) == 1 :
                    # Unary predicate 
                    print("ERROR: Unary predicates with temporal operators not supported in this version.")
                elif len(args) > 2 :
                    print("ERROR: N-ary predicates with temporal operators not supported in this version.")


                
                if op == 'Boxplus':
                    rule_lines_body.append(f" (?start{interval_index} {a}) math:difference ?start{interval_index}_star .")
                    rule_lines_body.append(f" (?end{interval_index} {b}) math:difference ?end{interval_index}_star .")
                elif op == 'Boxminus':
                    rule_lines_body.append(f" (?start{interval_index} {b}) math:sum ?start{interval_index}_star .")
                    rule_lines_body.append(f" (?end{interval_index} {a}) math:sum ?end{interval_index}_star .")
                elif op == 'Diamondplus':
                    rule_lines_body.append(f" (?start{interval_index} {b}) math:difference ?start{interval_index}_star .")
                    rule_lines_body.append(f" (?end{interval_index} {a}) math:difference ?end{interval_index}_star .")
                elif op == 'Diamondminus':
                    rule_lines_body.append(f" (?start{interval_index} {a}) math:sum ?start{interval_index}_star .")
                    rule_lines_body.append(f" (?end{interval_index} {b}) math:sum ?end{interval_index}_star .")
                bind_starts.append(f"?start{interval_index}_star")
                bind_ends.append(f"?end{interval_index}_star")
                interval_index += 1

            elif binary_match:
                pred, s, o = binary_match.groups()
                rule_lines_body.extend( body_binary_atom(pred, s, o, interval_index, simple_rule) )
                if not simple_rule :
                    rule_lines_body.append(f" (?start{interval_index} 0) math:difference ?start{interval_index}_star .")
                    rule_lines_body.append(f" (?end{interval_index} 0) math:difference ?end{interval_index}_star .")
                    bind_starts.append(f"?start{interval_index}_star")
                    bind_ends.append(f"?end{interval_index}_star")
                interval_index += 1

                predicates.add(pred)

            elif unary_match:
                print("ERROR: Unary body predicates not supported in this version.")

            elif n_ary_match :
                print("ERROR: N-ary body predicates not supported in this version.")

        if not ( simple_rule ) :
            # rule_lines_body.append("")
            
            rule_lines_body.append("")
            rule_lines_body.append(f" ( {' '.join(bind_starts)} ) math:max ?start .")
            rule_lines_body.append(f" ( {' '.join(bind_ends)} ) math:min ?end .")
            rule_lines_body.append("")
            rule_lines_body.append(" (?end ?start) math:difference ?diff.")
            rule_lines_body.append(" ?diff math:notLessThan 0 .")
            rule_lines_body.append("") 


        rule_lines_head.append("} .")
        rule_lines_body.append("}")  
        rules.append(f"\n# Rule {rule_counter + 1}: {line}")     
        rules.append('\n'.join( "       " + line for line in rule_lines_body ))
        rules.append("=>")
        rules.append('\n'.join(rule_lines_head))
        rule_counter += 1

    # print(predicates)

    # A coalescing rule for every predicate
    for pred in predicates :
        title = [ f"\n# Coalescing rule for predicate {pred}"]
        rule_head = [ "=>", "{", f"?newInterval :includes {{ ?s :{pred} ?o }} .", "?newInterval :from ?start ;", ":to ?end .", "} ."]
        atom_one = [ "       {", "       # first interval", f"       ?interval1 :includes {{ ?s :{pred} ?o }} .", "       ?interval1 :from ?start1;", "       :to ?end1 ."  ]
        atom_two = [ "", "       # second interval", f"       ?interval2 :includes {{ ?s :{pred} ?o }} .", "       ?interval2 :from ?start2 ;", "       :to ?end2 ."  ]
        conditions = [ "", "       # conditions", "       (?start1 ?start2) math:max ?start .", "       (?end1 ?end2) math:min ?end . ", "",  "       (?end ?start) math:difference  ?diff .", "       ?diff math:graterThan 0 ." , "       }" ]
        rules.extend( title + atom_one + atom_two + conditions + rule_head )

    return rules

def body_binary_atom(pred, s, o, interval_index, simple_rule) :
    rule_lines = [ "" ]
    if (simple_rule) :
        return [ f" ?interval1 :includes {{ ?{s} :{pred} ?{o} }} ." ]
    else :
        rule_lines.append(f" ?interval{interval_index} :includes {{ ?{s} :{pred} ?{o} }} .")
        rule_lines.append(f" ?interval{interval_index} :from ?start{interval_index} .")
        rule_lines.append(f" ?interval{interval_index} :to ?end{interval_index} .")
        return rule_lines

def body_unary_atom(pred, s, interval_index) :
    print("ERROR: Unary body predicates not supported in this version.")

def body_nAry_atom(pred, args, interval_index) :
    print("ERROR: N-ary body predicates not supported in this version.")
                
def smart_split_atoms(body):
    result = []
    current = []
    depth = 0
    body = body.rstrip(".")

    for char in body:
        if char in '([{':
            depth += 1
        elif char in ')]}':
            depth -= 1
        if char == ',' and depth == 0:
            result.append(''.join(current).strip())
            current = []
        else:
            current.append(char)

    if current:
        result.append(''.join(current).strip())

    return result




if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Parse DatalogMTL txt program file .")
    parser.add_argument("--input", required=True, help="Path to txt file.")
    parser.add_argument("--output", default="program_output.dlog", help="Output file name.")

    args = parser.parse_args()

    rules = parse_datalogmtl_program_txt_file(args.input)
    with open(args.output, "w") as f:
        for rule in rules:
            f.write(rule + "\n")

    print(f"Datalog rules written to {args.output}")

