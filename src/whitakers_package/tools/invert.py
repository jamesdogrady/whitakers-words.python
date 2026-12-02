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
from typing import Final, Optional, TextIO, Tuple
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sys

# --- Dependencies (Simulated from Latin_Utils) ---
from ..latin_utils import StringsPackage

# --- Core Data Models ---

class InvertParameters(BaseModel):
    """
    Expert migration of parameters for the Invert utility.
    Enforces that column indices are positive integers.
    """
    model_config = ConfigDict(validate_assignment=True)

    n1: int = Field(ge=1, description="Start column for inversion (1-based)")
    n2: int = Field(ge=1, description="End column for inversion (1-based)")


# --- Migration Service ---

class InvertService:
    """
    Expert migration of the 'Invert' Ada utility to Python 3.12+.
    Inverts or reverses the order of specific character columns in a text file.
    Commonly used for processing dictionary data with reversed stems.
    """

    def __init__(self, input_path: str = "INVERT.IN", output_path: str = "INVERT.OUT"):
        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

    @staticmethod
    def invert_string(s: str) -> str:
        """
        Implementation of the internal function Invert (S : String).
        Reverses the string content while maintaining original length via padding.
        """
        # Logic: Reverse the entire segment
        # -- ADA comment: for I in 1 .. T'Length loop T (I) := S (S'Last - I + 1);
        reversed_content = s[::-1]
        
        # -- ADA comment: return Head (Trim (T), S'Length);
        # This keeps the reversed text at the front and pads with spaces to the original length
        trimmed = reversed_content.strip()
        return StringsPackage.head(trimmed, len(s))

    def get_user_parameters(self) -> InvertParameters:
        """
        Interactively retrieves N1 and N2 column bounds.
        """
        print("Inverts/reverses the order of columns N1 .. N2 of INVERT.IN -> INVERT.OUT")
        try:
            # -- ADA comment: Put ("Give an N1 and N2 => "); Get_Line (Parm, Last);
            raw_input = input("Give an N1 and N2 => ").split()
            if len(raw_input) < 2:
                raise ValueError("Expected two integer values for N1 and N2")
            
            return InvertParameters(n1=int(raw_input[0]), n2=int(raw_input[1]))
        except (ValueError, EOFError) as e:
            print(f"Invalid input: {e}")
            sys.exit(1)

    def run(self) -> None:
        """
        Main execution loop: reads INVERT.IN and writes the modified lines to INVERT.OUT.
        """
        params = self.get_user_parameters()
        
        if not self.input_path.exists():
            print(f"Error: {self.input_path} not found.")
            return

        # Indices for Python slicing (Adjusting 1-based Ada to 0-based Python)
        # Ada: Line (N1 .. N2) -> Python: line[n1-1 : n2]
        start_idx = params.n1 - 1
        end_idx = params.n2

        try:
            # -- ADA comment: Create (Output, Out_File, "INVERT.OUT");
            # -- ADA comment: Open (Input, In_File, "INVERT.IN");
            with open(self.input_path, "r", encoding="ascii") as input_file, \
                 open(self.output_path, "w", encoding="ascii") as output_file:
                
                # -- ADA comment: while not End_Of_File (Input) loop
                for line in input_file:
                    raw_line = line.rstrip('\n')
                    
                    # Logic: Only invert if the line is long enough to contain the range
                    if len(raw_line) >= params.n2:
                        # -- ADA comment: Line (N1 .. N2)  := Invert (Line (N1 .. N2));
                        segment = raw_line[start_idx:end_idx]
                        inverted_segment = self.invert_string(segment)
                        
                        # Re-assemble the line
                        new_line = (
                            raw_line[:start_idx] + 
                            inverted_segment + 
                            raw_line[end_idx:]
                        )
                    else:
                        new_line = raw_line
                    
                    # -- ADA comment: Put ('.');
                    print('.', end='', flush=True)

                    # -- ADA comment: Put_Line (Output, Line (1 .. Last));
                    output_file.write(new_line + "\n")

            print("\nInversion complete.")

        except Exception as e:
            # -- ADA comment: when others => Close (Output);
            print(f"\nFatal error during processing: {e}")

# --- Execution Entry Point ---

if __name__ == "__main__":
    service = InvertService()
    service.run()