from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated inflections module) ---
from .latin_utils_inflections_package import (
    CaseType,
    NumberType,
    GenderType,
    NumeralSortType
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string
# --- Core Data Model ---

class NumeralRecord(BaseModel):
    """
    Expert migration of the Numeral_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin numeral instance .
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord= Field(default_factory=DecnRecord, alias="decl")
    case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)
    sort: NumeralSortType = Field(default=NumeralSortType.X)

# --- Migration Service ---

class NumeralRecordIOService:
    """
    Migration of the Numeral_Record_IO package body.
    Handles fixed-width parsing and formatting for numeral inflection metadata#[cite: 2493].
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2
    SORT_WIDTH: Final[int] = 2

    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Numeral_Record; Last : out Integer).
        Sequentially parses declension, case, number, gender, and sort fields .
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2505-2506].
       # 1. Parse Conjugation (Mapped to DecnRecord) #[cite: 2468]
        con, low = DecnRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Case #[cite: 2469]
        parts = get_parts_from_string(source,4,low)
        if ( len(parts) != 4 ) :
            return(VparRecord(),low)
        case_segment = parts[0][0]
        
        # 3. Skip Spacer and Parse Number #[cite: 2470]
        num_segment = parts[1][0]
        
        # 4. Skip Spacer and Parse Gender #[cite: 2471]
        gend_segment = parts[2][0]
        sort_segment=parts[3][0]

        # Construct record. Conversion/Enum lookup assumes standard integer codes.
        target = NumeralRecord(
            # declension=DeclensionRecordIOService.get_from_string(decl_segment),
            case=CaseType(case_segment),
            number=NumberType(num_segment),
            gender=GenderType(gend_segment),
            sort=NumeralSortType(sort_segment) 
        )

        return target, parts[3][1]

    @staticmethod
    def put_to_string(item: NumeralRecord, buffer_length: int = 20) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Numeral_Record).
        Serializes a NumeralRecord into a fixed-width segment with space delimiters #[cite: 2511-2521].
        """
        # Replicates sequential field + space assignment #[cite: 2512-2520]
        parts = [
            f"{item.declension.to_string():<{NumeralRecordIOService.DECN_WIDTH}}",
            f"{item.case.value:>{NumeralRecordIOService.CASE_WIDTH}}",
            f"{item.number.value:>{NumeralRecordIOService.NUM_WIDTH}}",
            f"{item.gender.value:>{NumeralRecordIOService.GEND_WIDTH}}",
            f"{item.sort.value:>{NumeralRecordIOService.SORT_WIDTH}}"
        ]
        
        # Assemble with single spaces #[cite: 2514, 2515, 2517, 2519]
        result = " ".join(parts)
        
        # Fill remainder of string with spaces to maintain column alignment #[cite: 2521]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: NumeralRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Numeral_Record).
        Writes formatted numeral metadata directly to a file stream #[cite: 2500-2502].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2500-2501]
        file.write(f"{item.declension.to_string()} ")
        file.write(f"{item.case.value:>{NumeralRecordIOService.CASE_WIDTH}} ")
        file.write(f"{item.number.value:>{NumeralRecordIOService.NUM_WIDTH}} ")
        file.write(f"{item.gender.value:>{NumeralRecordIOService.GEND_WIDTH}} ")
        file.write(f"{item.sort.value:>{NumeralRecordIOService.SORT_WIDTH}}")

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import NumeralRecord

class NumeralRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[NumeralRecord, int]: ...
    @staticmethod
    def put_to_string(item: NumeralRecord, buffer_length: int = 20) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: NumeralRecord) -> None: ...
"""
