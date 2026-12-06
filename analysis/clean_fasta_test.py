
import sys
import os

def clean_sequence(sequence):
    # turn everything into capital characters, and everything not ATCGN- into N
    return ''.join(['N' if c not in 'ATGCN-' else c for c in sequence.upper()])

# 1. counts the input: 1 script name; 2 input file; 3 output file
if len(sys.argv) != 2:
    sys.stderr.write("error: only one input file required, connect to output file with '>' \n")
    sys.stderr.write(f"ie. python3 {sys.argv[0]} input.fasta > output.fasta\n")
    sys.exit(1)

input_file = sys.argv[1]

# 2. check if file ends with .fasta or .fas
if not input_file.lower().endswith(('.fasta', '.fas')):
    sys.stderr.write(f"error: input file '{input_file}' has incorrect file type, only .fasta or .fas allowed\n")
    sys.exit(1)

# 3. test if file exist
if not os.path.isfile(input_file):
    sys.stderr.write(f"error: cannot find file '{input_file}'\n")
    sys.exit(1)

# 4. read and clean
with open(input_file, 'r', encoding='utf-8') as in_fasta:
    for line in in_fasta:
        if line.startswith('>'):
            sys.stdout.write(line)
        else:
            cleaned_sequence = clean_sequence(line.strip())
            sys.stdout.write(cleaned_sequence + '\n')