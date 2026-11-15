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
from typing import TextIO, Tuple, Optional
from pydantic import BaseModel, ConfigDict

# --- Core Data Model ---

class InterjectionRecord(BaseModel):
    """
    Expert migration of the Interjection_Record from Ada to Python 3.12+.
    Represents the inflectional metadata of a Latin interjection.
    
    In Whitaker's WORDS system, interjections (like conjunctions) are null records 
    because they do not inflect and thus require no internal state storage for 
    case, number, or gender #[cite: 3003-3004].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)


# --- Migration Service ---

class InterjectionRecordIOService:
    """
    Migration of the Interjection_Record_IO package body.
    Handles fixed-width parsing and formatting for interjection inflection metadata.
    """

    @staticmethod
    def get_from_string(source: str) -> Tuple[InterjectionRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Interjection_Record; Last : out Integer).
        Returns a null record and indicates that no characters were consumed #[cite: 3009-3010].
        """
        # Ada: Target := Null_Interjection_Record; Last := Source'First - 1; #[cite: 3009-3010]
        # In Python, we return the record and the offset 0 to signify no consumption.
        return InterjectionRecord(), 0

    @staticmethod
    def put_to_string(item: InterjectionRecord) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Interjection_Record).
        Returns a space-filled string to maintain column alignment in report files.
        """
        length = 20;
        # Ada: Target := (others => ' '); 
        # Standard record width for these inflection blocks is typically 20 characters.
        return " ".ljust(length," ")

    @staticmethod
    def put_to_file(file: TextIO, item: InterjectionRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Interjection_Record).
        In the Ada source, this is a null operation #[cite: 3007-3008].
        """
        # Ada: procedure Put is null; #[cite: 3007-3008]
        pass

    @staticmethod
    def to_bytes(item: InterjectionRecord) -> bytes:
        """
        Implements direct Ada structure output to binary.
        As a null record, it occupies 0 bytes.
        """
        return b""

    @staticmethod
    def from_bytes(data: bytes) -> Tuple[InterjectionRecord ,int   ] :
        """
        Implements direct Ada structure input from binary.
        Returns a newly instantiated null record and consumes 0 bytes of the buffer.
        """
        return InterjectionRecord(),0
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import InterjectionRecord

class InterjectionRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[InterjectionRecord, int]: ...
    @staticmethod
    def put_to_string(length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: InterjectionRecord) -> None: ...
"""
