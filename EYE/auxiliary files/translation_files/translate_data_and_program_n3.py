

from translate_program_n3 import parse_datalogmtl_program_txt_file
from translate_data_n3 import parse_datalog_csv_files

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Parse DatalogMTL csv data files and txt program file .")
    parser.add_argument("--input_data", required=True, help="Path to the folder containing CSV files.")
    parser.add_argument("--input_program", required=True, help="Path to txt file of rules.")
    parser.add_argument("--output", default="program_output.dlog", help="Output file name.")

    args = parser.parse_args()

    # print(args.input_data)
    # print("---")
    # print(args.input_program)

    facts = parse_datalog_csv_files(args.input_data, header=["@prefix math: <http://www.w3.org/2000/10/swap/math#> ."])
    rules = parse_datalogmtl_program_txt_file(args.input_program, False)

    with open(args.output, "w") as f:
        for fact in facts:
            f.write(fact + "\n")
        for rule in rules:
            f.write(rule + "\n")
    
    print(f"Datalog data and rules written to {args.output}")
