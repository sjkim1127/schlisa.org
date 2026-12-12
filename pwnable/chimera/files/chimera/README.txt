================================================================
 Chimera
================================================================

[Category]      Pwn (type confusion / info disclosure)
[Difficulty]    ★★★★
[Flag format]   LISATHON{...}

----------------------------------------------------------------
 Connection
----------------------------------------------------------------
  Remote service. Develop against the handout binary offline, then run your
  exploit against the live service to read the flag:

      nc  <HOST>  <PORT>            (organizers will post the address)

  The mission key is NOT in the handout binary. It exists only in the live
  process, loaded into the machine's cell array beyond your reach.

----------------------------------------------------------------
 What it is
----------------------------------------------------------------
`chimera` is a tiny machine with 16 slots. Every slot holds a TAGGED value that
is one of two types:

  - INT : any 64-bit integer.
  - REF : a checked handle into the machine's cell array.

A REF is the only way to read a cell, and the `ref` constructor enforces the
rule  0 <= index < (number of user cells)  when it builds one. So, on paper, an
honest program can only ever read cells inside your own small region.

The mission key is loaded into the cell array far past that region. A sound type
discipline keeps it unreachable. Find where the type discipline slips, forge a
REF that points where no honest REF can, and read the key out.

The binary is stripped. Reverse it to recover the slot/value representation
(how a tag and a value are stored together), the exact checks each command
performs, and -- most importantly -- the one command whose handling is not
careful about tags.

----------------------------------------------------------------
 Console protocol (one command per line, text)
----------------------------------------------------------------
  int  <r> <v>     slot r = INT v            (v is a signed 64-bit integer)
  ref  <r> <i>     slot r = REF i            (requires 0 <= i < user cells)
  swap <a> <b>     exchange the values held in slots a and b
  read <r>         slot r must be a REF; prints "cell=<value>" for the cell it
                   points at
  quit             close the session

  Notes:
  - Reads are clamped to the machine's arena, so you cannot crash the service;
    the arena is much larger than your user region and the key lives inside it.
  - `read` prints the raw 64-bit contents of a cell as a signed decimal.

Example session:
  ref 0 5
  read 0            # reads one of your own cells (all zero to start)
  int 3 1234
  read 3            # error: not a reference

`client.py` speaks this protocol so you can drive the service from Python.
Everything here is synthetic.
