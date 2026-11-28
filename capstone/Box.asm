
// Box program - K = 54
// Starting row = 54
// Height = 20 rows
// Width = 48 pixels (3 words)

(LOOP)
    @KBD
    D=M
    @SETWHITE
    D;JEQ

    @color
    M=-1
    @DRAW
    0;JMP

(SETWHITE)
    @color
    M=0

(DRAW)
    @18112
    D=A
    @ptr
    M=D

    @20
    D=A
    @rows
    M=D

(ROW)
    @3
    D=A
    @cols
    M=D

(COL)
    @color
    D=M
    @ptr
    A=M
    M=D

    @ptr
    M=M+1

    @cols
    M=M-1
    D=M
    @COL
    D;JGT

    @29
    D=A
    @ptr
    M=D+M

    @rows
    M=M-1
    D=M
    @ROW
    D;JGT

    @LOOP
    0;JMP
