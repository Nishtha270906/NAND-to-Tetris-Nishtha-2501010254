
import sys
import re
from pathlib import Path

# Hack instruction tables

DEST = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "DM": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111"
}

JUMP = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}

COMP = {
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

# Predefined symbols
PREDEFINED = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576
}

for i in range(16):
    PREDEFINED["R" + str(i)] = i


def clean_file(filename):
    instructions = []

    with open(filename, "r") as file:
        for line_number, line in enumerate(file, 1):
            line = line.split("//")[0].strip()
            if line:
                instructions.append((line, line_number))

    return instructions


def valid_symbol(name):
    return bool(re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", name))


def assemble(filename):
    instructions = clean_file(filename)

    symbols = PREDEFINED.copy()
    labels = {}
    variables = {}
    rom_address = 0

    # First pass: find labels
    for line, line_number in instructions:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()

            if not valid_symbol(label):
                raise ValueError(f"Line {line_number}: invalid label")

            if label in symbols or label in labels:
                raise ValueError(f"Line {line_number}: duplicate label")

            labels[label] = rom_address
        else:
            rom_address += 1

    symbols.update(labels)

    # Second pass: translate instructions
    machine_code = []
    next_variable = 16

    for line, line_number in instructions:

        if line.startswith("(") and line.endswith(")"):
            continue

        if line.startswith("@"):
            value = line[1:].strip()

            if value.isdigit():
                address = int(value)
            else:
                if not valid_symbol(value):
                    raise ValueError(
                        f"Line {line_number}: invalid A-instruction"
                    )

                if value in symbols:
                    address = symbols[value]
                else:
                    if value not in variables:
                        variables[value] = next_variable
                        next_variable += 1

                    address = variables[value]

            if not 0 <= address <= 32767:
                raise ValueError(
                    f"Line {line_number}: address out of range"
                )

            machine_code.append(format(address, "016b"))

        else:
            instruction = line.replace(" ", "").replace("\t", "")

            if instruction.count("=") > 1 or instruction.count(";") > 1:
                raise ValueError(
                    f"Line {line_number}: invalid C-instruction"
                )

            if ";" in instruction:
                left, jump = instruction.split(";")
            else:
                left, jump = instruction, ""

            if "=" in left:
                dest, comp = left.split("=")
            else:
                dest, comp = "", left

            if dest not in DEST or comp not in COMP or jump not in JUMP:
                raise ValueError(
                    f"Line {line_number}: invalid C-instruction"
                )

            machine_code.append(
                "111" + COMP[comp] + DEST[dest] + JUMP[jump]
            )

    # Save machine code
    output_file = Path(filename).with_suffix(".hack")
    output_file.write_text("\n".join(machine_code) + "\n")

    # K = 54, and K mod 3 = 0: save labels and variables
    symbol_file = Path(filename).parent / "symbols.txt"

    with open(symbol_file, "w") as file:
        file.write("LABELS\n")

        for name, address in labels.items():
            file.write(f"{name} = {address}\n")

        file.write("\nVARIABLES\n")

        for name, address in variables.items():
            file.write(f"{name} = {address}\n")

    print("Assembly successful!")
    print("Output:", output_file)
    print("Symbols:", symbol_file)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py filename.asm")
    else:
        try:
            assemble(sys.argv[1])
        except (ValueError, OSError) as error:
            print("Error:", error)
