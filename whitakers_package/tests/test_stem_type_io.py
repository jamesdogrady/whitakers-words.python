import pytest
from whitakers_package.inflections_package import StemType,StemTypeIOService

# --- TESTS ---
def test_string_conversion(sample_stem):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = StemTypeIOService.put_to_string(sample_stem)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry,c  = StemTypeIOService.get_from_string(serialized_str)
    assert deserialized_entry == sample_stem

def test_byte_conversion(sample_stem):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    print(sample_stem)
    serialized_bytes = StemTypeIOService.to_bytes(sample_stem)
    print(serialized_bytes)
    
    # 2. Deserialize
    deserialized_entry,c  = StemTypeIOService.from_bytes(serialized_bytes)
    assert deserialized_entry[0:len(sample_stem)] == sample_stem
