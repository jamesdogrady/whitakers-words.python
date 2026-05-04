from __future__ import annotations
import re
from typing import Final, TextIO, Tuple
from pydantic import BaseModel, Field, ConfigDict
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string
# --- Constants (Imported from previously migrated modules) ---
# Whitaker's system defines the maximum length of a word stem as 18.
MAX_STEM_SIZE: Final[int] = 18
NULL_STEM_TYPE: Final[str] = " " * MAX_STEM_SIZE


class StemType(BaseModel):
    """
    Expert migration of the Stem_Type from Ada to Python 3.12+.
    Represents a Latin word stem, adhering to fixed-width constraints #[cite: 3084-3085].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    value: str = Field(
        default=NULL_STEM_TYPE, 
        max_length=MAX_STEM_SIZE, 
        pattern=r"^[A-Za-z ]*$"
    )

    def __str__(self) -> str:
        return self.value


class StemTypeIOService:
    """
    Migration of the Stem_Type_IO package body.
    Handles the parsing and formatting of stems from text streams and strings #[cite: 3084-3088].
    """

    # Matches Stem_Type_IO.Default_Width (typically MAX_STEM_SIZE)
    DEFAULT_WIDTH: Final[int] = MAX_STEM_SIZE
    STRUCT_FORMAT: Final[str] = "<18s50sii"

    @staticmethod
    def get_from_string(source: str) -> Tuple[StemType, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Stem_Type; Last : out Integer).
        Reads alphabetical characters until a non-alpha character or width limit is reached #[cite: 3095-3100].
        """
        result_chars = []
        last_idx = 0
        stem_str = source[0:StemTypeIOService.DEFAULT_WIDTH].strip()
        parts = get_parts_from_string(source,1,0)
        if  len(parts) != 1 :
            return StemType(),0
        if parts[0][1] > StemTypeIOService.DEFAULT_WIDTH + 1 :
            print("Rejecting Stem",parts[0][0],len(parts[0][0]))
            return StemType(),StemTypeIOService.DEFAULT_WIDTH

        """
        
        # Iterate up to Default_Width #[cite: 3096]
        for i in range(min(len(source), StemTypeIOService.DEFAULT_WIDTH)):
            char = source[i]
            # Check for non-alphabetical character #[cite: 3097]
            # we have to wait for the first non-blank character
            if not char.isalpha():
                if (len(result_chars) > 0) :
                    break
            else : 
                result_chars.append(char)
            last_idx = i + 1  # Last consumed index #[cite: 3099]
            
        # Construct stem and pad with spaces to maintain fixed width #[cite: 3095, 3098]
        stem_str = "".join(result_chars).ljust(StemTypeIOService.DEFAULT_WIDTH)
        """
        # the original implementation stops when this finished, which I don't think it right.  You need to exhaust the whole field
        # we could do this with get_parts_from_string, but we may run off the stemlist
        return StemType(value=parts[0][0]), StemTypeIOService.DEFAULT_WIDTH

    @staticmethod
    def put_to_string(item: StemType) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Stem_Type).
        Returns the fixed-width stem string#[cite: 3100].
        """
        return item.value.ljust(StemTypeIOService.DEFAULT_WIDTH)

    @staticmethod
    def put_to_file(file: TextIO, item: StemType) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Stem_Type).
        Writes the stem directly to a text stream #[cite: 3092-3093].
        """
        file.write(item.value)

    @staticmethod
    def get_from_file(file: TextIO) -> StemType:
        """
        Implementation of procedure Get (File : File_Type; Item : out Stem_Type).
        Reads characters from a file stream until non-alpha character encountered #[cite: 3084-3088].
        """
        # Ada implementation reads one char at a time #[cite: 3085-3086]
        result_chars = []
        for _ in range(StemTypeIOService.DEFAULT_WIDTH):
            char = file.read(1)
            if not char or not char.isalpha():
                break
            result_chars.append(char)
            
        stem_str = "".join(result_chars).ljust(StemTypeIOService.DEFAULT_WIDTH)
        return StemType(value=stem_str)
    # Format String: 
    # <  : Little-endian (Standard for Whitaker's Intel-based binaries)
    # 18s: 18-byte string (Stem)
    # 50s: 50-byte string (Part Entry / Grammatical metadata)
    # i  : 32-bit signed integer (Key)
    # i  : 32-bit signed integer (MNPC)

    @classmethod
    def unpack(cls, raw_bytes: bytes) -> DictionaryStem:
        """
        Unpacks a 76-byte binary record into a DictionaryStem object.
        Replicates Ada's Stem_Io.Read behavior.
        """
        if len(raw_bytes) != 76:
            raise ValueError(f"Invalid record size: expected 76 bytes, got {len(raw_bytes)}")

        # 1. Primary Unpack
        stem_raw, part_raw, key, mnpc = struct.unpack(cls.STRUCT_FORMAT, raw_bytes)

        # 2. Process Stem
        # Decodes to ASCII and removes null padding/trailing spaces
        stem = stem_raw.decode('ascii').strip('\x00').strip()

        # 3. Process Part Entry (The 50-byte variant record)
        # The first byte of this segment is the POFS (Part of Speech) discriminant
        pofs_code = part_raw[0]
        pofs = PartOfSpeechType(pofs_code)

        # 4. Delegate sub-record extraction
        # Each part of speech has a specific layout within the remaining 49 bytes.
        part_data = cls._unpack_part_entry(pofs, part_raw[1:])

        return DictionaryStem(
            stem=stem,
            part=part_data,
            key=key,
            mnpc=mnpc
        )

    @staticmethod
    def _unpack_part_entry(pofs: PartOfSpeechType, data: bytes):
        """
        Unpacks specific grammatical fields from the 50-byte Part segment.
        Replicates the variant record mapping in Dictionary_Package.
        """
        # Logic here depends on your NounRecord/VerbRecord layouts.
        # Example: Nouns use 4 bytes for Declension/Variant and 1 byte for Gender.
        if pofs == PartOfSpeechType.N:
            # Replicates Noun_Record layout
            return NounRecord(...)
        
        return PartEntry(pofs=pofs)


# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import StemType

class StemTypeIOService:
    DEFAULT_WIDTH: int = 18
    @staticmethod
    def get_from_string(source: str) -> Tuple[StemType, int]: ...
    @staticmethod
    def put_to_string(item: StemType) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: StemType) -> None: ...
    @staticmethod
    def get_from_file(file: TextIO) -> StemType: ...
"""
