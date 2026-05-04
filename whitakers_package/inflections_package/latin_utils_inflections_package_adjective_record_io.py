from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from .latin_utils_inflections_package import (
    CaseType,
    NumberType,
    GenderType,
    ComparisonType
)

from .latin_utils_inflections_package_decn_record_io import  DecnRecord,DecnRecordIOService
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string
# --- Core Data Model ---

class AdjectiveRecord(BaseModel):
    """
    Expert migration of the Adjective_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin adjective instance #[cite: 2596-2598].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    declension: DecnRecord = Field(default_factory=DecnRecord) ##[cite: 2610]
    case: CaseType = Field(default=CaseType.X, alias="of_case") ##[cite: 2610]
    number: NumberType = Field(default=NumberType.X) ##[cite: 2611]
    gender: GenderType = Field(default=GenderType.X) ##[cite: 2611]
    comparison: ComparisonType = Field(default=ComparisonType.X) ##[cite: 2612]

# --- Migration Service ---

class AdjectiveRecordIOService:
    """
    Migration of the Adjective_Record_IO package body.
    Handles fixed-width parsing and formatting for adjective inflection metadata.
    """

    # Width constants based on sub-component IO defaults (e.g., Decn_Record_IO.Default_Width)
    # These ensure bit-parity with Whitaker's text-based inflection tables.
    DECN_WIDTH: Final[int] = 2
    CASE_WIDTH: Final[int] = 2
    NUM_WIDTH: Final[int] = 2
    GEND_WIDTH: Final[int] = 2
    COMP_WIDTH: Final[int] = 2

    BIN_FORMAT: Final[str] = ">BBBB" 
    @staticmethod
    def get_from_string(source: str) -> Tuple[AdjectiveRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Adjective_Record; Last : out Integer).
        Sequentially parses inflection fields separated by single-character spacers #[cite: 2621-2626].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2621-2622].
        
        # 1. Parse Declension Record (typically 2 chars)
        decl_segment = source[0:2]
        decn_rec,last  = DecnRecordIOService.get_from_string(source)
        last_idx = last;

        parts = get_parts_from_string(source,4,last);
        if ( len(parts) != 4 ) :
            return(AdjectiveRecord(),last_idx)
        
        # 2. Skip Spacer and Parse Case
        # Low := Low + 1; #[cite: 2622]
        case_segment =parts[0][0]
        
        # 3. Skip Spacer and Parse Number
        # Low := Low + 1; #[cite: 2624]
        num_segment = parts[1][0]
        
        # 4. Skip Spacer and Parse Gender
        # Low := Low + 1; #[cite: 2625]
        gend_segment = parts[2][0]
        
        # 5. Skip Spacer and Parse Comparison
        # Comparison_Type_IO.Get (..., Last); #[cite: 2626]
        comp_segment = parts[3][0]
        print("HERE comp_segment", comp_segment,parts[3][1],source[parts[3][1]:])

        # Construct record (Assuming sub-service integer-to-enum conversion)
        target = AdjectiveRecord(
            declension=decn_rec,
            case=CaseType(int(case_segment)) if case_segment.isdigit() else CaseType.X,
            number=NumberType(int(num_segment)) if num_segment.isdigit() else NumberType.X,
            gender=GenderType(gend_segment) if gend_segment else GenderType.X,
            comparison=ComparisonType(int(comp_segment)) if comp_segment.isdigit() else ComparisonType.X
        )

        return target, parts[3][1]

    @staticmethod
    def put_to_string(item: AdjectiveRecord) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Adjective_Record).
        Serializes an AdjectiveRecord into a fixed-width segment with space delimiters #[cite: 2627-2636].
        """
        # Replicates sequential field + space assignment #[cite: 2628-2635]
        parts = [
            f"{item.declension.to_string():<{AdjectiveRecordIOService.DECN_WIDTH}}", ##[cite: 2629]
            f"{item.case.value:>{AdjectiveRecordIOService.CASE_WIDTH}}", ##[cite: 2630]
            f"{item.number.value:>{AdjectiveRecordIOService.NUM_WIDTH}}", #cite: 2632]
            f"{item.gender.value:>{AdjectiveRecordIOService.GEND_WIDTH}}", ##[cite: 2634]
            f"{item.comparison.value:>{AdjectiveRecordIOService.COMP_WIDTH}}" ##[cite: 2636]
        ]
        
        # Assemble with single spaces
        result = " ".join(parts)
        
        # Fill remainder of string with spaces #[cite: 2637]
        # Target (High + 1 .. Target'Last) := (others => ' ');
        return result.ljust(20)

    @staticmethod
    def put_to_file(file: TextIO, item: AdjectiveRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Adjective_Record).
        Writes formatted adjective metadata directly to a file stream #[cite: 2616-2618].
        """
        # Ada: Decn_Record_IO.Put(File, Item.Decl); Put(File, ' '); Case_Type_IO.Put(File, Item.Of_Case); ... #[cite: 2616-2618]
        file.write(f"{item.declension.to_string()} ") ##[cite: 2616-2617]
        file.write(f"{item.case.value:>{AdjectiveRecordIOService.CASE_WIDTH}} ") ##[cite: 2617]
        file.write(f"{item.number.value:>{AdjectiveRecordIOService.NUM_WIDTH}} ") ##[cite: 2617]
        file.write(f"{item.gender.value:>{AdjectiveRecordIOService.GEND_WIDTH}} ") ##[cite: 2618]
        file.write(f"{item.comparison.value:>{AdjectiveRecordIOService.COMP_WIDTH}}") ##[cite: 2618]
    
    @staticmethod
    def to_bytes(item: AdjectiveRecord) -> bytes:
        """
        Serializes the AdjectiveRecord into a raw byte structure for Ada memory parity.
        """
        # Serialize DecnRecord separately then pack enumeration indices 
        decn_bytes = item.declension.to_bytes()
        enum_bytes = struct.pack(
            AdjectiveRecordIOService.BIN_FORMAT,
            item.case.value if isinstance(item.case.value, int) else 0,
            item.number.value if isinstance(item.number.value, int) else 0,
            ord(item.gender.value) if isinstance(item.gender.value, str) else 0,
            item.comparison.value if isinstance(item.comparison.value, int) else 0
        )
        return decn_bytes + enum_bytes

    @staticmethod
    def from_bytes(data: bytes) -> AdjectiveRecord:
        """
        Deserializes raw bytes directly into an AdjectiveRecord.
        Requires DecnRecord.from_bytes() exact length for slicing.
        """
        # Assume DecnRecord parses its own bytes and returns bytes consumed or has fixed length.
        # Let's assume DECN_BYTES_LEN is defined in DecnRecordIOService
        DECN_LEN = getattr(DecnRecordIOService, "BYTE_SIZE", 2)
        
        decn_rec = DecnRecord.from_bytes(data[:DECN_LEN])
        enum_data = struct.unpack(AdjectiveRecordIOService.BIN_FORMAT, data[DECN_LEN:DECN_LEN + struct.calcsize(AdjectiveRecordIOService.BIN_FORMAT)])
        
        return AdjectiveRecord(
            declension=decn_rec,
            case=CaseType(enum_data[0]),
            number=NumberType(enum_data[1]),
            gender=GenderType(chr(enum_data[2])) if enum_data[2] != 0 else GenderType.X,
            comparison=ComparisonType(enum_data[3])
        )

# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import AdjectiveRecord

class AdjectiveRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[AdjectiveRecord, int]: ...
    @staticmethod
    def put_to_string(item: AdjectiveRecord) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: AdjectiveRecord) -> None: ...
"""
