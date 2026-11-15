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
from typing import Final, TextIO, Tuple
from pydantic import BaseModel, Field, ConfigDict

from ..inflections_package.latin_utils_inflections_package import PartOfSpeechType

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import StemType, StemKeyType,StemTypeIOService,NullStemType
# --- Migration Service ---. . 

"""
class SuffixEntryIOService:
    from  .support_utils_addons_package import SuffixEntry,TargetEntry
    DEFAULT_WIDTH: int = (PartOfSpeechType.get_str_width() + 1 + 2 + 1 +
                          TargetEntryIOService.DEFAULT_WIDTH + 1 + 2)

    @staticmethod
    def from_string(s: str) -> Tuple[SuffixEntry, int]:
        tokens = s.split()
        root_pofs = PartOfSpeechType[tokens.pop(0).upper()]
        root_key = int(tokens.pop(0))
        target_key = int(tokens.pop(-1))
        
        target_str = " ".join(tokens)
        target_entry, _ = TargetEntryIOService.from_string(target_str)
        
        return SuffixEntry(
            root=root_pofs, root_key=root_key,
            target=target_entry, target_key=target_key
        ), len(s)

    @staticmethod
    def to_string(entry: SuffixEntry) -> str:
        return f"{entry.root.name} {entry.root_key} {TargetEntryIOService.to_string(entry.target)} {entry.target_key}"

    @staticmethod
    def from_bytes(b: bytes) -> SuffixEntry:
        root_val, root_key = struct.unpack('ii', b[:8])
        target_entry = TargetEntryIOService.from_bytes(b[8:-4])
        target_key = struct.unpack('i', b[-4:])[0]
        return SuffixEntry(root=PartOfSpeechType(root_val), root_key=root_key, target=target_entry, target_key=target_key)

    @staticmethod
    def to_bytes(entry: SuffixEntry) -> bytes:
        b = struct.pack('ii', entry.root.value, entry.root_key)
        b += TargetEntryIOService.to_bytes(entry.target)
        b += struct.pack('i', entry.target_key)
        return b
# --- Public API Stub (.pyi equivalent) ---

"""
"""
from typing import TextIO, Tuple
from .addons_package import SuffixEntry

class SuffixEntryIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[SuffixEntry, int]: ...
    @staticmethod
    def put_to_string(item: SuffixEntry, buffer_length: int = 50) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: SuffixEntry) -> None: ...
    @staticmethod
    def get_from_file(file: TextIO) -> SuffixEntry: ...
"""
