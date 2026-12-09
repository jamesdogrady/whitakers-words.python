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

from typing import TextIO, Annotated, Tuple, Final
from pydantic import BaseModel, Field, StringConstraints, ConfigDict

from ..inflections_package import QualityRecord, NullQualityRecord, QualityRecordIOService, MAX_STEM_SIZE
from ..dictionary_package import KindEntryIOService
from ..dictionary_package.latin_utils_dictionary_package_translation_record_io import TranslationRecordIOService


class UniqueEntryError(Exception):
    """Base exception for UniqueEntry IO operations."""
    pass


from .support_utils_line_stuff import UniqueEntry
    
# --- Main IO Module ---

class UniqueEntryIOService :
    @staticmethod
    def get_from_string(buffer: str) -> Tuple[UniqueEntry, int]:
        """
        Translates 'procedure Get (S : in String; P : out Unique_Entry; Last : out Integer)'
        Returns the parsed object and the 'Last' index.
        """
        try:
            stem = buffer[:MAX_STEM_SIZE].strip()
            l_idx = MAX_STEM_SIZE

            qual, q_last = QualityRecordIOService.get_from_string(buffer[l_idx:])
            l_idx += q_last

            kind, k_last = KindEntryIOService.get_from_string(buffer[l_idx:], qual.pofs)
            l_idx += k_last

            tran, t_last = TranslationRecordIOService.get_from_string(buffer[l_idx:])
            last = l_idx + t_last

            entry = UniqueEntry(stem=stem, qual=qual, kind=kind, tran=tran)
            return entry, last
        except (IndexError, ValueError) as e:
            raise UniqueEntryError(f"String buffer parsing failed: {e}")

    @staticmethod
    def put_to_string(entry: UniqueEntry) -> str:
        """
        Translates 'procedure Put (S : out String; P : in Unique_Entry)'
        Pythonic approach returns the formatted string.
        """
        parts = [
            f"{entry.stem:<{MAX_STEM_SIZE}}",
            QualityRecordIOService.put_to_string(entry.qual),
            KindEntryIOService.put_to_string(entry.kind),
            TranslationRecordIOService.put_to_string(entry.tran),
        ]
        return " ".join(part for part in parts if part)
    