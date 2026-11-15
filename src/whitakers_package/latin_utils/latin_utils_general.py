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

import asyncio
from typing import Final
from .dictionary_package import DictionaryKind

# --- Custom Exceptions ---

class GeneralError(Exception):
    """Base exception for Latin_Utils.General operations#[cite: 2539]."""
    pass

class DataError(GeneralError):
    """Raised when dictionary selection input is invalid."""
    pass

# --- Migration Service ---

class GeneralService:
    """
    Expert migration of Latin_Utils.General to Python 3.12+.
    Provides common functionality used across multiple main files that doesn't 
    fit elsewhere due to dependency graphs#[cite: 2539].
    """

    @staticmethod
    async def load_dictionary() -> DictionaryKind:
        """
        Implementation of procedure Load_Dictionary.
        Interactively prompts the user to select a dictionary kind (General or Special).
        
        Returns:
            The selected DictionaryKind.
            
        Raises:
            DataError: If the user provides an invalid dictionary selection.
        """
        # Ada: Ada.Text_IO.Put ("What dictionary to use... =>"); #[cite: 2548]
        prompt: Final[str] = "What dictionary to use, GENERAL or SPECIAL (Reply G or S) => "
        
        try:
            # Python's input() is blocking; in an asyncio environment, this would 
            # ideally be handled via a non-blocking stream reader, but for 
            # CLI parity with Whitaker's original tool, we use standard input.
            user_input = input(prompt).strip().lower() #[cite: 2549]
            
            if not user_input:
                # Corresponds to 'if Last > 0' check in Ada 
                raise DataError("No input received.")

            # Logic: Check the first character to determine kind 
            if user_input.startswith('g'):
                return DictionaryKind.General #[cite: 2549]
            
            elif user_input.startswith('s'):
                return DictionaryKind.Special #[cite: 2550]
            
            else:
                # Ada: Ada.Text_IO.Put_Line ("No such dictionary"); raise Data_Error; 
                print("No such dictionary")
                raise DataError(f"Invalid dictionary selection: '{user_input}'")

        except EOFError:
            raise DataError("Input stream closed unexpectedly.")

# --- Public API Stub (.pyi equivalent) ---

"""
from .dictionary_package import DictionaryKind

class GeneralService:
    @staticmethod
    async def load_dictionary() -> DictionaryKind: ...
"""
