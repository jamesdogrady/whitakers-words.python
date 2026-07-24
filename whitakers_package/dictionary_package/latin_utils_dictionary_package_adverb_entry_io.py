from __future__ import annotations
from typing import TextIO, Tuple, List
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---

from ..inflections_package.latin_utils_inflections_package import  ComparisonType, WhitEnumIOService

# --- Core Logic Implementation ---

class AdverbEntry(BaseModel):
    """
    Expert migration of the Adverb_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin adverb.
    """
    model_config = ConfigDict(validate_assignment=True)

    # Adverbs in the WORDS system primarily track comparison (Positive, Comparative, Superlative)
    comparison: ComparisonType = Field(default=ComparisonType.X)

class AdverbEntryIOService:
    """
    Migration of the Adverb_Entry_IO package body.
    Handles the parsing and formatting of adverb metadata for dictionary records.
    """

    @staticmethod
    def get(input_str: str) -> Tuple[AdverbEntry, int] :
        """
        Implementation of procedure Get (Item : out Adverb_Entry).
        Reads the comparison integer from the input string.
        """
        # Integer_IO.Get in Ada skips leading whitespace and reads the next integer
        parts = []
        found_parts=0;
        part_start_idx=-1;
        for i, char in enumerate(input_str):
            if char.isspace():
                if part_start_idx != -1 :
                    parts.append( input_str[part_start_idx:i]);
                    part_start_idx=-1;
                    found_parts = found_parts + 1;
                    if ( found_parts >=1 ) :
                        break;
            else:
                if part_start_idx == -1 :
                    part_start_idx = i
        if found_parts == 0 :
            return AdverbEntry(),0

        try:
            # Map the integer value to the ComparisonType enum
            print("ADV ",parts[0],i);
            return (AdverbEntry(comparison=WhitEnumIOService.from_string(ComparisonType,parts[0])),i)
        except (ValueError, IndexError):
            return (AdverbEntry(),0)

    @staticmethod
    def put(output: TextIO, item: AdverbEntry) -> None:
        """
        Implementation of procedure Put (Item : in Adverb_Entry).
        Formats the adverb comparison value for output to the dictionary file.
        """
        # Ada Integer_IO.Put utilizes default field widths for alignment
        # A width of 2 is used here to maintain visual parity with the legacy DICTLINE format.
        output.write(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")

    def put_to_string(item:AdverbEntry) -> str :
        buffer: List[str] = []
        buffer.append(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")
        return "".join(buffer);

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO
from pydantic import BaseModel

class AdverbEntry(BaseModel):
    comparison: int

class AdverbEntryIOService:
    @staticmethod
    def get(input_str: str) -> AdverbEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdverbEntry) -> None: ...
"""
