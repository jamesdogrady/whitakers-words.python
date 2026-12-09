#ORIGINAL ADA CODE
# -- WORDS, a Latin dictionary, by Colonel William Whitaker (USAF, Retired)
# --
# -- Copyright William A. Whitaker (1936-2010)
# --
# -- This is a free program, which means it is proper to copy it and pass
# -- it on to your friends. Consider it a developmental item for which
# -- there is no charge. However, just for form, it is Copyrighted
# -- (c). Permission is hereby freely given for any and all use of program
# -- and data. You can sell it as your own, but at least tell me.
# --
# -- This version is distributed without obligation, but the developer
# -- would appreciate comments and suggestions.
# --
# -- All parts of the WORDS system, source code and data files, are made freely
# -- available to anyone who wishes to use them, for whatever purpose.
# PYTHON PORT:
# Copyright (c) 2026 Jim O'Grady
# This Python codebase is a derivative work ported from the original Ada source.
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notices and this permission notice shall be included in
# all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

from __future__ import annotations
from typing import Final, List, Optional, Tuple, Dict, BinaryIO, TextIO
from pydantic import BaseModel, ConfigDict
from pathlib import Path

# --- Dependencies (Simulated from previously migrated modules) ---
from ..inflections_package import (
    InflectionRecord, InflectionRecordIOService, NullInflectionRecord, 
    MAX_ENDING_SIZE, PartOfSpeechType,  SIZE_OF_INFLECTIONS_SECTION,
    InflectionsPackage,QualityRecordIOService,QualityRecord
)
from ..support_utils.initialize_logging import initialize_logging

# --- Exceptions ---
class MakeinflError(Exception): pass
class InflectionProcessingError(MakeinflError): pass

# --- Migration Service ---

