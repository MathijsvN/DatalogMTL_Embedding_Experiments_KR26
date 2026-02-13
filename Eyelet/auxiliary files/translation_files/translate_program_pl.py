
import re

def parse_datalogmtl_program_txt_file(input_file, headers=True, query = True):
    """
    Reads a .txt file with DatalogMTL-like rules: Head :- Body.
    Produces Prolog rules in the chosen holds/4 + per-tuple intersection style.

    Output format:
      holds(HeadPred, [Args], Start, End) :-
          Lits = [lit(BPred1, [Args1], DS1, DE1), ...],
          body_intersection_per_tuple(Lits, Start, End).
    """
    with open(input_file, 'r') as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith('%')]

    rules = []
    if headers:
        rules.extend([":- use_module(library(lists)).  % max_list/2, min_list/2",
        ":- dynamic holds/4.",
        ""])
        
    rules.extend(_emit_headers())

    rule_counter = 0

    for line in lines:
        if ':-' not in line:
            continue

        head, body = line.split(':-', 1)
        head = head.strip()
        body_atoms = smart_split_atoms(body)

        rule_counter += 1
        rules.append(f"% Rule {rule_counter}: {line}")

        head_line, head_vars, head_pred = get_head_line(head)
        body_lits, constraints, body_preds = get_body_lines(body_atoms)

        lits_list_str = f"Lits = [{', '.join(body_lits)}]"
        intersection_call = "body_intersection_per_tuple(Lits, Start, End)"

        rules.append(f"{head_line} :+")
        rules.append("    " + ",\n    ".join([lits_list_str] + constraints + [intersection_call]) + ".")
        rules.append("")

    if query:
        rules.append("")
        rules.append("% Sample query to retrieve all holds facts")
        rules.append("true :+ holds(_, _, _, _).")
    return rules


def normalize_vars(args):
    return [f"{arg.strip()}" for arg in args.split(',')]


def get_head_line(head):
    temporal_match = re.match(r'(Boxplus|Boxminus|Diamondplus|Diamondminus)\[(\d+),(\d+)\]\s*(\w+)\(([^)]+)\)', head)
    non_temporal_match = re.match(r'(\w+)\(([^)]+)\)', head)

    if temporal_match:
        _, _, _, pred, args = temporal_match.groups()
    elif non_temporal_match:
        pred, args = non_temporal_match.groups()
    else:
        raise ValueError(f"Invalid head format: {head}")

    args_list = normalize_vars(args)
    return f"holds({pred}, [{', '.join(args_list)}], Start, End)", args_list, pred


def get_body_line(body_atom, index):
    temporal_match = re.match(r'(Boxplus|Boxminus|Diamondplus|Diamondminus)\[(\d+),(\d+)\]\s*(\w+)\(([^)]+)\)', body_atom)
    non_temporal_match = re.match(r'(\w+)\(([^)]+)\)', body_atom)

    if temporal_match:
        op, a_str, b_str, pred, args = temporal_match.groups()
        args_list = normalize_vars(args)
        a = int(a_str)
        b = int(b_str)

        if op == 'Diamondplus':
            ds, de = b, a
        elif op == 'Diamondminus':
            ds, de = -a, -b
        elif op == 'Boxplus':
            ds, de = a, b
        elif op == 'Boxminus':
            ds, de = -b, -a
        else:
            raise ValueError(f"Unsupported temporal operator: {op}")

        lit_str = f"lit({pred}, [{', '.join(args_list)}], {ds}, {de})"
        return lit_str, None, pred

    elif non_temporal_match:
        pred, args = non_temporal_match.groups()
        args_list = normalize_vars(args)
        lit_str = f"lit({pred}, [{', '.join(args_list)}], 0, 0)"
        return lit_str, None, pred

    else:
        raise ValueError(f"Invalid body atom: {body_atom}")


def get_body_lines(body_atoms):
    body_lits = []
    constraints = []
    preds = []

    for i, atom in enumerate(body_atoms):
        lit_str, _, pred = get_body_line(atom, i)
        body_lits.append(lit_str)
        preds.append(pred)

    return body_lits, constraints, preds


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


def _emit_headers():
    return [
        "non_empty_interval(Start, End) :-",
        "    End - Start >= 0.",
        "",
        "intersection_of_intervals(Starts, Ends, Start, End) :-",
        "    max_list(Starts, Start),",
        "    min_list(Ends,   End),",
        "    non_empty_interval(Start, End).",
        "",
        "select_one_shifted_bound(lit(P, Args, DS, DE), SShift, EShift) :-",
        "    holds(P, Args, S, E),",
        "    SShift is S - DS,",
        "    EShift is E - DE.",
        "",
        "body_intersection_per_tuple(Lits, Start, End) :-",
        "    maplist(select_one_shifted_bound, Lits, StartsSel, EndsSel),",
        "    intersection_of_intervals(StartsSel, EndsSel, Start, End).",
        "",
        # For non-touching interval coalescing
        "% Coalesce two strictly overlapping intervals of the SAME predicate and args",
        "% into a single larger interval that covers their union.",
        "holds(P, Args, Start, End) :+",
        "    holds(P, Args, S1, E1),",
        "    holds(P, Args, S2, E2),",
        "    S1 =< S2,                                ",
        "    OverlapStart is max(S1, S2),",
        "    OverlapEnd   is min(E1, E2),",
        "    OverlapEnd - OverlapStart > 0,",
        "    Start is min(S1, S2),",
        "    End   is max(E1, E2).",
        # For touching intervals, uncomment the following rule instead:
        # holds(P, Args, Start, End) :+
        #     holds(P, Args, S1, E1),
        #     holds(P, Args, S2, E2),
        #     S1 =< S2,
        #     OverlapStart is max(S1, S2),
        #     OverlapEnd   is min(E1, E2),
        #     OverlapEnd - OverlapStart >= 0,             % overlap OR touching
        #     Start is min(S1, S2),
        #     End   is max(E1, E2).
        ""
    ]


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Parse DatalogMTL txt program file.")
    parser.add_argument("--input", required=True, help="Path to txt file of rules.")
    parser.add_argument("--output", default="program_output.dlog", help="Output file name.")
    parser.add_argument("--headers", action="store_true", help="Include universal Prolog helpers at the top.")

    args = parser.parse_args()

    rules = parse_datalogmtl_program_txt_file(args.input, headers=args.headers)

    with open(args.output, "w") as f:
        for rule in rules:
            f.write(rule + "\n")

    print(f"Prolog rules written to {args.output}")

