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

import sys
from typing import Final, Optional
from pydantic import BaseModel, Field


# --- External Context (Simulated) ---

# --- Migration Service ---

from .latin_utils_all_config import config
class PrefaceService:

    """
    Expert migration of Latin_Utils.Preface to Python 3.12+.
    Provides a controlled output stream for dictionary headers and metadata reports,
    allowing for silence based on configuration #[cite: 5384-5386].
    """

    @staticmethod
    def put_string(item: str) -> None:
        """
        Implementation of procedure Put (Item : String).
        Writes a string to standard output if not suppressed.
        """
        if not config.suppress_preface:
            sys.stdout.write(item)
            sys.stdout.flush()

    @staticmethod
    def set_col(to: int) -> None:
        """
        Implementation of procedure Set_Col (To : Ada.Text_IO.Positive_Count).
        Preserves the API surface for column-based visual alignment.
        Note: Python's standard output stream does not track columns natively; 
        this is provided for logic parity and should be coordinated with higher-level
        formatting or terminal-specific escape codes.
        """
        if not config.suppress_preface:
            # Placeholder for column tracking logic if required for CLI formatting
            pass

    @staticmethod
    def put_line(item: str) -> None:
        """
        Implementation of procedure Put_Line (Item : String).
        Writes a string followed by a newline#[cite: 5385].
        """
        #print("put line",config.suppress_preface,item)
        if not config.suppress_preface:
            print(item)

    @staticmethod
    def new_line(spacing: int = 1) -> None:
        """
        Implementation of procedure New_Line (Spacing : Ada.Text_IO.Positive_Count := 1).
        Outputs the specified number of line breaks#[cite: 5385].
        """
        if not config.suppress_preface:
            if spacing > 0:
                # print() adds one newline by default
                print("\n" * (spacing - 1))

    @staticmethod
    def put_int(item: int, width: Optional[int] = None) -> None:
        """
        Implementation of procedure Put (Item : Integer; Width : Ada.Text_IO.Field).
        Writes an integer with optional right-justified padding#[cite: 5386].
        """
        if not config.suppress_preface:
            if width and width > 0:
                sys.stdout.write(f"{item:>{width}}")
            else:
                sys.stdout.write(str(item))
            sys.stdout.flush()

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import Optional

class PrefaceService:
    @staticmethod
    def put_string(item: str) -> None: ...
    @staticmethod
    def set_col(to: int) -> None: ...
    @staticmethod
    def put_line(item: str) -> None: ...
    @staticmethod
    def new_line(spacing: int = 1) -> None: ...
    @staticmethod
    def put_int(item: int, width: Optional[int] = None) -> None: ...
"""
