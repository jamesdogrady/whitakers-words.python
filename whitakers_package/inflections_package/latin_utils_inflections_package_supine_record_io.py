from __future__ import annotations
from typing import Final, Optional, TextIO, Tuple, TYPE_CHECKING
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Simulated from Project Context) ---
if TYPE_CHECKING:
    from .latin_utils_inflections_package import SupineRecord, CaseType, NumberType, GenderType
    from .latin_utils_inflections_package_decn_record_io import  DecnRecord

from .latin_utils_inflections_package_decn_record_io import  DecnRecordIOService,DecnRecord
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string

from .latin_utils_inflections_package import (
     CaseType,NumberType,GenderType,
    NumberTypeIOService, GenderTypeIOService
)

# --- Exceptions ---
class SupineRecord(BaseModel) :
    """
    Expert migration of the Supine_Record from Ada to Python 3.12+.
    Represents the full inflectional identity of a Latin pronoun instance #[cite: 2663-2664].
    """
    model_config = ConfigDict(validate_assignment=True, frozen=True)

    con: DecnRecord = Field(default_factory=DecnRecord, alias="decl")
    of_case: CaseType = Field(default=CaseType.X, alias="of_case")
    number: NumberType = Field(default=NumberType.X)
    gender: GenderType = Field(default=GenderType.X)

class SupineRecordIOError(Exception):
    """Base exception for Supine record I/O operations."""
    pass

# --- Migration Service ---

class SupineRecordIOService:
    """
    Expert migration of Supine_Record_IO.
    Provides serialization and deserialization for Latin supine metadata records.
    """

    # Width constants based on sub-component requirements
    DECN_WIDTH: Final[int] = DecnRecordIOService.DEFAULT_WIDTH
    CASE_WIDTH: Final[int] = CaseTypeIOService.DEFAULT_WIDTH
    NUM_WIDTH: Final[int] = NumberTypeIOService.DEFAULT_WIDTH
    GEND_WIDTH: Final[int] = GenderTypeIOService.DEFAULT_WIDTH
    
    # Total width includes spacers [cite: 5390-5392]
    DEFAULT_WIDTH: Final[int] = DECN_WIDTH + CASE_WIDTH + NUM_WIDTH + GEND_WIDTH + 3

    @classmethod
    def get_from_string(cls, source: str) -> Tuple[SupineRecord, int]:
        """
        Implementation of the Get procedure for strings.
        Parses a fixed-width supine record from the source string.
        """
        
        try:
            # Replicates sequential parsing with spacer handling [cite: 5386-5387]
            low = 0
            
            con, next_pos = DecnRecordIOService.get_from_string(source[low:])
            parts = get_parts_from_string(source,3,next_pos)
            if ( len(parts) != 3 ) :
                return(SupineRecord(),next_posj)
            
            of_case = CaseType(parts[0][0])
            
            number = NumberType(parts[1][0])
            
            gender =  GenderType(parts[2][0])
            
            return SupineRecord(
                con=con,
                of_case=of_case,
                number=number,
                gender=gender
            ), parts[2][1]
            
        except (ValueError, IndexError) as e:
            raise SupineRecordIOError(f"Failed to parse SupineRecord: {e}")

    @classmethod
    def put_to_string(cls, item: SupineRecord) -> str:
        """
        Implementation of the Put procedure for strings [cite: 5390-5393].
        Formats the record into a space-delimited fixed-width string.
        """
        # Logic: Concatenate components with single space separators [cite: 5391]
        parts = [
            DecnRecordIOService.put_to_string(item.con),
            CaseTypeIOService.put_to_string(item.of_case),
            NumberTypeIOService.put_to_string(item.number),
            GenderTypeIOService.put_to_string(item.gender)
        ]
        return " ".join(parts)

    @classmethod
    def read(cls, file: TextIO) -> SupineRecord:
        """Reads a SupineRecord from a text stream [cite: 5385-5387]."""
        line = file.read(cls.DEFAULT_WIDTH)
        if not line:
            raise EOFError("End of file reached while reading SupineRecord")
        record, _ = cls.get(line)
        return record

    @classmethod
    def write(cls, file: TextIO, item: SupineRecord) -> None:
        """Writes a SupineRecord to a text stream [cite: 5390-5392]."""
        file.write(cls.put_to_string(item))
    
    @staticmethod
    def from_bytes(data: bytes) -> SupineRecord :
        """
        Deserializes a SupineRecord directly from binary data to support Ada 
        Unchecked_Conversion or Stream_IO binary representations.
        """
        current_idx = 0
        
        con, consumed = DecnRecordIOService.from_bytes(data[current_idx:])
        current_idx += consumed
        case_val= data[offset:offset+1].decode('ascii').strip() or 'X'
        of_case=CaseType(case_val);

        current_idx += 1
        
        number, consumed = NumberTypeIOService.from_bytes(data[current_idx:])
        current_idx += consumed
        
        gender, consumed = GenderTypeIOService.from_bytes(data[current_idx:])
        current_idx += consumed
        
        return SupineRecord(
            con=con,
            of_case=of_case,
            number=number,
            gender=gender
        )

    @staticmethod
    def to_bytes(item: SupineRecord) -> bytes:
        """
        Serializes a SupineRecord directly to binary data.
        """
        buffer = bytearray()
        buffer.extend(DecnRecordIOService.to_bytes(item.con))
        buffer.extend(CaseTypeIOService.to_bytes(item.of_case))
        buffer.extend(NumberTypeIOService.to_bytes(item.number))
        buffer.extend(GenderTypeIOService.to_bytes(item.gender))
        return bytes(buffer)
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import SupineRecord

class SupineRecordIOService:
    DEFAULT_WIDTH: int
    @classmethod
    def get(cls, source: str) -> Tuple[SupineRecord, int]: ...
    @classmethod
    def put_to_string(cls, item: SupineRecord) -> str: ...
    @classmethod
    def read(cls, file: TextIO) -> SupineRecord: ...
    @classmethod
    def write(cls, file: TextIO, item: SupineRecord) -> None: ...
"""
