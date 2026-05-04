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

class PronounRecord(BaseModel):
    """
    Expert migration of the Pronoun_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin pronoun instance #[cite: 2663-2664].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord, alias="decl")
    case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)

# --- Migration Service ---

class PronounRecordIOService:
    """
    Migration of the Pronoun_Record_IO package body.
    Handles fixed-width parsing and formatting for pronoun inflection metadata#[cite: 2649, 2662].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Pronoun_Record; Last : out Integer).
        Sequentially parses declension, case, number, and gender fields .
        """
          # 1. Parse Conjugation (Mapped to DecnRecord) #[cite: 2468]
        con, low = DecnRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Case #[cite: 2469]
        parts = get_parts_from_string(source,3,low)
        if ( len(parts) != 3 ) :
            return(VparRecord(),low)
        case_segment = parts[0][0]
        case = CaseType((case_segment)) 
        
        # 3. Skip Spacer and Parse Number #[cite: 2470]
        num_segment = parts[1][0]
        number = NumberType(num_segment) 
        
        # 4. Skip Spacer and Parse Gender #[cite: 2471]
        gend_segment = parts[2][0]
        gender = GenderType(gend_segment) if gend_segment else GenderType.X

        # Construct record. Conversion/Enum lookup assumes standard Whitaker integer codes.
        target = PronounRecord(
            # declension=DecnRecordIOService.get_from_string(decl_segment),
            case=CaseType(case_segment) ,
            number=NumberType(num_segment) ,
            gender=GenderType(gend_segment) 
        )

        return target, parts[2][1]

    @staticmethod
    def put_to_string(item: PronounRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Pronoun_Record).
        Serializes a PronounRecord into a fixed-width segment with space delimiters #[cite: 2677-2686].
        """
        # Replicates sequential field + space assignment #[cite: 2678-2684]
        parts = [
            f"{item.declension.to_string():<{PronounRecordIOService.DECN_WIDTH}}",
            f"{item.case.value:>{PronounRecordIOService.CASE_WIDTH}}",
            f"{item.number.value:>{PronounRecordIOService.NUM_WIDTH}}",
            f"{item.gender.value:>{PronounRecordIOService.GEND_WIDTH}}"
        ]
        
        # Assemble with single spaces #[cite: 2680, 2681, 2683]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces 
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: PronounRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Pronoun_Record).
        Writes formatted pronoun metadata directly to a file stream #[cite: 2668-2670].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2668-2669]
        file.write(f"{item.declension.to_string()} ")
        file.write(f"{item.case.value:>{PronounRecordIOService.CASE_WIDTH}} ")
        file.write(f"{item.number.value:>{PronounRecordIOService.NUM_WIDTH}} ")
        file.write(f"{item.gender.value:>{PronounRecordIOService.GEND_WIDTH}}")

     def from_bytes(data: bytes, offset: int = 0) -> Tuple[PronounRecord, int]:
        """
        Deserializes binary data into a PronounRecord.
        Assumes 1 byte integer mappings for Ada enumeration representations.
        """
        # Parse nested DecnRecord natively
        declension, new_offset = DecnRecordIOService.from_bytes(data, offset)
        
        # Unpack 3 bytes for Case, Number, Gender
        case_val, num_val, gend_val = struct.unpack_from('BBB', data, new_offset)
        new_offset += struct.calcsize('BBB')
        
        return PronounRecord(
            declension=declension,
            case=CaseType(chr(case_val)),
            number=NumberType(chr(num_val)),
            gender=GenderType(chr(gend_val))
        ), new_offset

    @staticmethod
    def to_bytes(item: PronounRecord) -> bytes:
        """
        Serializes a PronounRecord directly to binary format matching Ada structure.
        """
        b_decl = DecnRecordIOService.to_bytes(item.declension)
        
        b_enums = struct.pack('BBB', 
                              ord(item.case.value[0]), 
                              ord(item.number.value[0]), 
                              ord(item.gender.value[0]))
        
        return b_decl + b_enums
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import PronounRecord

class PronounRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[PronounRecord, int]: ...
    @staticmethod
    def put_to_string(item: PronounRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: PronounRecord) -> None: ...
"""
