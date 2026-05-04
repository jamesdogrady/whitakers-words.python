from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from .latin_utils_inflections_package import (
    CaseType, 
    NumberType, 
    GenderType
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string

# --- Core Data Model ---

class NounRecord(BaseModel):
    """
    Expert migration of the Noun_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin noun instance#[cite: 1194].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord, alias="decl") #[cite: 1195]
    nCase: CaseType = Field(default=CaseType.X, alias="of_case") #[cite: 1195]
    number: NumberType = Field(default=NumberType.X) #[cite: 1196]
    gender: GenderType = Field(default=GenderType.X) #[cite: 1196]

# --- Migration Service ---

class NounRecordIOService:
    """
    Migration of the Noun_Record_IO package body.
    Handles fixed-width parsing and formatting for noun inflection metadata#[cite: 1194].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[NounRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Noun_Record; Last : out Integer).
        Sequentially parses declension, case, number, and gender fields .
        """
        declension,last  = DecnRecordIOService.get_from_string(source)
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 1204-1205].
        
        parts = get_parts_from_string(source,3,last) 
        if ( len(parts) != 3 ) :
            return (NounRecord(),0);

        print("HErE ",parts)
        # Low := Low + 1; #[cite: 1205]
        case_segment = parts[0][0]
        
        # 3. Skip Spacer and Parse Number
        # Low := Low + 1; #[cite: 1206]
        num_segment = parts[1][0]
        print("HERE Noun Entry",num_segment,case_segment,parts[2][1])
        
        # 4. Skip Spacer and Parse Gender
        # Low := Low + 1; #[cite: 1207]
        gend_segment = parts[2][0]

        # Construct record (Assuming sub-service conversion logic)
        target = NounRecord(
            declension = declension,
            nCase=CaseType(case_segment),
            number=NumberType(num_segment), 
            gender=GenderType(gend_segment) 
        )

        return target, parts[2][1]#[cite: 1208]

    @staticmethod
    def put_to_string(item: NounRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Noun_Record).
        Serializes a NounRecord into a fixed-width segment with space delimiters #[cite: 1209-1218].
        """
        # Replicates sequential field + space assignment #[cite: 1210-1216]
        parts = [
            f"{item.declension.to_string():<{NounRecordIOService.DECN_WIDTH}}", #[cite: 1211]
            f"{item.nCase.value:>{NounRecordIOService.CASE_WIDTH}}", #[cite: 1212]
            f"{item.number.value:>{NounRecordIOService.NUM_WIDTH}}", #[cite: 1214]
            f"{item.gender.value:>{NounRecordIOService.GEND_WIDTH}}" #[cite: 1216]
        ]
        
        # Assemble with single spaces #[cite: 1212, 1213, 1215]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces 
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: NounRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Noun_Record).
        Writes formatted noun metadata directly to a file stream #[cite: 1200-1202].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 1200-1201]
        file.write(f"{item.declension.to_string()} ") #[cite: 1200-1201]
        file.write(f"{item.nCase.value:>{NounRecordIOService.CASE_WIDTH}} ") #[cite: 1201]
        file.write(f"{item.number.value:>{NounRecordIOService.NUM_WIDTH}} ") #[cite: 1201]
        file.write(f"{item.gender.value:>{NounRecordIOService.GEND_WIDTH}}") #[cite: 1202]
    @staticmethod
    def to_bytes(item: NounRecord) -> bytes:
        """
        Serializes record to binary for direct ADA compatibility.
        Format: Declension(2B) + Case(1B) + Num(1B) + Gend(1B)
        """
        # Assumes enums are mapped to their byte-equivalent ASCII values
        return struct.pack(
            "2sccc", 
            item.declension.to_string().encode('ascii'),
            item.nCase.value.encode('ascii'),
            item.number.value.encode('ascii'),
            item.gender.value.encode('ascii')
        )

    @staticmethod
    def from_bytes(data: bytes) -> NounRecord:
        """
        Deserializes from binary ADA structure.
        """
        decl_b, case_b, num_b, gend_b = struct.unpack("2sccc", data)
        return NounRecord(
            declension=DecnRecordIOService.from_string(decl_b.decode('ascii')),
            nCase=CaseType(case_b.decode('ascii')),
            number=NumberType(num_b.decode('ascii')),
            gender=GenderType(gend_b.decode('ascii'))
        )
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import NounRecord

class NounRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[NounRecord, int]: ...
    @staticmethod
    def put_to_string(item: NounRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NounRecord) -> None: ...
"""
