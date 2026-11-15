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
from typing import Final, TextIO, Tuple
from pydantic import BaseModel, Field, ConfigDict

from .latin_utils_inflections_package import StemType

# --- Constants ---
MAX_STEM_SIZE: Final[int] = 18
NULL_STEM_TYPE: Final[str] = " " * MAX_STEM_SIZE


# StemType is a string, so this conversion should be fairly easy.
class StemTypeIOService:
    """
    Migration of the Stem_Type_IO package body.
    Handles the parsing and formatting of stems from text streams, strings, and binaries.
    """
    DEFAULT_WIDTH: Final[int] = MAX_STEM_SIZE

    @staticmethod
    def get_from_file(file: TextIO) -> StemType:
        """
        Implementation of procedure Get (File : in File_Type; Item : out Stem_Type).
        """
        chars = list(NULL_STEM_TYPE)
        for i in range(StemTypeIOService.DEFAULT_WIDTH):
            c = file.read(1)
            # Exit loop if EOF or not alphabetical
            if not c or not (('A' <= c <= 'Z') or ('a' <= c <= 'z')):
                break
            chars[i] = c
        return "".join(chars)

    @staticmethod
    def get_from_stdin() -> StemType:
        """
        Implementation of procedure Get (Item : out Stem_Type).
        Reads from Standard IO.
        """
        chars = list(NULL_STEM_TYPE)
        for i in range(StemTypeIOService.DEFAULT_WIDTH):
            c = sys.stdin.read(1)
            if not c or not (('A' <= c <= 'Z') or ('a' <= c <= 'z')):
                break
            chars[i] = c
        return "".join(chars).ljust(StemTypeIOService.DEFAULT_WIDTH)

    @staticmethod
    def put_to_file(file: TextIO, item: StemType) -> None:
        """
        Implementation of procedure Put (File : in File_Type; Item : in Stem_Type).
        """
        # Ensure it conforms to exact fixed width output
        file.write(item.ljust(StemTypeIOService.DEFAULT_WIDTH)[:StemTypeIOService.DEFAULT_WIDTH])

    @staticmethod
    def put_to_stdout(item: StemType) -> None:
        """
        Implementation of procedure Put (Item : in Stem_Type).
        Writes to Standard IO.
        """
        sys.stdout.write(item.ljust(StemTypeIOService.DEFAULT_WIDTH)[:StemTypeIOService.DEFAULT_WIDTH])

    @staticmethod
    def get_from_string(source: str) -> Tuple[StemType, int]:
        """
        Implementation of procedure Get (Source : in String; Target : out Stem_Type; Last : out Integer).
        Reads alphabetical characters until a non-alpha character or width limit is reached.
        """
        for i, char in enumerate(source) :
            if char.isspace():
                return (source[0:i],i)
        return (source,len(source))

    @staticmethod
    def put_to_string(item: StemType) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Stem_Type).
        Returns the fixed-width stem string.
        """
        return item.ljust(StemTypeIOService.DEFAULT_WIDTH)

    @staticmethod
    def to_bytes(item: StemType) -> bytes:
        """
        Serializes the stem type to a fixed-width binary format.
        """
        # 'item' is a string, so we can call string methods directly on it
        return item.ljust(StemTypeIOService.DEFAULT_WIDTH)[:StemTypeIOService.DEFAULT_WIDTH].encode('ascii')

    @staticmethod
    def from_bytes(raw_bytes: bytes,offset:int = 0) -> Tuple[StemType,int] :
        """
        Deserializes the stem type from a fixed-width binary format.
        """
        decoded = raw_bytes[offset:StemTypeIOService.DEFAULT_WIDTH+offset].decode('ascii', errors='ignore')
        # Re-apply the rigid structure rule (must be padded and exactly max length)
        padded = decoded.ljust(StemTypeIOService.DEFAULT_WIDTH)[:StemTypeIOService.DEFAULT_WIDTH]
        
        # 'padded' is a string, which satisfies the StemType = str alias
        return (padded,StemTypeIOService.DEFAULT_WIDTH)
