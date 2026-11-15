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
from whitakers_package.inflections_package.latin_utils_inflections_package import PartOfSpeechType
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import StemType,NullStemType , StemTypeIOService
# --- Core Data Model ---



# --- Migration Service ---
class PrefixEntryIOService:
    from  .support_utils_addons_package import PrefixEntry
    DEFAULT_WIDTH: int = (PartOfSpeechType.get_str_width() + 1 + 
                          PartOfSpeechType.get_str_width())

    @staticmethod
    def from_string(s: str) -> Tuple[PrefixEntry, int]:
        tokens = s.split()
        root_pofs = PartOfSpeechType[tokens[0].upper()]
        target_pofs = PartOfSpeechType[tokens[1].upper()]
        
        parsed_len = s.find(tokens[1]) + len(tokens[1])
        return PrefixEntry(root=root_pofs, target=target_pofs), parsed_len

    @staticmethod
    def to_string(entry: PrefixEntry) -> str:
        return f"{entry.root.name} {entry.target.name}"

    @staticmethod
    def from_bytes(b: bytes) -> PrefixEntry:
        root_val, target_val = struct.unpack('ii', b[:8])
        return PrefixEntry(root=PartOfSpeechType(root_val), target=PartOfSpeechType(target_val))

    @staticmethod
    def to_bytes(entry: PrefixEntry) -> bytes:
        return struct.pack('ii', entry.root.value, entry.target.value)

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .addons_package import PrefixEntry

class PrefixEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PrefixEntry, int]: ...
    @staticmethod
    def put_to_string(item: PrefixEntry, buffer_length: int = 40) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PrefixEntry) -> None: ...
    @staticmethod
    def get_from_file(file: TextIO) -> PrefixEntry: ...
"""
