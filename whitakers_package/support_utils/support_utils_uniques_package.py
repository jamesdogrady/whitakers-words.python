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
from typing import Dict, Final, List, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package import (
    StemType, QualityRecord,NullQualityRecord,
    NullStemType 
)
from ..dictionary_package import (
     KindEntry,NullKindEntry,Null_MNPC
)
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry,NullDictionaryEntry


# --- Core Data Models ---

class UniqueItem(BaseModel):
    """
    Expert migration of Unique_Item record.
    Represents a node in the linked list of unique/irregular Latin words.
    """
    model_config = ConfigDict(validate_assignment=True)

    stem: StemType = Field(default=NullStemType, alias="Stem")
    qual: QualityRecord = Field(default=NullQualityRecord, alias="Qual")
    kind: KindEntry = Field(default_factory=KindEntry, alias="Kind")
    mnpc: int = Field(default=0 , alias="MNPC")
    succ: Optional[UniqueItem] = Field(default=None, alias="Succ")


# --- Migrat# --- Core Data Models ---

class UniqueItem(BaseModel):
    """
    Expert migration of Unique_Item record .
    Represents a node in the linked list of unique/irregular Latin words.
    """
    model_config = ConfigDict(validate_assignment=True, populate_by_name=True)

    stem: StemType = Field(default=NullStemType, alias="Stem")
    qual: QualityRecord = Field(default=NullQualityRecord, alias="Qual")
    kind: KindEntry = Field(default=NullKindEntry, alias="Kind")
    mnpc: int = Field(default=Null_MNPC, alias="MNPC")
    succ: Optional[UniqueItem] = Field(default=None, alias="Succ")


class UniquesPackage:
    """
    Expert migration of Support_Utils.Uniques_Package .
    Manages the lookup tables for unique Latin stems and their corresponding 
    dictionary entries.
    """

    def __init__(self):
        # Maps 'a'..'z' to the head of a UniqueItem linked list [cite: 1363-1364]
        # Replicates: type Latin_Uniques is array (Character range 'a' .. 'z') of Unique_List;
        self.unq: Dict[str, Optional[UniqueItem]] = {
            chr(i): None for i in range(ord('a'), ord('z') + 1)
        }

        # Fixed-size array of dictionary entries for unique words 
        # Replicates: Uniques_De : Uniques_De_Array (1 .. 100);
        # We use size 101 to maintain 1-based indexing parity.
        self.uniques_de: List[DictionaryEntry] = [
            NullDictionaryEntry for _ in range(101)
        ]

    def get_normalized_char(self, char: str) -> str:
        """
        Applies Whitaker's normalization for character bucket selection.
        Treats 'v' as 'u' and 'j' as 'i' for indexing purposes.
        """
        c = char.lower()
        if c == 'v': return 'u'
        if c == 'j': return 'i'
        return c

    def get_unique_list(self, char: str) -> Optional[UniqueItem]:
        """
        Retrieves the list of unique entries for a specific character.
        Automatically applies normalization to the input character.
        """
        norm_char = self.get_normalized_char(char)
        return self.unq.get(norm_char)

    def set_unique_list(self, char: str, head: UniqueItem) -> None:
        """
        Sets the head of the unique list for a character bucket.
        Used during the Initialize_Word_Package load sequence.
        """
        norm_char = self.get_normalized_char(char)
        if norm_char in self.unq:
            self.unq[norm_char] = headi