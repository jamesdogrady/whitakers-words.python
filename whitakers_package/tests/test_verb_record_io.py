import pytest
from whitakers_package.inflections_package import DecnRecord,CaseType,GenderType,NumberType
from whitakers_package.inflections_package.latin_utils_inflections_package_verb_record_io import VerbRecordIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_verb_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = VerbRecordIOService.put_to_string(sample_verb_record)
    print("STRING is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = VerbRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_verb_record)
    assert deserialized_entry == sample_verb_record


def test_bytes_conversion(sample_verb_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = VerbRecordIOService.to_bytes(sample_verb_record)
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry,_  = VerbRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_verb_record)
    assert (deserialized_entry == sample_verb_record)
