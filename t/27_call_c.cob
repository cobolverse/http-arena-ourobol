       IDENTIFICATION DIVISION.
       PROGRAM-ID. CALLC.
      * CALL of C library functions, as cobc -fstatic-call does it:
      * BY VALUE passes a number, BY REFERENCE an address, RETURNING
      * takes the function's int
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 N                        BINARY-LONG VALUE -42.
       01 NEG8                     BINARY-DOUBLE VALUE -7.
       01 R                        BINARY-LONG.
       01 R8                       BINARY-DOUBLE.
       01 U                        BINARY-LONG UNSIGNED.
       01 FILL-CHAR                BINARY-LONG VALUE 120.
       01 K3                       BINARY-LONG VALUE 3.
       01 K2                       BINARY-LONG VALUE 2.
       01 TXT.
           05 TXT-CHARS            PIC X(5) VALUE "hello".
           05 FILLER               PIC X VALUE X"00".
       01 BUF                      PIC X(8) VALUE "abcdefgh".
       01 SHOW                     PIC 9(9).
       PROCEDURE DIVISION.
           CALL "abs" USING BY VALUE N RETURNING R
           MOVE R TO SHOW
           DISPLAY "abs " SHOW
           CALL "strlen" USING BY REFERENCE TXT RETURNING R
           MOVE R TO SHOW
           DISPLAY "strlen " SHOW
           CALL "memset" USING BY REFERENCE BUF BY VALUE FILL-CHAR
                BY VALUE K3
           DISPLAY "memset " BUF
           CALL "memcpy" USING BUF(4:2) TXT BY VALUE K2
           END-CALL
           DISPLAY "memcpy " BUF
           CALL "toupper" USING BY VALUE 97 RETURNING U
           MOVE U TO SHOW
           DISPLAY "toupper " SHOW
           CALL "labs" USING BY VALUE NEG8 RETURNING R8
           MOVE R8 TO SHOW
           DISPLAY "labs " SHOW
           CALL "getpid" RETURNING R
           IF R > 0
               DISPLAY "getpid > 0"
           END-IF
           STOP RUN.
