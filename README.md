This is a port of Whitakers-words from ada to python.
The initial ada is taken from https://github.com/mk270/whitakers-words
around March 15, 2026.  

The initial py code was created by google gemini. Gemini was also used
thoughout the port, alongside manual fixes.

The program creates binary data files that are not bit-wise compatible with what
the ADA program produces.  These are installed in the python package.
Whitespace in output is not the same as in the ADA program.

Installation:

run make
then install the python package.
pip3 install .

The releases has a whl that can also be installed.
pip3 install X.whl.

The main program is 
words.
which should be installed in the path by the pip3 install.

venv might be useful for this cases.

words has text propmpts for what it expects, but you input a latin word and it
puts out information on a possible translations of that word.
Using ~E will switch to english and will give several (but not all) possible
latin words related to the english word. 

Most of the tools in src/whitakers_package/tools were not compiled by the
Makefile in the original ADA.  The tools are ported but not tested.

The python source is in more directories than the ADA src.  In some, but not
all cases where ADA indicated in the file name it was a package,
the packages were split out. The port was not especially careful to insure that definitions were in the same file as in the ADA code, so there are
some questionable placements of class defintiions.


