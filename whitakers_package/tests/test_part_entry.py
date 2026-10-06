import pytest
from whitakers_package.support_utils.support_utils_word_support_package import PartEntry,PartEntryIOService
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age

# --- TESTS ---
def test_string_conversion(sample_part_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = PartEntryIOService.put_to_string(sample_part_entry)
    print("PART ENTRY STRING is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry,c = PartEntryIOService.get_from_string(serialized_str)
    print("PART ENTRY TEST ",deserialized_entry, sample_part_entry,type(sample_part_entry),type(deserialized_entry))
    assert deserialized_entry == sample_part_entry


def test_bytes_conversion(sample_part_entry):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = PartEntryIOService.to_bytes(sample_part_entry)
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry,c  = PartEntryIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_part_entry)
    assert (deserialized_entry == sample_part_entry)
