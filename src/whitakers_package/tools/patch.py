#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

from __future__ import annotations
import sys
from pathlib import Path
from typing import Final, Optional
from pydantic import BaseModel, Field, ConfigDict, ValidationError

# --- Exceptions ---

class PatchError(Exception):
    """Base exception for the Patch utility."""
    pass


# --- Data Models ---

class PatchParams(BaseModel):
    """
    Expert migration of parameters for the Patch utility.
    Enforces non-negative constraints for padding to ensure valid gap size.
    """
    model_config = ConfigDict(validate_assignment=True)

    input_path_1: Path
    input_path_2: Path
    output_path: Path
    n_blanks: int = Field(default=0, ge=0, description="Number of blank columns between files")


# --- Migration Service ---

class PatchService:
    """
    Expert migration of the 'Patch' Ada utility to Python 3.12+.
    Processes two files in parallel, joining corresponding lines into columns 
    with a user-defined spacing.
    """

    @staticmethod
    def run_interactive() -> None:
        """
        Interactive entry point replicating the procedural I/O workflow.
        """
        print("Takes in two files and produces a third which is the pair")
        print("as columns with N blanks between")
        print("Does this while there are corresponding lines in both files")

        try:
            # Input prompts matching Ada Put/Get_Line sequence
            f1_name = input("What is first file to PATCH from =>").strip()
            print("=> ")
            print("Opened first input file")
            
            f2_name = input("What is second file to PATCH from =>").strip()
            print("=> ")
            print("Opened second input file")

            # Retrieving gap width
            n_input = input("How many blank columns to leave between =>").strip()
            n = int(n_input)
            print() # Mirrors Ada's New_Line

            # Output file resolution
            out_name = input("Where to put the resulting PATCHed file =>").strip()
            print("=> ")
            print("Created PATCHed output file")

            params = PatchParams(
                input_path_1=Path(f1_name),
                input_path_2=Path(f2_name),
                output_path=Path(out_name),
                n_blanks=n
            )

            PatchService.execute(params)
            print("Finshed PATCH")

        except (ValueError, ValidationError) as e:
            print(f"Invalid input or parameter constraint violation: {e}")
            sys.exit(1)
        except PatchError as e:
            print(f"Patch operation failed: {e}")
            sys.exit(1)
        except Exception:
            # Catch-all mirroring 'when others' block
            print("Unexpected exception in PATCH")
            sys.exit(1)

    @staticmethod
    def execute(params: PatchParams) -> None:
        """
        Core logic for side-by-side file patching.
        Iterates through files while lines exist in both.
        """
        if not params.input_path_1.exists():
            raise PatchError(f"First input file not found: {params.input_path_1}")
        if not params.input_path_2.exists():
            raise PatchError(f"Second input file not found: {params.input_path_2}")

        try:
            # Parallel file processing using context managers
            with (
                open(params.input_path_1, "r", encoding="utf-8") as f1,
                open(params.input_path_2, "r", encoding="utf-8") as f2,
                open(params.output_path, "w", encoding="utf-8") as out
            ):
                # Replicates logic: while not End_Of_File (F1) and not End_Of_File (F2) 
                # Python's zip handles the simultaneous termination logic natively.
                gap = " " * params.n_blanks
                for line1, line2 in zip(f1, f2):
                    # Replicate line concatenation logic
                    # We strip original newlines to control the output format precisely.
                    clean_l1 = line1.rstrip("\n\r")
                    clean_l2 = line2.rstrip("\n\r")
                    out.write(f"{clean_l1}{gap}{clean_l2}\n")

        except Exception as e:
            # Exception safety parity with Whitaker's catch-all
            raise PatchError(f"Unexpected error during file processing: {e}")

if __name__ == "__main__":
    PatchService.run_interactive()