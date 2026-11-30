// K = 00. Box: 16 pixels wide, 20 rows tall, starting at row 0.
// Draw one full 16-pixel word at the left edge of each of 20 rows.

(LOOP)
    @KBD
    D=M
    @DRAW
    D;JNE

// No key is pressed: clear the 20-word-high rectangle.
(CLEAR)
    @SCREEN
    D=A
    @R13
    M=D
    @20
    D=A
    @R14
    M=D
(CLEAR_LOOP)
    @R13
    A=M
    M=0
    @32
    D=A
    @R13
    M=D+M
    @R14
    MD=M-1
    @CLEAR_LOOP
    D;JGT
    @LOOP
    0;JMP

// A key is pressed: draw the black rectangle.
(DRAW)
    @SCREEN
    D=A
    @R13
    M=D
    @20
    D=A
    @R14
    M=D
(DRAW_LOOP)
    @R13
    A=M
    M=-1
    @32
    D=A
    @R13
    M=D+M
    @R14
    MD=M-1
    @DRAW_LOOP
    D;JGT
    @LOOP
    0;JMP
