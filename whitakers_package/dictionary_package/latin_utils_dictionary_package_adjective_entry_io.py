from __future__ import annotations
from typing import Final, TextIO, Tuple, List
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..inflections_package.latin_utils_inflections_package import  ComparisonType, VariantType, WhitEnumIOService
from ..inflections_package.latin_utils_inflections_package_decn_record_io import DecnRecord,DecnRecordIOService

# --- Logic Implementation ---

class AdjectiveEntry(BaseModel):
    """
    Expert migration of the Adjective_Entry record from Ada to Python 3.12+.
    Represents the grammatical properties of a Latin adjective.
    """
    model_config = ConfigDict(validate_assignment=True,frozen=True)

    declension: DecnRecord = Field(default=DecnRecord)
    variant: VariantType = Field(default=0)
    comparison: ComparisonType = Field(default=ComparisonType.X)

class AdjectiveEntryIOService:
    """
    Migration of the Adjective_Entry_IO package body.
    Handles fixed-width string I/O for adjective metadata.
    """

    @staticmethod
    def get(input_str: str) -> Tuple[AdjectiveEntry,int]:
        """
        Implementation of procedure Get (Item : out Adjective_Entry).
        Parses three integer fields from a string, representing declension, variant, and comparison.
        """
        # The Ada source uses Integer_IO.Get which skips whitespace and reads integers
        # we don't know how much whitespace might be in the string
        parts = []
        found_parts=0;
        part_start_idx=-1;
        for i, char in enumerate(input_str):
            if char.isspace():
                if part_start_idx != -1 :
                    parts.append( input_str[part_start_idx:i]);
                    part_start_idx=-1;
                    found_parts = found_parts + 1;
                    if ( found_parts >=3 ) :
                        break;
            else:
                if part_start_idx == -1 :
                    part_start_idx = i

        if len(parts) < 3:
            return (AdjectiveEntry(),0);

        # have the get these from the srting and not attempt to construct directly.
        ( declension,last) = DecnRecordIOService.get_from_string(parts[0])
        
        myentry = AdjectiveEntry(
            declension=declension,
            variant=VariantType(int(parts[1])),
            comparison=WhitEnumIOService.from_string(ComparisonType,parts[2])
        )
        return (myentry,i);

    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None:
        """
        Implementation of procedure Put (Item : in Adjective_Entry).
        Writes the adjective properties as formatted integers to the output stream.
        """
        # Ada Integer_IO.Put adds padding based on default field width
        # Using a width of 2 to maintain visual alignment wih the legacy dictionary format
        output.write(f"{item.declension.value:>2}")
        output.write(f"{item.variant.value:>2}")
        output.write(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")

    def put_to_string(item:Adjectiventry) -> str :
        buffer: List[str] = []
        buffer.append("{item.declension.value:>2}")
        buffer.append(f"{item.variant:>2}")
        buffer.append(f"{WhitEnumIOService.to_string(ComparisonType,item.comparison):>2}")
        return "".join(buffer);


# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO
from pydantic import BaseModel

class AdjectiveEntry(BaseModel):
    declension: int
    variant: int
    comparison: int

class AdjectiveEntryIOService:
    @staticmethod
    def get(input_str: str) -> AdjectiveEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None: ...
    @staticmethod
    def get(input_str: str) -> AdjectiveEntry: ...
    @staticmethod
    def put(output: TextIO, item: AdjectiveEntry) -> None: ...
    """
