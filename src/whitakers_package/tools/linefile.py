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
from typing import Final, Optional, TextIO, BinaryIO
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path
import sys

# --- Dependencies (Imported from previously migrated modules) ---
from ..latin_utils.latin_utils_latin_file_name import LATIN_FILE_NAMES
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import (
    DictionaryEntry, NullDictionaryEntry, DictionaryEntryIOService
)
from ..dictionary_package.latin_utils_dictionary_package import (
    DictionaryKind, DictionaryPackageService
)
from ..words_engine.words_engine_word_package import WordPackageService

# --- Exceptions ---

class LinefileError(Exception):
    """Base exception for the linefile utility."""
    pass

class InvalidDictionaryKindError(LinefileError):
    """Raised when the user provides an unsupported dictionary identifier."""
    pass

# --- Migration Service ---

class LinefileService:
    """
    Expert migration of the Linefile Ada procedure to Python 3.12+.
    Converts a binary DICTFILE into a standard text DICTLINE format.
    """

    def __init__(self):
        self.d_k: DictionaryKind = DictionaryKind.General
        self.de: DictionaryEntry = NullDictionaryEntry

    def get_user_choice(self) -> DictionaryKind:
        """
        Implementation of the interactive dictionary selection logic.
        """
        print("Takes a DICTFILE.D_K and produces a DICTLINE.D_K")
        
        # -- ADA comment: Put ("What dictionary to convert, GENERAL or SPECIAL  (Reply G or S) =>");
        prompt = "What dictionary to convert, GENERAL or SPECIAL  (Reply G or S) => "
        
        try:
            line = input(prompt).strip().upper()
            if not line:
                return DictionaryKind.General
            
            match line[0]:
                case 'G':
                    return DictionaryKind.General
                case 'S':
                    return DictionaryKind.Special
                case _:
                    print("No such dictionary")
                    # -- ADA comment: raise Text_IO.Data_Error;
                    raise InvalidDictionaryKindError("User entered invalid dictionary identifier")
        except EOFError:
            raise LinefileError("Input stream closed unexpectedly")

    def run(self) -> None:
        """
        Main execution loop for binary-to-text conversion.
        """
        # 1. Selection logic
        try:
            self.d_k = self.get_user_choice()
        except InvalidDictionaryKindError:
            return

        # 2. File Path Resolution
        ext = DictionaryPackageService.EXTENSIONS[self.d_k].strip()
        
        # -- ADA comment: Open (Dictfile, In_File, Dict_File_Name & '.' & Ext (D_K));
        input_filename = f"{LATIN_FILE_NAMES.dict_file_name}.{ext}"
        
        # -- ADA comment: Create (Output, Out_File, "DICT_NEW." & Ext (D_K));
        output_filename = f"DICT_NEW.{ext}"

        try:
            # 3. Stream Processing Loop
            # Use binary mode for reading the direct IO Dictfile and text mode for the Output Dictline
            with open(input_filename, "rb") as dictfile, open(output_filename, "w", encoding="ascii") as output:
                while True:
                    # Logic: Read binary Dictionary_Entry record using Direct_IO parity
                    # -- ADA comment: Read (Dictfile, De);
                    raw_bytes = dictfile.read(WordPackageService.DICT_RECORD_SIZE)
                    if not raw_bytes:  # Replicates 'while not End_Of_File'
                        break
                    
                    self.de, _ = DictionaryEntryIOService.from_bytes(raw_bytes)
                    
                    # Logic: Format and Put to DICTLINE (Text Output)
                    # -- ADA comment: Put (Output, De);
                    # -- ADA comment: Text_IO.New_Line (Output);
                    output.write(DictionaryEntryIOService.put_to_string(self.de) + "\n")
                    
            print(f"Conversion complete: {output_filename}")

        except FileNotFoundError:
            raise LinefileError(f"Required file {input_filename} not found in path")
        except Exception as e:
            raise LinefileError(f"Fatal error during dictionary conversion: {e}")

# --- Public API Stub (.pyi equivalent) ---

"""
class LinefileService:
    def get_user_choice(self) -> DictionaryKind: ...
    def run(self) -> None: ...
"""

# --- Execution Entry Point ---

if __name__ == "__main__":
    try:
        service = LinefileService()
        service.run()
    except LinefileError as e:
        print(f"Error: {e}")