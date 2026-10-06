import pytest
from whitakers_package.inflections_package import InflectionRecordIOService 
# N     1 6 LOC S C  2 2 es        X D  --  By rule  G&L 29 R 2, unlikely WAW
# quality Record
# Noun Recod 1,6 decl  Case Loc Number : S. Gender ?C?
# key segment 2
# Ending 2 es 
# X frequency
# D age


# --- TESTS ---
def test_string_conversion(sample_inflection_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_str = InflectionRecordIOService.put_to_string(sample_inflection_record)
    print("IR String is ",serialized_str)
    assert isinstance(serialized_str, str)
    
    # 2. Deserialize
    deserialized_entry, _ = InflectionRecordIOService.get_from_string(serialized_str)
    print("TEST ",deserialized_entry, sample_inflection_record)
    # test the parts .
    assert deserialized_entry.qual == sample_inflection_record.qual
    assert deserialized_entry.key == sample_inflection_record.key
    assert deserialized_entry.age == sample_inflection_record.age
    assert deserialized_entry.freq == sample_inflection_record.freq
    assert deserialized_entry.ending.size == sample_inflection_record.ending.size
    assert deserialized_entry.ending.suf.strip() == sample_inflection_record.ending.suf


def test_bytes_conversion(sample_inflection_record):
    """
    Test that an object converted to a string and back retains its original values.
    """
    # 1. Serialize
    serialized_bytes = InflectionRecordIOService.to_bytes(sample_inflection_record)
    print("test_binary conversion:  sample structure is",InflectionRecordIOService.put_to_string(sample_inflection_record));
    print("InflectionRecord Bytes len",len(serialized_bytes),"hex>",serialized_bytes.hex(" "),"<");
    assert isinstance(serialized_bytes, bytes)
    
    # 2. Deserialize
    deserialized_entry ,_ = InflectionRecordIOService.from_bytes(serialized_bytes)
    print("TEST ",deserialized_entry, sample_inflection_record)
    assert deserialized_entry.qual == sample_inflection_record.qual
    assert deserialized_entry.key == sample_inflection_record.key
    assert deserialized_entry.age == sample_inflection_record.age
    assert deserialized_entry.freq == sample_inflection_record.freq
    assert deserialized_entry.ending.size == sample_inflection_record.ending.size
    assert deserialized_entry.ending.suf.strip() == sample_inflection_record.ending.suf
