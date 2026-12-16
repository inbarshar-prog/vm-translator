"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing


class CodeWriter:
    """Translates VM commands into Hack assembly code."""

    def __init__(self, output_stream: typing.TextIO) -> None:
        """Initializes the CodeWriter.

        Args:
            output_stream (typing.TextIO): output stream.
        """
        # Your code goes here!
        # Note that you can write to output_stream like so:
        # output_stream.write("Hello world! \n")
        self.output_stream = output_stream
        self.label_counter = 0
        self.file_name = ""
        self.current_function = ""


    def set_file_name(self, filename: str) -> None:
        """Informs the code writer that the translation of a new VM file is 
        started.

        Args:
            filename (str): The name of the VM file.
        """
        # Your code goes here!
        # This function is useful when translating code that handles the
        # static segment. For example, in order to prevent collisions between two
        # .vm files which push/pop to the static segment, one can use the current
        # file's name in the assembly variable's name and thus differentiate between
        # static variables belonging to different files.
        # To avoid problems with Linux/Windows/MacOS differences with regards
        # to filenames and paths, you are advised to parse the filename in
        # the function "translate_file" in Main.py using python's os library,
        # For example, using code similar to:
        # input_filename, input_extension = os.path.splitext(os.path.basename(input_file.name))
        self.file_name = filename
        self.current_function = ""

    
    def write_arithmetic(self, command: str) -> None:
        """Translates arithmetic and logical VM commands into Hack assembly."""

        # Helper function: writes assembly instructions to the output file
        def emit(*lines):
            self.output_stream.write("\n".join(lines) + "\n")

        # ----------------------------------------
        # Binary operations: add, sub, and, or
        # ----------------------------------------
        binary_operations = {
            "add": "M=D+M",
            "sub": "M=M-D",
            "and": "M=D&M",
            "or":  "M=D|M"
        }

        if command in binary_operations:
            emit(
                "@SP",
                "M=M-1",
                "A=M",
                "D=M",
                "A=A-1",
                binary_operations[command]
            )
            return

        # ----------------------------------------
        # Unary operations: neg, not, shifts
        # ----------------------------------------
        unary_operations = {
            "neg":        "M=-M",
            "not":        "M=!M",
            "shiftleft":  "M=M<<",
            "shiftright": "M=M>>"
        }

        if command in unary_operations:
            emit(
                "@SP",
                "A=M-1",
                unary_operations[command]
            )
            return

        # ----------------------------------------
        # Equality comparison: eq
        # ----------------------------------------
        if command == "eq":
            label_id = self.label_counter
            self.label_counter += 1

            true_label = f"EQ_TRUE_{label_id}"
            end_label = f"EQ_END_{label_id}"

            emit(
                # Calculate x - y
                "@SP",
                "M=M-1",
                "A=M",
                "D=M",
                "A=A-1",
                "D=M-D",

                # Jump if equal
                f"@{true_label}",
                "D;JEQ",

                # False: write 0
                "@SP",
                "A=M-1",
                "M=0",
                f"@{end_label}",
                "0;JMP",

                # True: write -1
                f"({true_label})",
                "@SP",
                "A=M-1",
                "M=-1",

                f"({end_label})"
            )
            return

        # ----------------------------------------
        # Greater than / Less than: gt, lt
        # Handles signed overflow correctly
        # ----------------------------------------
        if command in ("gt", "lt"):
            label_id = self.label_counter
            self.label_counter += 1

            prefix = f"{command.upper()}_{label_id}"

            x_negative = f"{prefix}_X_NEG"
            same_sign = f"{prefix}_SAME"
            true_label = f"{prefix}_TRUE"
            false_label = f"{prefix}_FALSE"
            end_label = f"{prefix}_END"

            if command == "gt":
                positive_negative = true_label
                negative_positive = false_label
                comparison_jump = "JGT"
            else:
                positive_negative = false_label
                negative_positive = true_label
                comparison_jump = "JLT"

            emit(
                # Pop y and save it in R13
                "@SP",
                "M=M-1",
                "A=M",
                "D=M",
                "@R13",
                "M=D",

                # Load x and check its sign
                "@SP",
                "A=M-1",
                "D=M",
                f"@{x_negative}",
                "D;JLT",

                # x >= 0: check whether y < 0
                "@R13",
                "D=M",
                f"@{positive_negative}",
                "D;JLT",
                f"@{same_sign}",
                "0;JMP",

                # x < 0: check whether y >= 0
                f"({x_negative})",
                "@R13",
                "D=M",
                f"@{negative_positive}",
                "D;JGE",

                # Same sign: subtraction is safe
                f"({same_sign})",
                "@SP",
                "A=M-1",
                "D=M",
                "@R13",
                "D=D-M",
                f"@{true_label}",
                f"D;{comparison_jump}",

                # False: write 0
                f"({false_label})",
                "@SP",
                "A=M-1",
                "M=0",
                f"@{end_label}",
                "0;JMP",

                # True: write -1
                f"({true_label})",
                "@SP",
                "A=M-1",
                "M=-1",

                f"({end_label})"
            )
            return


        
    
    def write_push_pop(self, command: str, segment: str, index: int) -> None:
        """Translates push and pop VM commands into Hack assembly."""

        def emit(*lines):
            self.output_stream.write("\n".join(lines) + "\n")

        base_segments = {
            "local": "LCL",
            "argument": "ARG",
            "this": "THIS",
            "that": "THAT"
        }

        if command == "C_PUSH":

            if segment == "constant":
                emit(
                    f"@{index}",
                    "D=A"
                )

            elif segment in base_segments:
                emit(
                    f"@{base_segments[segment]}",
                    "D=M",
                    f"@{index}",
                    "A=D+A",
                    "D=M"
                )

            elif segment == "temp":
                emit(
                    f"@{5 + index}",
                    "D=M"
                )

            elif segment == "pointer":
                emit(
                    f"@{3 + index}",
                    "D=M"
                )

            elif segment == "static":
                emit(
                    f"@{self.file_name}.{index}",
                    "D=M"
                )

            # Push D onto the stack
            emit(
                "@SP",
                "A=M",
                "M=D",
                "@SP",
                "M=M+1"
            )

        elif command == "C_POP":

            if segment in base_segments:
                # Calculate the destination address
                emit(
                    f"@{base_segments[segment]}",
                    "D=M",
                    f"@{index}",
                    "D=D+A",
                    "@R13",
                    "M=D"
                )

                # Pop the stack value into D
                emit(
                    "@SP",
                    "M=M-1",
                    "A=M",
                    "D=M"
                )

                # Store D at the destination address
                emit(
                    "@R13",
                    "A=M",
                    "M=D"
                )

            elif segment == "temp":
                emit(
                    "@SP",
                    "M=M-1",
                    "A=M",
                    "D=M",
                    f"@{5 + index}",
                    "M=D"
                )

            elif segment == "pointer":
                emit(
                    "@SP",
                    "M=M-1",
                    "A=M",
                    "D=M",
                    f"@{3 + index}",
                    "M=D"
                )

            elif segment == "static":
                emit(
                    "@SP",
                    "M=M-1",
                    "A=M",
                    "D=M",
                    f"@{self.file_name}.{index}",
                    "M=D"
                )




    def write_label(self, label: str) -> None:
        if self.current_function:
            label = f"{self.current_function}${label}"

        self.output_stream.write(f"({label})\n")
    
    def write_goto(self, label: str) -> None:
        """Writes assembly code that affects the goto command.

        Args:
            label (str): the label to go to.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        if self.current_function:
            label = f"{self.current_function}${label}"

        self.output_stream.write(
            f"@{label}\n"
            "0;JMP\n"
        )
    
    def write_if(self, label: str) -> None:
        """Writes assembly code that affects the if-goto command. 

        Args:
            label (str): the label to go to.
        """
        # This is irrelevant for project 7,
        # you will implement this in project 8!
        if self.current_function:
            label = f"{self.current_function}${label}"

        self.output_stream.write(
            "@SP\n"
            "M=M-1\n"
            "A=M\n"
            "D=M\n"
            f"@{label}\n"
            "D;JNE\n"
        )
    

    def write_function(self, function_name: str, n_vars: int) -> None:
        # Remember which function we are translating
        self.current_function = function_name

        # Mark the function's entry point
        self.output_stream.write(f"({function_name})\n")

        # Initialize all local variables to zero
        for _ in range(n_vars):
            self.write_push_pop("C_PUSH", "constant", 0)

    

    def write_call(self, function_name: str, n_args: int) -> None:

        # Create a unique return address
        caller = self.current_function or self.file_name or "BOOTSTRAP"
        return_label = f"{caller}$ret.{self.label_counter}"
        self.label_counter += 1

        # Helper for writing assembly instructions
        def emit(*lines):
            self.output_stream.write("\n".join(lines) + "\n")

        # Push the value in D onto the stack
        def push_d():
            emit(
                "@SP",
                "A=M",
                "M=D",
                "@SP",
                "M=M+1"
            )

        # 1. Push the return address
        emit(
            f"@{return_label}",
            "D=A"
        )
        push_d()

        # 2. Save the caller's segment pointers
        for segment in ("LCL", "ARG", "THIS", "THAT"):
            emit(
                f"@{segment}",
                "D=M"
            )
            push_d()

        # 3. ARG = SP - 5 - n_args
        emit(
            "@SP",
            "D=M",
            "@5",
            "D=D-A",
            f"@{n_args}",
            "D=D-A",
            "@ARG",
            "M=D"
        )

        # 4. LCL = SP
        emit(
            "@SP",
            "D=M",
            "@LCL",
            "M=D"
        )

        # 5. Jump to the called function
        emit(
            f"@{function_name}",
            "0;JMP"
        )

        # 6. Return address label
        emit(f"({return_label})")

    

    def write_return(self) -> None:

        def emit(*lines):
            self.output_stream.write("\n".join(lines) + "\n")

        # 1. FRAME = LCL
        emit(
            "@LCL",
            "D=M",
            "@R13",
            "M=D"
        )

        # 2. RET = *(FRAME - 5)
        emit(
            "@R13",
            "D=M",
            "@5",
            "A=D-A",
            "D=M",
            "@R14",
            "M=D"
        )

        # 3. *ARG = pop()
        emit(
            "@SP",
            "AM=M-1",
            "D=M",
            "@ARG",
            "A=M",
            "M=D"
        )

        # 4. SP = ARG + 1
        emit(
            "@ARG",
            "D=M+1",
            "@SP",
            "M=D"
        )

        # 5. Restore the caller's segments
        saved_segments = [
            ("THAT", 1),
            ("THIS", 2),
            ("ARG", 3),
            ("LCL", 4)
        ]

        for segment, offset in saved_segments:
            emit(
                "@R13",
                "D=M",
                f"@{offset}",
                "A=D-A",
                "D=M",
                f"@{segment}",
                "M=D"
            )

        # 6. Jump to the return address
        emit(
            "@R14",
            "A=M",
            "0;JMP"
        )
    
    def write_init(self) -> None:
        # Initialize the stack pointer
        self.output_stream.write(
            "@256\n"
            "D=A\n"
            "@SP\n"
            "M=D\n"
        )

        # Call the operating system initialization function
        self.write_call("Sys.init", 0)


