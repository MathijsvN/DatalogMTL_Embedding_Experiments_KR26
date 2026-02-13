import csv
import os
from glob import glob

def parse_datalog_csv_files(input_folder, header=None):
    interval_counter = 0
    datalog_facts = header

    # Get all CSV files in the folder
    csv_files = glob(os.path.join(input_folder, "*.csv"))

    for file_path in sorted(csv_files):
        predicate = os.path.splitext(os.path.basename(file_path))[0]
        predicate = predicate.replace("_numeric", "")

        with open(file_path, newline='') as csvfile:
            reader = csv.reader(csvfile)
            headers = next(reader)

            for row in reader :
                a = row[-2]
                b = row[-1]
                arguments = row[:-2]
                joined_arguments = concatenate_arguments(arguments)
                datalog_facts.append( f"holds({predicate}, [{joined_arguments}], {a}, {b})." )

            interval_counter += 1

    return datalog_facts

def concatenate_arguments(arguments) :
    return ", ".join(arguments)

def transform_parameter(x) :
    try : 
        float(x)
        return ... # TODO if x is numeric, transform it to a suitable Prolog representation to not confuse it with number
    except :
        return f"{x}"

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Parse DatalogMTL CSV files.")
    parser.add_argument("--input", required=True, help="Path to the folder containing CSV files.")
    parser.add_argument("--output", default="datalog_output.txt", help="Output file name.")

    args = parser.parse_args()

    facts = parse_datalog_csv_files(args.input)
    with open(args.output, "w") as f:
        for fact in facts:
            f.write(fact + "\n")

    print(f"Datalog facts written to {args.output}")

