# VM Translator in Python

A translator from the nand2tetris stack-based virtual machine language to
Hack assembly. Implemented in Python as a two-stage coursework project at
the Hebrew University of Jerusalem.

The final implementation combines arithmetic and memory access with
branching, function calls, returns, and bootstrap initialization. It accepts
a single `.vm` file or translates multiple files into one assembly program.

## Development stages

Projects 7 and 8 are two stages of the same translator. This repository
contains the final Project 8 implementation, which includes the
functionality developed in Project 7.

| Stage | Implemented functionality |
| --- | --- |
| **Project 7: Arithmetic and memory access** | Parses VM instructions; translates stack arithmetic, Boolean operations, equality and signed comparisons; implements `push` and `pop` for the relevant memory segments. Includes the course's unary shift extensions. |
| **Project 8: Control flow and function calls** | Extends the translator with labels, conditional and unconditional jumps, function definitions, calls, returns, and bootstrap code. Handles function-scoped labels, file-specific static variables, and return-address generation across a multi-file program. |

The focus is VM-to-assembly translation. A Jack compiler, an assembler, and
a CPU emulator are separate tools and are not implemented by this repository.

## Architecture

| File | Responsibility |
| --- | --- |
| `Main.py` | Handles the CLI and input/output paths, finds `.vm` files, writes bootstrap code, and dispatches parsed commands to the code writer. |
| `Parser.py` | Removes comments and empty lines, iterates over commands, identifies command types, and exposes command arguments. |
| `CodeWriter.py` | Emits Hack assembly for arithmetic, memory access, branching, function calls, returns, and initialization. Tracks the current file, function, and generated-label counter. |
| `VMtranslator` | Shell launcher for the Python entry point. |
| `Makefile` | Enables execution of the shell launcher. No compilation is needed. |

During translation, `Main.py` reads each command through `Parser` and calls
the corresponding `CodeWriter` method. `CodeWriter` writes directly to the
shared output stream, so all input files form a single assembly program.

## Supported commands

| Category | Commands |
| --- | --- |
| Arithmetic | `add`, `sub`, `neg` |
| Boolean operations and comparisons | `and`, `or`, `not`, `eq`, `gt`, `lt` |
| Memory access | `push`, `pop` |
| Control flow | `label`, `goto`, `if-goto` |
| Functions | `function`, `call`, `return` |
| Course extensions | `shiftleft`, `shiftright` |

Memory segments are `constant` (push only), `local`, `argument`, `this`,
`that`, `pointer`, `temp`, and `static`.

## Implementation details

- **Signed comparisons:** `gt` and `lt` check operand signs before subtraction
  to avoid incorrect results from signed 16-bit overflow.
- **Function scope:** a label inside a function is emitted as
  `FunctionName$Label`, keeping identically named labels in different
  functions separate.
- **Static scope:** static variables are named `FileName.Index`, keeping
  different input files' static segments separate.
- **Call frames:** calls save the return address and the caller's `LCL`,
  `ARG`, `THIS`, and `THAT` values, then reposition the callee's argument
  and local segments. Returns place the result in the caller's argument
  area, restore the saved segment pointers, and jump to the return address.
- **Bootstrap:** every translation initializes `SP` to 256 and calls
  `Sys.init`, including translation of a single input file.

## Run

Requires Python 3.6 or newer. Uses only the Python standard library.
The following commands run from the repository root and do not require Make:

```bash
python3 Main.py path/to/Program.vm
python3 Main.py path/to/ProgramDirectory
```

On Windows, use `py -3` instead of `python3` if that is your Python command.

- A file input creates an adjacent file with the same name and `.asm` extension.
- A directory input creates `DirectoryName.asm` inside that directory.
- Relative paths, absolute paths, and paths containing spaces are supported;
  quote a path if it contains spaces.

On a Unix-like system, the supplied launcher can also be used:

```bash
make
./VMtranslator path/to/ProgramDirectory
```

The input is assumed to be valid VM code, following the coursework contract.
It is not a general-purpose validator for malformed VM programs.

## Included example: recursive Fibonacci

```bash
python3 Main.py examples/Fibonacci
```

This translates `Sys.vm` and `Fibonacci.vm` into
`examples/Fibonacci/Fibonacci.asm`.

The example initializes through `Sys.init`, calls `Fibonacci.compute(4)`,
and stores its result, **3**, in `temp 0` (Hack `RAM[5]`). It then loops
indefinitely to keep the result available for inspection.

To execute the generated assembly, load it in the nand2tetris CPU Emulator
and run it, then stop execution and inspect `RAM[5]`. The emulator is an
external course tool and is not bundled. The included example uses standard
Hack operations; programs using the shift extensions require the matching
extended course tools.

Since this final version always emits a call to `Sys.init`, its executable
input programs must provide that function, or be combined with a suitable
runtime. Early Project 7 snippets without `Sys.init` need a wrapper program
before execution with this version.

## Validation during repository preparation

Targeted checks covered:

- Recursive Fibonacci across two files, producing `RAM[5] = 3` and restoring
  the caller's segment pointers.
- 26 arithmetic, Boolean, shift, equality, and signed comparison cases,
  including pairs whose naive subtraction would overflow.
- Pointer-based memory access, static variable isolation between files,
  and cross-file calls and returns.
- The original shell launcher, single-file input, and paths containing spaces.

Generated assembly was executed in a small local Python interpreter of Hack
instructions for these checks. This was targeted validation, not a run of the
official course test suite. The interpreter and official emulator are not
part of this repository.

## Attribution and repository preparation

Student implementation: **Inbar Sharabi**. Original source files retain their
course scaffold headers and attribution to Aviv Yaish, the Hebrew University
course, and the original nand2tetris specifications by Noam Nisan and Shimon
Schocken. The headers reference
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).

The Python sources, launcher, and Makefile are preserved from the uploaded
Project 8 submission. This README, `.gitignore`, and the small Fibonacci demo
were added with AI assistance when preparing the repository. Submission-only
personal identifiers were removed from `AUTHORS`.
