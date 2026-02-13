

from translate_program_pl import parse_datalogmtl_program_txt_file
from translate_data_pl import parse_datalog_csv_files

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

    facts = parse_datalog_csv_files(args.input_data, 
                                    header=[":- use_module(library(lists)).  % max_list/2, min_list/2",
                                            ":- dynamic holds/4.",
                                            ""])
    rules = parse_datalogmtl_program_txt_file(args.input_program, False)

    with open(args.output, "w") as f:
        f.write("% Datalog facts from CSV data files\n")
        for fact in facts:
            f.write(fact + "\n")
        
        f.write("\n")
        f.write("% Prolog rules from DatalogMTL program file\n")
        for rule in rules:
            f.write(rule + "\n")
    
    print(f"Datalog data and rules written to {args.output}")
