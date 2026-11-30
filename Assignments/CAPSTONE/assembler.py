#!/usr/bin/env python3
"""Two-pass assembler for the Hack computer. K=00: writes symbols.txt."""

import sys
from pathlib import Path

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
for i in range(16):
    PREDEFINED[f"R{i}"] = i

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111",
}
JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}
COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101",
}

def clean_source(path):
    instructions = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("//", 1)[0].strip()
        if line:
            instructions.append((line, line_number))
    return instructions

def assemble(source_path):
    source_path = Path(source_path)
    lines = clean_source(source_path)
    symbols = dict(PREDEFINED)

    # Pass 1: labels point to the next ROM instruction.
    rom_address = 0
    for line, line_number in lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()
            if not label or label in symbols:
                raise ValueError(f"Line {line_number}: invalid or duplicate label '{label}'")
            symbols[label] = rom_address
        else:
            rom_address += 1

    # Pass 2: translate instructions and allocate variables from RAM[16].
    next_variable = 16
    machine_code = []
    for line, line_number in lines:
        if line.startswith("(") and line.endswith(")"):
            continue
        if line.startswith("@"):
            token = line[1:].strip()
            if token.isdigit():
                value = int(token)
            else:
                if token not in symbols:
                    symbols[token] = next_variable
                    next_variable += 1
                value = symbols[token]
            if not 0 <= value <= 32767:
                raise ValueError(f"Line {line_number}: A-instruction value out of range")
            machine_code.append(f"{value:016b}")
            continue

        dest, comp_jump = "", line
        if "=" in line:
            dest, comp_jump = line.split("=", 1)
        comp, jump = comp_jump, ""
        if ";" in comp_jump:
            comp, jump = comp_jump.split(";", 1)
        dest, comp, jump = dest.strip(), comp.strip(), jump.strip()
        if dest not in DEST:
            raise ValueError(f"Line {line_number}: invalid destination '{dest}'")
        if comp not in COMP:
            raise ValueError(f"Line {line_number}: invalid computation '{comp}'")
        if jump not in JUMP:
            raise ValueError(f"Line {line_number}: invalid jump '{jump}'")
        machine_code.append("111" + COMP[comp] + DEST[dest] + JUMP[jump])

    symbols_path = source_path.with_name("symbols.txt")
    with symbols_path.open("w", encoding="utf-8") as out:
        for name, address in sorted(symbols.items(), key=lambda item: (item[1], item[0])):
            out.write(f"{name}={address}\n")

    output_path = source_path.with_suffix(".hack")
    output_path.write_text("\n".join(machine_code) + "\n", encoding="utf-8")
    return output_path, len(machine_code), symbols_path

def main():
    if len(sys.argv) != 2:
        print("Usage: python assembler.py program.asm")
        raise SystemExit(2)
    try:
        output, count, symbol_file = assemble(sys.argv[1])
        print(f"Created {output} ({count} machine instructions)")
        print(f"Created {symbol_file}")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
