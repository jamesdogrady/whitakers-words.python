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
from enum import Enum, auto
from typing import Final, Optional, TextIO, BinaryIO, Self
from pydantic import BaseModel, Field, ConfigDict
from pathlib import Path

# --- Dependencies (Imported from previously migrated modules) ---
# --- Dependencies (Imported from previously migrated modules) ---
from ..latin_utils.latin_utils_latin_file_name import LATIN_FILE_NAMES
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import NullDictionaryEntry, DictionaryEntry, DictionaryEntryIOService
from ..dictionary_package.latin_utils_dictionary_package import DictionaryKind, DictionaryPackageService
from ..words_engine.words_engine_word_package import WordPackageService

# --- Exceptions ---

class Fil2DictError(Exception):
    """Base exception for the fil2dict utility."""
    pass

class InvalidDictionaryKindError(Fil2DictError):
    """Raised when the user provides an unsupported dictionary identifier."""
    pass

# --- Migration Service ---

class Fil2DictService:
    """
    Expert migration of the Fil2dict Ada procedure to Python 3.12+.
    Reconstructs a DICTLINE (text format) from a binary DICTFILE.
    """

    def __init__(self):
        self.d_k: DictionaryKind = DictionaryKind.Xxx
        self.de: DictionaryEntry = NullDictionaryEntry

    def get_user_choice(self) -> DictionaryKind:
        """
        Implementation of the interactive dictionary selection logic.
        """
        print("Takes a DICTFILE.D_K and reconstructs the DICTLINE.D_K it came from")
        
        # -- ADA comment: Put ("What dictionary to list, GENERAL or SPECIAL  (Reply G or S) =>");
        prompt = "What dictionary to list, GENERAL or SPECIAL  (Reply G or S) =>"
        
        try:
            line = input(prompt).strip().upper()
            if not line:
                return DictionaryKind.Xxx
            
            match line[0]:
                case 'G':
                    return DictionaryKind.General
                case 'S':
                    return DictionaryKind.Special
                case _:
                    print("No such dictionary")
                    raise InvalidDictionaryKindError("User entered invalid dictionary identifier")
        except EOFError:
            raise Fil2DictError("Input stream closed unexpectedly")

    def run(self) -> None:
        """
        Main execution loop for binary-to-text reconstruction.
        """
        # 1. Selection logic
        self.d_k = self.get_user_choice()
        if self.d_k == DictionaryKind.Xxx:
            return

        # 2. File Path Resolution 
        ext = DictionaryPackageService.EXTENSIONS[self.d_k].strip()
        
        # -- ADA comment: Dict_IO.Open (Dictfile, In_File, Dict_File_Name & '.' & Ext (D_K));
        input_filename = f"{LATIN_FILE_NAMES.dict_file_name}.{ext}"
        
        # -- ADA comment: Create (Dictline, Out_File, Dict_Line_Name & ".NEW");
        output_filename = f"{LATIN_FILE_NAMES.dict_line_name}.NEW"

        try:
            # 3. Stream Processing Loop 
            # Use binary mode for the input DICTFILE and text mode for the output DICTLINE
            with open(input_filename, "rb") as dictfile, open(output_filename, "w", encoding="ascii") as dictline:
                while True:
                    # Logic: Read binary Dictionary_Entry record 
                    # Assuming DICT_RECORD_SIZE is the fixed binary width of a DictionaryEntry
                    raw_bytes = dictfile.read(WordPackageService.DICT_RECORD_SIZE)
                    if not raw_bytes:  # Replicates 'while not End_Of_File (Dictfile)'
                        break
                    
                    self.de, _ = DictionaryEntryIOService.from_bytes(raw_bytes)
                    
                    # Logic: Format and Put to DICTLINE (Text Output) 
                    dictline.write(DictionaryEntryIOService.put_to_string(self.de) + "\n")
                    
            print(f"Reconstruction complete: {output_filename}")

        except FileNotFoundError:
            raise Fil2DictError(f"Required file {input_filename} not found in path")
        except Exception as e:
            raise Fil2DictError(f"Fatal error during dictionary reconstruction: {e}")

# --- Execution Entry Point ---

if __name__ == "__main__":
    try:
        service = Fil2DictService()
        service.run()
    except Fil2DictError as e:
        print(f"Error: {e}")