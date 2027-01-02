/***********************************************************************
 *
 *  PROJEKT:   Autorennen 1.0.1 fuer FreeGEOS
 *  DATEI:     rnasm.h  -  kleine Assembler-Funktionen fuer Watcom
 *
 *  Sie fuellen und kopieren Speicher wortweise. Beim Zusammensetzen der
 *  Bilder steckt fast die ganze Rechenzeit in diesen Funktionen. Dazu
 *  kommt MulSine, die Multiplikation mit einem Sinus.
 *
 ***********************************************************************/

/* n Bytes ab d fuellen: abwechselnd unteres und oberes Byte von pair */
extern void FillPixels(byte *d, word pair, word n);
#pragma aux FillPixels =          \
    "shr cx,1"                  \
    "rep stosw"                 \
    "adc cx,cx"                 \
    "rep stosb"                 \
    parm [es di] [ax] [cx]      \
    modify exact [cx di];

/* n Bytes von s nach d kopieren, vorwaerts */
extern void CopyPixels(byte *d, const byte *s, word n);
#pragma aux CopyPixels =           \
    "push ds"                   \
    "mov ds,dx"                 \
    "shr cx,1"                  \
    "rep movsw"                 \
    "adc cx,cx"                 \
    "rep movsb"                 \
    "pop ds"                    \
    parm [es di] [dx si] [cx]   \
    modify exact [cx si di];

/* n Bytes ab d durch eine Tabelle mit 256 Eintraegen schicken (Schatten
 * und Leuchten) */
extern void MapPixels(byte *d, const byte *tab, word n);
#pragma aux MapPixels =          \
    "push ds"                   \
    "mov ds,dx"                 \
    "next: mov al,es:[di]"      \
    "xlatb"                     \
    "stosb"                     \
    "loop next"                 \
    "pop ds"                    \
    parm [es di] [dx bx] [cx]   \
    modify exact [ax cx di];

/* n Punkte von s vorwaerts nach d rueckwaerts kopieren: Spiegelbild */
extern void CopyPixelsMirrored(byte *d, const byte *s, word n);
#pragma aux CopyPixelsMirrored =          \
    "push ds"                   \
    "mov ds,dx"                 \
    "next: lodsb"               \
    "mov es:[di],al"            \
    "dec di"                    \
    "loop next"                 \
    "pop ds"                    \
    parm [es di] [dx si] [cx]   \
    modify exact [ax cx si di];

/* a * b / 16384, also mal einem Sinus aus rnmal.goh */
extern sword MulSine(sword a, sword b);
#pragma aux MulSine =             \
    "imul dx"                   \
    "shl ax,1"                  \
    "rcl dx,1"                  \
    "shl ax,1"                  \
    "rcl dx,1"                  \
    parm [ax] [dx]              \
    value [dx]                  \
    modify exact [ax dx];
