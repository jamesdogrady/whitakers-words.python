
import sys
from pathlib import Path
from typing import Dict, Final, List, Optional, Tuple

from pydantic import BaseModel, Field, ConfigDict

# --- Dependencies (Imported from previously migrated modules) ---
from ..dictionary_package import (
    DictionaryKind
)
from ..inflections_package import MAX_STEM_SIZE
from ..latin_utils import StringsPackage
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry, DictionaryEntryIOService

# --- Custom Exceptions ---

class MakeStemError(Exception):
    """Base exception for MAKESTEM processing errors."""
    pass

class StemFileError(MakeStemError):
    """Raised when stem file or index file operations fail."""
    pass

# --- Data Models (Integrity via Pydantic) ---

class StemIndexRecord(BaseModel):
    """
    Equivalent to the index record used for INDX_FILE.
    Stores the first and last record indices for character pairs.
    """
    model_config = ConfigDict(validate_assignment=True)
    chars: str = Field(..., min_length=2, max_length=2)
    first_index: int = Field(default=0, ge=0)
    last_index: int = Field(default=0, ge=0)

# --- Migration Service ---


class MakeStemService:
    """
    Expert migration of the Ada MAKESTEM procedure to Python 3.12+.
    Processes the dictionary to create indexed binary stem files and their lookup indices.
    """

    def __init__(self, d_k: DictionaryKind = DictionaryKind.Xxx):
        # Maps to the D_K variable in the Ada procedure
        self.d_k: DictionaryKind = d_k 
        self.strings_service = StringsPackage()
        
        # Extension mapping for Whitaker's files 
        self.ext = "GEN" if d_k == DictionaryKind.General else "SPE"
        
        # Index maps for character pairs
        self.bdlf: Dict[Tuple[str, str], int] = {}
        self.bdll: Dict[Tuple[str, str], int] = {}
        self.ddlf: Dict[Tuple[str, str], int] = {}
        self.ddll: Dict[Tuple[str, str], int] = {}

    def run(self) -> None:
        """
        Main execution logic for the MAKESTEM procedure.
        Reads STEMLIST and writes to STEMFILE and INDXFILE [cite: 614-617].
        """
        stem_list_base = f"STEMLIST.{self.ext}"
        stem_file_base = f"STEMFILE.{self.ext}"
        indx_file_base = f"INDXFILE.{self.ext}"
        
        print(f"MAKESTEM creating {stem_file_base} and {indx_file_base}")

        try:
            self._initialize_index_maps()
            
            # Note: Whitaker's STEMFILE is typically a binary/direct IO file.
            # Here we use text mode for parity with the provided snippet.
            with open(stem_list_base, "r") as f_in, open(stem_file_base, "w") as f_out:
                record_count = 0
                
                # --- General Dictionary Special Case (ESSE stem) [cite: 617-626] ---
                if self.d_k == DictionaryKind.General:
                    line = f_in.readline()
                    if line:
                        record_count += 1
                        self.bdlf[(' ', ' ')] = record_count
                        # Logic: Write the record and update the ' ' pair index
                        f_out.write(line)
                        self.bdll[(' ', ' ')] = record_count

                # --- Main Stem Processing Loop [cite: 627-659] ---
                ofc, osc = 'a', ' '
                self.bdlf[(ofc, ' ')] = record_count + 1

                for line in f_in:
                    if not line.strip(): continue
                    
                    record_count += 1
                    fc = line[0].lower()
                    sc = line[1].lower()

                    # Whitaker's character normalization [cite: 634-635]
                    fc = fc.replace('v', 'u').replace('j', 'i')
                    sc = sc.replace('v', 'u').replace('j', 'i')

                    # Handle Character Pair Transitions [cite: 645-658]
                    if fc != ofc:
                        if osc == ' ': self.bdll[(ofc, osc)] = record_count - 1
                        else: self.ddll[(ofc, osc)] = record_count - 1
                        
                        if sc == ' ': self.bdlf[(fc, sc)] = record_count
                        else: self.ddlf[(fc, sc)] = record_count
                        ofc, osc = fc, sc
                    elif sc != osc:
                        if osc == ' ': self.bdll[(fc, osc)] = record_count - 1
                        else: self.ddll[(fc, osc)] = record_count - 1
                        
                        if sc == ' ': self.bdlf[(fc, sc)] = record_count
                        else: self.ddlf[(fc, sc)] = record_count
                        osc = sc

                    f_out.write(line)

                # Finalize last entry [cite: 660]
                if osc == ' ': self.bdll[(ofc, osc)] = record_count
                else: self.ddll[(ofc, osc)] = record_count

            self._write_index_file(indx_file_base)

        except Exception as e:
            print(f"Fatal error during MAKESTEM: {e}")
            raise StemFileError(str(e))

    def _initialize_index_maps(self) -> None:
        """Initializes all index maps to zero ."""
        for c1 in [chr(c) for c in range(ord('a'), ord('z') + 1)]:
            for c2 in [' '] + [chr(c) for c in range(ord('a'), ord('z') + 1)]:
                self.bdlf[(c1, c2)] = 0
                self.bdll[(c1, c2)] = 0
                self.ddlf[(c1, c2)] = 0
                self.ddll[(c1, c2)] = 0

    def _write_index_file(self, filename: str) -> None:
        """Writes character-pair indices to the INDX_File ."""
        with open(filename, "w", encoding="utf-8") as f:
            # 1. Write Bdlf/Bdll (Second char is space) [cite: 661-663]
            for c1_code in range(ord('a'), ord('z') + 1):
                c1, c2 = chr(c1_code), ' '
                f.write(f"{c1}{c2} {self.bdlf[(c1, c2)]:>6} {self.bdll[(c1, c2)]:>6}\n")

            # 2. Write Ddlf/Ddll (Both chars are letters) [cite: 664-666]
            for c1_code in range(ord('a'), ord('z') + 1):
                c1 = chr(c1_code)
                for c2_code in range(ord('a'), ord('z') + 1):
                    c2 = chr(c2_code)
                    f.write(f"{c1}{c2} {self.ddlf[(c1, c2)]:>6} {self.ddll[(c1, c2)]:>6}\n")
                for c1_code in range(ord('a'), ord('z') + 1):
                    c1 = chr(c1_code)
                    for c2_code in range(ord('a'), ord('z') + 1):
                        c2 = chr(c2_code)
                        self._put_index_line(f, c1, c2)

    def _put_index_line(self, f, c1: str, c2: str) -> None:
        """Helper to format and write a single index line."""
        f_idx = self.bdlf[(c1, c2)]
        l_idx = self.bdll[(c1, c2)]
        # Ada formatting: Put(Indx_File, (I, J)); Put(' '); Put(Bdlf); Put(' '); Put(Bdll);
        f.write(f"{c1}{c2} {f_idx:>6} {l_idx:>6} \n")

# --- Public API ---

def main():
    """Implements the Ada Load_Dictionary prompt."""
    print("What dictionary to use, GENERAL or SPECIAL (Reply G or S) => ", end="")
    sys.stdout.flush()
    choice = sys.stdin.read(1).upper()
    
    if choice == 'S':
        d_k = DictionaryKind.Special
    else:
        d_k = DictionaryKind.General
        
    service = MakeStemService(d_k)
    service.run()

if __name__ == "__main__":
    main()
