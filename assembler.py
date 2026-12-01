
# ==========================================
# HACK ASSEMBLER
# Converts .asm file into .hack file
# K = 14: Duplicate Label Warning
# ==========================================

import os
import sys


# ==========================================
# 1. PREDEFINED SYMBOLS
# ==========================================

symbols = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576
}

# Add R0 to R15
for i in range(16):
    symbols["R" + str(i)] = i


# ==========================================
# 2. COMP TABLE
# ==========================================

comp_table = {
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "M": "1110000",
    "!D": "0001101",
    "!A": "0110001",
    "!M": "1110001",
    "-D": "0001111",
    "-A": "0110011",
    "-M": "1110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "M+1": "1110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "M-1": "1110010",
    "D+A": "0000010",
    "D+M": "1000010",
    "D-A": "0010011",
    "D-M": "1010011",
    "A-D": "0000111",
    "M-D": "1000111",
    "D&A": "0000000",
    "D&M": "1000000",
    "D|A": "0010101",
    "D|M": "1010101"
}


# ==========================================
# 3. DEST TABLE
# ==========================================

dest_table = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111"
}


# ==========================================
# 4. JUMP TABLE
# ==========================================

jump_table = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}


# ==========================================
# 5. CLEAN THE ASSEMBLY FILE
# ==========================================

def clean_file(filename):

    cleaned_lines = []

    with open(filename, "r") as file:

        for line in file:

            # Remove comments
            line = line.split("//")[0]

            # Remove extra spaces
            line = line.strip()

            # Ignore empty lines
            if line != "":
                cleaned_lines.append(line)

    return cleaned_lines


# ==========================================
# 6. PASS 1: FIND LABELS
# ==========================================

def first_pass(lines):

    global symbols

    instruction_address = 0

    labels_found = {}

    for line in lines:

        # Check for label
        if line.startswith("(") and line.endswith(")"):

            label = line[1:-1]

            # K = 14: Duplicate label warning
            if label in labels_found:

                print("Warning: Duplicate label:", label)

            else:

                labels_found[label] = instruction_address

                symbols[label] = instruction_address

        else:

            # Labels do not count as instructions
            instruction_address += 1

    return labels_found


# ==========================================
# 7. CONVERT A-INSTRUCTION
# ==========================================

def convert_a_instruction(line):

    global next_variable_address

    symbol = line[1:]

    # If symbol is a number
    if symbol.isdigit():

        address = int(symbol)

    else:

        # If symbol is a new variable
        if symbol not in symbols:

            symbols[symbol] = next_variable_address

            next_variable_address += 1

        address = symbols[symbol]

    # Convert into 15-bit binary
    binary = format(address, "015b")

    # A-instruction starts with 0
    return "0" + binary


# ==========================================
# 8. CONVERT C-INSTRUCTION
# ==========================================

def convert_c_instruction(line):

    dest = ""
    comp = ""
    jump = ""

    # Check for destination
    if "=" in line:

        parts = line.split("=")

        dest = parts[0]
        comp = parts[1]

    else:

        comp = line

    # Check for jump
    if ";" in comp:

        parts = comp.split(";")

        comp = parts[0]
        jump = parts[1]

    # Convert using dictionaries
    comp_binary = comp_table[comp]
    dest_binary = dest_table[dest]
    jump_binary = jump_table[jump]

    # C-instruction starts with 111
    return "111" + comp_binary + dest_binary + jump_binary


# ==========================================
# 9. PASS 2: CONVERT INSTRUCTIONS
# ==========================================

def second_pass(lines):

    global next_variable_address

    next_variable_address = 16

    machine_code = []

    for line in lines:

        # Ignore labels
        if line.startswith("(") and line.endswith(")"):

            continue

        # Convert A-instruction
        elif line.startswith("@"):

            binary = convert_a_instruction(line)

        # Convert C-instruction
        else:

            binary = convert_c_instruction(line)

        machine_code.append(binary)

    return machine_code


# ==========================================
# 10. MAIN ASSEMBLER FUNCTION
# ==========================================

def assemble(filename):

    global symbols

    # Reset symbol table
    symbols = {
        "SP": 0,
        "LCL": 1,
        "ARG": 2,
        "THIS": 3,
        "THAT": 4,
        "SCREEN": 16384,
        "KBD": 24576
    }

    # Add registers R0 to R15
    for i in range(16):
        symbols["R" + str(i)] = i

    # Read and clean file
    lines = clean_file(filename)

    # Pass 1
    first_pass(lines)

    # Pass 2
    machine_code = second_pass(lines)

    # Create output filename
    output_filename = os.path.splitext(filename)[0] + ".hack"

    # Save machine code
    with open(output_filename, "w") as file:

        for instruction in machine_code:

            file.write(instruction + "\n")

    print("Assembly successful!")
    print("Output file:", output_filename)


# ==========================================
# 11. RUN THE PROGRAM
# ==========================================

if __name__ == "__main__":

    if len(sys.argv) < 2:

        print("Usage: python3 assembler.py filename.asm")

    else:

        assemble(sys.argv[1])
