import pytest
from whitakers_package.inflections_package import DecnRecord,CaseType,GenderType,NumberType,QualityRecord,QualityRecordIOService,PartOfSpeechType
from whitakers_package.inflections_package.latin_utils_inflections_package_noun_record_io import NounRecord
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_quality_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    print("Sample QR is", sample_quality_record)
    # 1. Serialize
    serialized_str = QualityRecordIOService.put_to_string(sample_quality_record)
    assert isinstance(serialized_str, str)
    print("String is ",serialized_str)
    
    # 2. Deserialize
    deserialized_entry, _ = QualityRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_quality_record)
    assert deserialized_entry == sample_quality_record


def test_bytes_conversion(sample_quality_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = QualityRecordIOService.to_bytes(sample_quality_record)
    print("GOT QR len of " ,len(serialized_bytes));
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry ,_ = QualityRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_quality_record)
    assert (deserialized_entry == sample_quality_record)
