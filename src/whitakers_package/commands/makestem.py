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


import sys
from pathlib import Path
from typing import Dict, Final, List, Optional, Tuple

from pydantic import BaseModel, Field, ConfigDict
import logging
import traceback

# --- Dependencies (Imported from previously migrated modules) ---
from ..dictionary_package import (
    DictionaryKind
)
from ..inflections_package import MAX_STEM_SIZE
from ..latin_utils import StringsPackage
from ..dictionary_package.latin_utils_dictionary_package_dictionary_entry_io import DictionaryEntry, DictionaryEntryIOService
from ..support_utils import  DictionaryStemIOService
from ..support_utils.initialize_logging import initialize_logging

logger = logging.getLogger(__name__)
initialize_logging()

class MakeStemError(Exception):
    pass

class StemFileError(MakeStemError):
    pass

# --- Data Models & IO Services ---

class StemIndexRecord(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    chars: str = Field(..., min_length=2, max_length=2)
    first_index: int = Field(default=0, ge=0)
    last_index: int = Field(default=0, ge=0)

# --- Migration Service ---

class MakeStemService:
    def __init__(self, d_k: DictionaryKind = DictionaryKind.Xxx):
        self.d_k: DictionaryKind = d_k 
        self.strings_service = StringsPackage()
        self.ext = "GEN" if d_k == DictionaryKind.General else "SPE"
        
        self.bdlf: Dict[Tuple[str, str], int] = {}
        self.bdll: Dict[Tuple[str, str], int] = {}
        self.ddlf: Dict[Tuple[str, str], int] = {}
        self.ddll: Dict[Tuple[str, str], int] = {}

    def put_indices(self, ch: str) -> None:
        """Implementation of Ada's Put_Indices for stdout tracking."""
        wd = ch[0:2]
        if ch == "  ":
            if self.bdlf.get((ch[0], ch[1]), 0) > 0 and self.bdll.get((ch[0], ch[1]), 0) >= self.bdlf.get((ch[0], ch[1]), 0):
                f_idx = self.bdlf[(ch[0], ch[1])]
                l_idx = self.bdll[(ch[0], ch[1])]
                print(f"CH = ({ch}) index is of range  {f_idx} .. {l_idx}    number {l_idx - f_idx + 1}")
        elif len(ch) > 1 and ch[1] == ' ':
            if self.bdlf.get((ch[0], ch[1]), 0) > 0 and self.bdll.get((ch[0], ch[1]), 0) >= self.bdlf.get((ch[0], ch[1]), 0):
                f_idx = self.bdlf[(ch[0], ch[1])]
                l_idx = self.bdll[(ch[0], ch[1])]
                print(f"CH = ({ch}) index is of range  {f_idx} .. {l_idx}    number {l_idx - f_idx + 1}")
        else:
            if self.ddlf.get((wd[0], wd[1]), 0) > 0 and self.ddll.get((wd[0], wd[1]), 0) >= self.ddlf.get((wd[0], wd[1]), 0):
                f_idx = self.ddlf[(wd[0], wd[1])]
                l_idx = self.ddll[(wd[0], wd[1])]
                print(f"CH = ({wd}) index is of range  {f_idx} .. {l_idx}    number {l_idx - f_idx + 1}")

    def run(self) -> None:
        stem_list_base = f"STEMLIST.{self.ext}"
        stem_file_base = f"STEMFILE.{self.ext}"
        indx_file_base = f"INDXFILE.{self.ext}"
        
        print(f"Creates {stem_file_base} and {indx_file_base} from {stem_list_base}")

        try:
            self._initialize_index_maps()
            
            with open(stem_list_base, "r") as f_in, open(stem_file_base, "wb") as f_out:
                record_count = 0
                
                if self.d_k == DictionaryKind.General:
                    record_count += 1
                    self.bdlf[(' ', ' ')] = record_count
                    self.bdll[(' ', ' ')] = 0
                    
                    line = f_in.readline()
                    if line:
                        print(line.rstrip())
                        ds = DictionaryStemIOService.from_string(line)
                        f_out.write(DictionaryStemIOService.to_bytes(ds))
                        self.bdll[(' ', ' ')] = record_count
                        self.put_indices("  ")

                ofc, osc = 'a', ' '
                self.bdlf[(ofc, ' ')] = record_count + 1

                for line in f_in:
                    if not line.strip():
                        print("Trim (Line (1 .. Last)) BLANK")
                        break
                    
                    record_count += 1
                    fc = line[0].lower()
                    sc = line[1].lower()

                    fc = fc.replace('v', 'u').replace('j', 'i')
                    sc = sc.replace('v', 'u').replace('j', 'i')

                    if sc == ' ':
                        if fc != ofc:
                            self.bdlf[(fc, ' ')] = record_count

                    ds = DictionaryStemIOService.from_string(line)
                    f_out.write(DictionaryStemIOService.to_bytes(ds))

                    if fc != ofc:
                        if osc == ' ':
                            self.bdll[(ofc, osc)] = record_count - 1
                        else:
                            self.ddll[(ofc, osc)] = record_count - 1
                        
                        if sc == ' ':
                            self.bdlf[(fc, sc)] = record_count
                        else:
                            self.ddlf[(fc, sc)] = record_count
                        
                        print(f"'   Osc = '{osc}'")
                        self.put_indices(ofc + osc)
                        ofc, osc = fc, sc

                    elif sc != osc:
                        if osc == ' ':
                            self.bdll[(fc, osc)] = record_count - 1
                            self.ddlf[(fc, sc)] = record_count
                            self.put_indices(fc + osc)
                            osc = sc
                        else:
                            self.ddll[(fc, osc)] = record_count - 1
                            self.ddlf[(fc, sc)] = record_count
                            self.put_indices(fc + osc)
                            osc = sc

                self.ddll[(ofc, osc)] = record_count
                self.put_indices(ofc + osc)

            self._write_index_file(indx_file_base)

        except Exception as e:
            print(f"Fatal error during MAKESTEM: {e}")
            traceback.print_exc()
            raise StemFileError(str(e))

    def _initialize_index_maps(self) -> None:
        chars = [' '] + [chr(c) for c in range(ord('a'), ord('z') + 1)]
        for c1 in chars:
            for c2 in chars:
                self.bdlf[(c1, c2)] = 0
                self.bdll[(c1, c2)] = 0
                self.ddlf[(c1, c2)] = 0
                self.ddll[(c1, c2)] = 0

    def _write_index_file(self, filename: str) -> None:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"{' '}{' '} {self.bdlf[(' ', ' ')]:>11} {self.bdll[(' ', ' ')]:>11} \n")
            for c1_code in range(ord('a'), ord('z') + 1):
                c1 = chr(c1_code)
                for c2 in [' ']:
                    # Using Ada's standard 11-character width for integers
                    f.write(f"{c1}{c2} {self.bdlf[(c1, c2)]:>11} {self.bdll[(c1, c2)]:>11} \n")

            for c1_code in range(ord('a'), ord('z') + 1):
                c1 = chr(c1_code)
                for c2_code in range(ord('a'), ord('z') + 1):
                    c2 = chr(c2_code)
                    f.write(f"{c1}{c2} {self.ddlf[(c1, c2)]:>11} {self.ddll[(c1, c2)]:>11} \n")

def main():
    print("What dictionary to use, GENERAL or SPECIAL (Reply G or S) => ", end="")
    sys.stdout.flush()
    choice = sys.stdin.read(1).upper()
    
    d_k = DictionaryKind.Special if choice == 'S' else DictionaryKind.General
    service = MakeStemService(d_k)
    service.run()

if __name__ == "__main__":
    main()
