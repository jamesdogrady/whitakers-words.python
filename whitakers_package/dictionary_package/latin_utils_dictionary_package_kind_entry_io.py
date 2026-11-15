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
import asyncio
from enum import Enum
from typing import Optional, TextIO, Final, Any
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---

from ..inflections_package.latin_utils_inflections_package import PartOfSpeechType
from whitakers_package.inflections_package.latin_utils_inflections_package import WhitEnumIOService,NounKindType,PronounKindType,NumeralValueType,VerbKindType,get_parts_from_string

class KindEntry(BaseModel):
    """
    Expert migration of the Ada Kind_Entry variant record.
    Represents part-of-speech specific metadata found in dictionary records[cite: 3].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    pofs: PartOfSpeechType = Field(..., alias="Pofs")
    
    # Variant fields based on POFS, mapped to their correct specific types[cite: 3].
    n_kind: Optional[NounKindType] = Field(default=None)
    pron_kind: Optional[PronounKindType] = Field(default=None)
    pack_kind: Optional[PronounKindType] = Field(default=None)
    num_value: Optional[NumeralValueType] = Field(default=None)
    v_kind: Optional[VerbKindType] = Field(default=None)
    vpar_kind: Optional[VerbKindType] = Field(default=None)
    supine_kind: Optional[VerbKindType] = Field(default=None)

NullKindEntry = KindEntry(Pofs=PartOfSpeechType.X)

# --- Migration Service ---

class KindEntryIOService:
    """
    Migration of the Kind_Entry_IO package body.
    Handles fixed-width parsing and formatting for POS kinds[cite: 3].
    """

    # Matches Kind_Entry_IO.Default_Width in the Ada spec[cite: 3].
    #TO_BEING
    DEFAULT_WIDTH: Final[int] = 8
    # Matches Numeral_Value_Type_IO_Default_Width used for Num types[cite: 3].
    NUMERAL_VALUE_WIDTH: Final[int] = 5

    @staticmethod
    def get_from_string(source: str, pofs: PartOfSpeechType) -> Tuple[KindEntry, int]:
        """
        Implementation of procedure Get (Source : String; POFS : Part_Of_Speech_Type; Target : out Kind_Entry; Last : out Integer).
        Parses kind information based on the grammatical part of speech and returns the consumed character count[cite: 3].
        """
        consumed = 0
        val = None
        segment = source[:KindEntryIOService.DEFAULT_WIDTH]
        parts = get_parts_from_string(source,1,0);

        match pofs:
            case PartOfSpeechType.N:
                n_kind = WhitEnumIOService.from_string(NounKindType,parts[0][0])
                return KindEntry(Pofs=pofs, n_kind=n_kind), parts[0][1]
            case PartOfSpeechType.PRON:
                pron_kind = WhitEnumIOService.from_string(PronounKindType,parts[0][0])
                return KindEntry(Pofs=pofs, pron_kind=pron_kind), parts[0][1]
            case PartOfSpeechType.PACK:
                pack_kind = WhitEnumIOService.from_string(PronounKindType,parts[0][0])
                return KindEntry(Pofs=pofs, pack_kind=pack_kind), parts[0][1]
            case PartOfSpeechType.NUM:
                num_value = int(parts[0][0])
                return KindEntry(Pofs=pofs, num_value=num_value), parts[0][1]
            case PartOfSpeechType.V:
                v_kind = WhitEnumIOService.from_string(VerbKindType,parts[0][0])
                return KindEntry(Pofs=pofs, v_kind=v_kind), parts[0][1]
            case PartOfSpeechType.VPAR:
                vpar_kind = WhitEnumIOService.from_string(VerbKindType,parts[0][0])
                return KindEntry(Pofs=pofs, vpar_kind=vpar_kind), parts[0][1]
            case PartOfSpeechType.SUPINE:
                supine_kind = WhitEnumIOService.from_string(VerbKindType,parts[0][0])
                return KindEntry(Pofs=pofs, supine_kind=supine_kind), parts[0][1]
            case _:
                return KindEntry(Pofs=pofs), 0

    @staticmethod
    def put_to_string(item: KindEntry, buffer_length: int = 0) -> str:
        """
        Implementation of procedure Put (Target : out String; POFS : Part_Of_Speech_Type; ...).
        Formats the kind entry into a fixed-width segment for DICTLINE output and pads the remainder of the target[cite: 3].
        """
        val: Optional[int] = None
        width = 0

        match item.pofs:
            case PartOfSpeechType.N:
                val = WhitEnumIOService.to_string(NounKindType,item.n_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PRON:
                val = WhitEnumIOService.to_string(PronounKindType,item.n_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case PartOfSpeechType.PACK:
                val = WhitEnumIOService.to_string(PronounKindType,item.pack_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case PartOfSpeechType.NUM:
                val = str(item.num_value)
                width = KindEntryIOService.NUMERAL_VALUE_WIDTH
            case PartOfSpeechType.V:
                val = WhitEnumIOService.to_string(VerbKindType,item.v_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case PartOfSpeechType.VPAR:
                val = WhitEnumIOService.to_string(VerbKindType,item.vpar_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case PartOfSpeechType.SUPINE:
                val = WhitEnumIOService.to_string(VerbKindType,item.supine_kind);
                width = KindEntryIOService.DEFAULT_WIDTH
            case _:
                width = 0

        output = ""
        if width > 0:
            v = val if val is not None else 0
            output = f"{v:>{width}}"

        if buffer_length > 0:
            output = output.ljust(buffer_length)
            
        return output

    @staticmethod
    async def put_to_file(file: TextIO, item: KindEntry) -> None:
        """
        Implementation of procedure Put (File : File_Type; ...).
        Writes the formatted kind string to a file stream[cite: 3].
        """
        content = KindEntryIOService.put_to_string(item)
        file.write(content)