class MakeinflService:
    """
    Expert migration of the 'Makeinfl' Ada utility .
    Processes raw inflection data into the 5-section INFLECTS.SEC format.
    """
    
    # 570 records per section #[cite: 2457-2459]
    MAX_LEL_ENTRIES: Final[int] = SIZE_OF_INFLECTIONS_SECTION 
    RECORD_SIZE_BYTES: Final[int] = 37 # Example size, must match your exact struct

    def __init__(self, porting: bool = True):
        self.porting = porting
        self.number_of_inflections: int = 0
        self.m: int = 0
        self.n1, self.n2, self.n3, self.n4, self.n5 = 0, 0, 0, 0, 0
        
        # Replicates: type Latin_Inflections is array (0 .. Max_Ending_Size, Character)
        # Using a Dict of Lists to replicate the Ada linked-list buckets #[cite: 2621-2623]
        self.l_i: Dict[Tuple[int, str], List[InflectionRecord]] = {}
        self.ip = InflectionsPackage();

    def run(self, input_lat: Path = Path("INFLECTS.LAT"), 
            output_sec: Path = Path("INFLECTS.SEC"),
            output_lin: Path = Path("INFLECTS.LIN")) -> None:
        """Main execution sequence #[cite: 2669-2694]."""
        print(f"Produces {output_sec.name} file from {input_lat.name}.")
        
        self._load_inflections_list(input_lat)
        self._list_to_lel_file(output_sec)
        print(f"File {output_sec.name}  --  Loaded")

        # Establish index arrays from the freshly generated SEC file
        self.ip.establish_inflections_section()
        
        if not self.porting:
            print(f"using FILE_INFLECTIONS_SECTIONS, also produces {output_lin.name} file") #[cite: 2670]
            self._generate_lin_file(output_sec, output_lin)
        # Replicate Ada line 74: "LINE_INFLECTIONS finds M inflections"
        print()
        print(f"LINE_INFLECTIONS finds {self.m} inflections")
        print()
        
        self._print_array_diagnostics()
        
        # Final block: N5, N1, N2, N3, N4
        print()
        print(f"{self.n5}    {self.n1}    {self.n2}    {self.n3}    {self.n4}    ")
        print()

    def _load_inflections_list(self, path: Path) -> None:
        """
        Implementation of Load_Inflections_List #[cite: 2625-2637].
        Populates the character-and-size binned buckets.
        """
        print("Begin  LOAD_INFLECTIONS_LIST") #[cite: 2626]
        self.number_of_inflections = 0
        self.l_i.clear()
        
        try:
            with open(path, "r", encoding="ascii") as f:
                for line in f:
                    s = line.strip()
                    if not s or s.startswith("--"):
                        continue
                    
                    ir, _ = InflectionRecordIOService.get_from_string(s) #[cite: 2629]
                    sn = ir.ending.size
                    sx = ' ' if sn == 0 else ir.ending.suf[sn - 1] #[cite: 2630-2632]
                    print("From Strng",s,sx,sn)
                    
                    key = (sn, sx)
                    if key not in self.l_i:
                        self.l_i[key] = []
                        
                    # CRITICAL: Insert at 0 replicates Ada's `new Inflection_Item'(Ir, L_I(Sn, Sx))`
                    # This reverses the list order exactly as the Ada linked-list does.
                    self.l_i[key].insert(0, ir) 
                    self.number_of_inflections += 1
                    
        except Exception as e:
            raise InflectionProcessingError(f"Error reading {path}: {e}")
            
        print(f"INFLECTIONS_LIST LOADED   {self.number_of_inflections}") #[cite: 2636]

    def _is_qu_pronoun(self, ir: InflectionRecord) -> bool:
        """Helper to identify the Qu-Pronoun kludge #[cite: 2643, 2662-2663]."""
        if ir.qual.pofs == PartOfSpeechType.PRON and ir.qual.pron is not None:
            return ir.qual.pron.declension.which in (1, 2)
        return False

    def _list_to_lel_file(self, path: Path) -> None:
        """
        Implementation of List_To_Lel_File .
        Constructs the 5 distinct 570-record blocks.
        """
        with open(path, "wb") as f:
            # Section 5: Blank Endings #[cite: 2639-2641]
            lel_5 = self._extract_section([(' ', ' ')], condition=lambda ir: True)
            self.n5 = len(lel_5)
            self._write_section(f, 5, lel_5)

            # Section 1: 'a' .. 'i' (excluding Qu-Pronouns) #[cite: 2642-2646]
            lel_1 = self._extract_section(self._char_range('a', 'i'), 
                                          condition=lambda ir: not self._is_qu_pronoun(ir))
            self._write_section(f, 1, lel_1)
            self.n1 = len(lel_1)

            # Section 2: 'm' .. 'r' (excluding Qu-Pronouns) #[cite: 2647-2651]
            lel_2 = self._extract_section(self._char_range('m', 'r'), 
                                          condition=lambda ir: not self._is_qu_pronoun(ir))
            self.n2 = len(lel_2)
            self._write_section(f, 2, lel_2)

            # Section 3: 's' (excluding Qu-Pronouns) #[cite: 2652-2656]
            lel_3 = self._extract_section([('s', 's')], 
                                          condition=lambda ir: not self._is_qu_pronoun(ir))
            self.n3 = len(lel_3)
            self._write_section(f, 3, lel_3)

            # Section 4: 't' .. 'u' PLUS all Qu-Pronouns #[cite: 2657-2665]
            lel_4 = self._extract_section(self._char_range('t', 'u'), condition=lambda ir: True)
            
            # The Kludge: Sweep everything again for Qu-Pronouns 
            for ch in [chr(i) for i in range(ord('a'), ord('z')+1)]:
                for n in range(MAX_ENDING_SIZE, 0, -1):
                    key = (n, ch)
                    if key in self.l_i:
                        for ir in self.l_i[key]:
                            if self._is_qu_pronoun(ir):
                                lel_4.append(ir)
            
            self.n4 = len(lel_4)
            self._write_section(f, 4, lel_4)

    def _char_range(self, start: str, end: str) -> List[Tuple[str, str]]:
        return [(chr(i), chr(i)) for i in range(ord(start), ord(end) + 1)]

    def _extract_section(self, char_ranges: List[Tuple[str, str]], condition) -> List[InflectionRecord]:
        """Iterates over the buckets (reverse size, alphabetic chars) to build a section."""
        section_data = []
        for start_ch, end_ch in char_ranges:
            for ch_ord in range(ord(start_ch), ord(end_ch) + 1):
                ch = chr(ch_ord)
                # Reverse loop over Max_Ending_Size down to 1 #[cite: 2642]
                for n in range(MAX_ENDING_SIZE, 0, -1):
                    key = (n, ch)
                    print("looking for key",key)
                    if key in self.l_i:
                        for ir in self.l_i[key]:
                            if condition(ir):
                                section_data.append(ir)
                # section 5 is different
                if ( ch == " ") :
                    key=(0,ch)
                    print("looking for key",key)
                    if key in self.l_i:
                        for ir in self.l_i[key]:
                            if condition(ir):
                                section_data.append(ir)
        return section_data

    def _write_section(self, file_handle: BinaryIO, section_index: int, records: List[InflectionRecord]) -> None:
        """Pads the block to MAX_LEL_ENTRIES and writes it at the correct Direct_IO offset."""
        if len(records) > self.MAX_LEL_ENTRIES:
            for ir in records:
                print("Too many entries In section",section_index,InflectionRecordIOService.put_to_string(ir))
            raise ValueError(f"Section {section_index} exceeds maximum size of {self.MAX_LEL_ENTRIES}")
            
        # 1-based index calculation for file offset
        offset = (section_index - 1) * (self.MAX_LEL_ENTRIES * self.RECORD_SIZE_BYTES)
        file_handle.seek(offset)
        
        for ir in records:
            file_handle.write(InflectionRecordIOService.to_bytes(ir))
            
        # Pad the remainder of the block with Null records #[cite: 2624]
        null_bytes = InflectionRecordIOService.to_bytes(NullInflectionRecord)
        for _ in range(self.MAX_LEL_ENTRIES - len(records)):
            file_handle.write(null_bytes)

    def _generate_lin_file(self, input_sec: Path, output_lin: Path) -> None:
        """
        Generates the human-readable .LIN dump of the binary inflections database
        with strict fixed-width columns replicating Ada's Set_Col #[cite: 1323-1332].
        """
        # In Ada, the output writes Bel (Blank endings, mapped to Section 5) first, 
        # followed sequentially by Lel sections 1 through 4#[cite: 1325, 1328].
        section_order = [5, 1, 2, 3, 4]
        
        with open(input_sec, "rb") as sec_file, open(output_lin, "w", encoding="ascii") as lin_file:
            for section in section_order:
                # 1-based offset calculation
                offset = (section - 1) * (self.MAX_LEL_ENTRIES * self.RECORD_SIZE_BYTES)
                sec_file.seek(offset)
                
                # Bel array contains 80 records, Lel sections contain 570 records
                records_to_read = 80 if section == 5 else self.MAX_LEL_ENTRIES
                
                for _ in range(records_to_read):
                    raw_bytes = sec_file.read(self.RECORD_SIZE_BYTES)
                    if not raw_bytes or len(raw_bytes) < self.RECORD_SIZE_BYTES:
                        break
                        
                    ir, _ = InflectionRecordIOService.from_bytes(raw_bytes)
                    
                    # Skip Null_Inflection_Record #[cite: 1325, 1329]
                    if self._is_null_record(ir):
                        continue
                        
                    # --- Fixed Width Column Formatting ---
                    # Ada's Set_Col sets the 1-based column for the NEXT string printed.
                    # Col 1: Quality_Record (Implicit start)
                    # Col 50: Stem_Key_Type #[cite: 1326, 1330]
                    # Col 52: Ending_Record #[cite: 1326, 1330]
                    # Col 62: Age_Type #[cite: 1327, 1331]
                    # Col 64: Frequency_Type #[cite: 1327, 1331]
                    
                    # Convert fields to strings using your established serialization logic
                    lines_written += 1
                    qual_str = self._format_quality(ir.qual) 
                    key_str = str(ir.key)
                    ending_str = self._format_ending(ir.ending)
                    age_str = ir.age.name
                    freq_str = ir.freq.name
                    
                    # Python ljust() simulates Ada's absolute column positioning.
                    # Col 50 means padding the first string to 49 characters.
                    # Col 52 means padding the second string to 2 characters (50 + 2 = 52).
                    # Col 62 means padding the third string to 10 characters (52 + 10 = 62).
                    # Col 64 means padding the fourth string to 2 characters (62 + 2 = 64).
                    
                    line = (
                        qual_str[:49].ljust(49) +
                        key_str[:2].ljust(2) +
                        ending_str[:10].ljust(10) +
                        age_str[:2].ljust(2) +
                        freq_str
                    )
                    
                    lin_file.write(line + "\n")
        return lines_written

    def _is_null_record(self, ir: InflectionRecord) -> bool:
        # Comparison logic based on how NullInflectionRecord is instantiated
        # or compare raw bytes via InflectionRecordIOService if standard eq fails.
        return ir == NullInflectionRecord

    def _print_array_diagnostics(self) -> None:
        """Replicates the exhaustive diagnostic reporting of Bel, Lel, and Pel indexes."""
        
        # Size 0, character space loop
        belf_val = self.ip.belf.get((0, ' '), 0)
        bell_val = self.ip.bell.get((0, ' '), 0)
        print(f"0    {' '}    {belf_val}  {bell_val}    {bell_val - belf_val + 1}")
        print()

        # Lel arrays reverse sweep
        for ch_ord in range(ord('a'), ord('z') + 1):
            ch = chr(ch_ord)
            for n in range(MAX_ENDING_SIZE, 0, -1):
                lell_val = self.ip.lell.get((n, ch), 0)
                lelf_val = self.ip.lelf.get((n, ch), 0)
                if lell_val > 0 and lelf_val <= lell_val:
                    print(f"{n}    {ch}    {lelf_val}  {lell_val}    {lell_val - lelf_val + 1}")
        print()

        # Pel arrays reverse sweep
        for ch_ord in range(ord('a'), ord('z') + 1):
            ch = chr(ch_ord)
            for n in range(MAX_ENDING_SIZE, 0, -1):
                pell_val = self.ip.pell.get((n, ch), 0)
                pelf_val = self.ip.pelf.get((n, ch), 0)
                if pell_val > 0 and pelf_val <= pell_val:
                    print(f"{n}    {ch}    {pelf_val}  {pell_val}    {pell_val - pelf_val + 1}")
        print()
    # --- Formatting Helper Stubs (to match Text_IO defaults) ---

    def _format_quality(self, qual: QualityRecord) -> str:
        """Helper: Replicates Ada's Quality_Record_IO.Put"""
        ret_str = QualityRecordIOService.put_to_string(qual)
        # Returns a space-separated string of the variant's active fields
        # Note: Must be implemented to match Ada's Enumeration_IO output
        #return f"{qual.pofs.name}"
        return ret_str

    def _format_ending(self, ending: EndingRecord) -> str:
        """Helper: Replicates Ada's Ending_Record_IO.Put"""
        # Ending_Record_IO puts the integer size, then the fixed-width string
        return f"{ending.size}  {ending.suf.strip()}"

if __name__ == "__main__":
    initialize_logging()
    service = MakeinflService()
    try:
        service.run()
    except MakeinflError as e:
        print(f"FAILED: {e}")
