from __future__ import annotations
from typing import Final, TextIO, Tuple, Optional
from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated Inflections_Package) ---
from .latin_utils_inflections_package import (
    AgeType,
    FrequencyType,
    StemKeyType
	
)
from .latin_utils_inflections_package_quality_record_io import QualityRecordIOService,QualityRecord

from .latin_utils_inflections_package_ending_record_io import  EndingRecordIOService,EndingRecord
from ..inflections_package.latin_utils_inflections_package import  get_parts_from_string


# --- Migration Service ---
class InflectionRecord(BaseModel):
    """Expert migration of Inflection_Record #[cite: 4363, 4568, 4889]"""
    model_config = ConfigDict(frozen=True)
    qual: QualityRecord = Field(default_factory=QualityRecord) ##[cite: 4363, 4568, 4889]
    key: StemKeyType = 0 ##[cite: 4363, 4568, 4890#]
    ending: EndingRecord = Field(default_factory=EndingRecord) ##[cite: 4364, 4569, 4890]
    age: AgeType = AgeType.X ##[cite: 4364, 4569, 4891]
    freq: FrequencyType = FrequencyType.X ##[cite: 4364, 4569, 4892]

NullInflectionRecord = InflectionRecord()
class InflectionRecordIOService:
    """
    Migration of the Inflection_Record_IO package body.
    Handles fixed-width parsing and formatting for composite inflection metadata.
    """

    # Field widths matching legacy IO packages to ensure bit-parity with INFLECT.LAT
    KEY_WIDTH: Final[int] = 1
    AGE_WIDTH: Final[int] = 1
    FREQ_WIDTH: Final[int] = 1

    @staticmethod
    def get_from_string(source: str) -> Tuple[InflectionRecord, int]:
        """
        Implementation of procedure Get (Source : String; Target : out Inflection_Record; Last : out Integer).
        Sequentially parses quality, stem key, ending, age, and frequency fields #[cite: 2948-2954].
        """
        # Note: Ada logic tracks a 'Low' offset through the string buffer #[cite: 2949-2950].
        
        # 1. Parse Quality Record (Composite)
        qual_record, low = QualityRecordIOService.get_from_string(source)
        
        # 2. Skip Spacer and Parse Stem Key (Integer 1..4)
        parts = get_parts_from_string(source,1,low)
        if ( not parts ) :
            return (InflectionRecord(),0)
        
        low += 1
        key_segment = parts[0][0]
        stem_key = int(key_segment) if key_segment.isdigit() else 0
        
        # 3. Skip Spacer and Parse Ending Record (Composite)
        low = parts[0][1]
        print("HERE:  stem_key",stem_key,low,key_segment,parts)
        ending_record, last_ending_pos = EndingRecordIOService.get_from_string(source[low:])
        low += last_ending_pos

        parts = get_parts_from_string(source,2,low)
        if ( len(parts) < 2 ) :
            return (InflectionRecord(),0)
        
        # 4. Skip Spacer and Parse Age
        low += 1
        print("HERE",source,"Low is",low,"string is",source[low:],parts)
        age_segment = parts[0][0]
        age = AgeType(age_segment) if age_segment else AgeType.X
        
        # 5. Skip Spacer and Parse Frequency
        freq_segment = parts[1][0]
        freq = FrequencyType(freq_segment) if freq_segment else FrequencyType.X

        # Construct master record #[cite: 2950]
        target = InflectionRecord(
            qual=qual_record,
            key=stem_key,
            ending=ending_record,
            age=age,
            freq=freq
        )

        return target, parts[1][1]

    @staticmethod
    def put_to_string(item: InflectionRecord, buffer_length: int = 40) -> str:
        """
        Implementation of procedure Put (Target : out String; Item : in Inflection_Record).
        Serializes an InflectionRecord into a fixed-width segment with space delimiters #[cite: 2955-2966].
        """
        # Formats record fields with explicit spacers to preserve column alignment #[cite: 2957-2964]
        qual_part = QualityRecordIOService.put_to_string(item.qual)
        key_part = f"{item.key:1}"
        ending_part = EndingRecordIOService.put_to_string(item.ending)
        age_part = f"{item.age.value:1}"
        freq_part = f"{item.freq.value:1}"
        
        # Assemble with single spaces
        result = f"{qual_part} {key_part} {ending_part} {age_part} {freq_part}"
        
        # Fill remainder of target string buffer with spaces #[cite: 2965]
        return result.ljust(buffer_length)

    @staticmethod
    def put_to_file(file: TextIO, item: InflectionRecord) -> None:
        """
        Implementation of procedure Put (File : File_Type; Item : in Inflection_Record).
        Writes formatted inflection metadata directly to a file stream #[cite: 2943-2945].
        """
        # Ada: Quality_Record_IO.Put(File, Item.Qual); Put(File, ' '); Stem_Key_Type_IO.Put(File, Item.Key, 1); ...
        QualityRecordIOService.put_to_file(file, item.qual)
        file.write(" ")
        file.write(f"{item.key:1} ")
        EndingRecordIOService.put_to_file(file, item.ending)
        file.write(f" {item.age.value:1} {item.freq.value:1}")

    @staticmethod
    def to_bytes(item: InflectionRecord) -> bytes:
        """
        Replicates Ada's Direct_IO.Write for Inflection_Record[cite: 2652].
        Packs the record into a fixed-width binary sequence.
        """
        # Delegate to sub-component serializers
        qual_bytes = QualityRecordIOService.to_bytes(item.qual)
        ending_bytes = EndingRecordIOService.to_bytes(item.ending)
        
        # Pack the primitive enum/integer types (assuming 1 byte each)
        # Format: < B B B (Key, Age, Freq)
        # Note: Padding bytes ('x') may need to be adjusted based on Ada compiler alignment
        primitive_bytes = struct.pack(
            "<BBB", 
            item.key,
            list(AgeType).index(item.age),
            list(FrequencyType).index(item.freq)
        )
        
        # Concatenate into the final block
        return qual_bytes + primitive_bytes[:1] + ending_bytes + primitive_bytes[1:]

    @staticmethod
    def from_bytes(raw_bytes: bytes) -> InflectionRecord:
        """
        Replicates Ada's Direct_IO.Read for Inflection_Record[cite: 2686].
        Unpacks the fixed-width binary sequence.
        """
        # Note: Offset slicing depends on the specific byte-width of sub-components
        # Assuming QualityRecord is 12 bytes and EndingRecord is 8 bytes for this layout
        QUAL_SIZE = 12
        ENDING_SIZE = 8
        
        qual_record = QualityRecordIOService.from_bytes(raw_bytes[:QUAL_SIZE])
        
        # Unpack primitive 1
        key_val = struct.unpack_from("<B", raw_bytes, QUAL_SIZE)[0]
        
        ending_offset = QUAL_SIZE + 1
        ending_record = EndingRecordIOService.from_bytes(raw_bytes[ending_offset : ending_offset + ENDING_SIZE])
        
        # Unpack primitives 2 and 3
        prim_offset = ending_offset + ENDING_SIZE
        age_val, freq_val = struct.unpack_from("<BB", raw_bytes, prim_offset)
        
        return InflectionRecord(
            qual=qual_record,
            key=key_val,
            ending=ending_record,
            age=list(AgeType)[age_val],
            freq=list(FrequencyType)[freq_val]
        )
# --- Public API Stub (.pyi equivalent) ---

"""
from typing import TextIO, Tuple
from .inflections_package import InflectionRecord

class InflectionRecordIOService:
    @staticmethod
    def get_from_string(source: str) -> Tuple[InflectionRecord, int]: ...
    @staticmethod
    def put_to_string(item: InflectionRecord, buffer_length: int = 40) -> str: ...
    @staticmethod
    def put_to_file(file: TextIO, item: InflectionRecord) -> None: ...
"""
