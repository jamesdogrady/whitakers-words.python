import pytest
from whitakers_package.inflections_package import EndingRecord,EndingRecordIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_ending):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = EndingRecordIOService.put_to_string(sample_ending)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = EndingRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_ending)
    assert deserialized_entry.size == sample_ending.size
    assert deserialized_entry.suf.strip() == sample_ending.suf

def test_bytes_conversion(sample_ending):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes  = EndingRecordIOService.to_bytes(sample_ending)
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry,_ = EndingRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_ending)
    assert (deserialized_entry.suf).strip() == sample_ending.suf
    assert deserialized_entry.size == sample_ending.size
