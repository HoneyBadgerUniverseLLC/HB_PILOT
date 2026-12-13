.include "gizmo.inc"
.section .text,"ax",@progbits
.global _app_start
.macro SAY msg
    lda #<\msg
    ldx #>\msg
    jsr puts
.endm
.macro OUT ch
    ldx #\ch
    GIZMO_CALL GIZMO_PUTCHAR
.endm
; Long conditional jump: inverse condition skips JMP.
.macro JIF inverse,target
    \inverse 1f
    jmp \target
1:
.endm
.set ptr,0x20
_app_start:
    cld
    stz count
    stz last_cr
    SAY banner
editor:
    SAY prompt
    jsr readline
    lda cancelled
    JIF beq,quit
    lda overflow
    JIF beq,line_error
    lda length
    JIF bne,editor
    lda input
    cmp #'/'
    beq command
    lda count
    cmp #24
    bcc append
    SAY fullmsg
    jmp editor
append:
    lda count
    jsr address
    ldy #0
copy:
    lda input,y
    sta (ptr),y
    beq copied
    iny
    bra copy
copied:
    inc count
    jmp editor
command:
    lda input+1
    cmp #'R'
    JIF bne,run
    cmp #'L'
    beq list
    cmp #'N'
    beq clear
    cmp #'D'
    beq drop
    cmp #'Q'
    JIF bne,quit
    SAY helpmsg
    jmp editor
clear:
    stz count
    jmp editor
drop:
    lda count
    JIF bne,editor
    dec count
    jmp editor
list:
    stz line_pc
listloop:
    lda line_pc
    cmp count
    JIF bcc,editor
    jsr address
    jsr printptr
    jsr newline
    inc line_pc
    bra listloop
run:
    stz line_pc
    stz matched
    stz answer
    stz depth
    stz budget
    lda #16
    sta budget+1
    ldx #25
    lda #0
initvars:
    sta vars,x
    dex
    bpl initvars
execute:
    lda budget
    bne tick
    lda budget+1
    JIF bne,limit_error
    dec budget+1
tick:
    dec budget
    lda line_pc
    cmp count
    JIF bcc,finished
    jsr address
    inc line_pc
    ldy #0
    lda (ptr),y
    cmp #'%'
    bne dispatch
    iny
    iny
    lda (ptr),y
    cmp #':'
    JIF beq,bad
    iny
    lda (ptr),y
    beq execute
dispatch:
    sta opcode
    iny
    lda (ptr),y
    cmp #':'
    JIF beq,bad
    iny
    lda opcode
    cmp #'T'
    JIF bne,type
    cmp #'A'
    JIF bne,accept
    cmp #'M'
    JIF bne,match
    cmp #'Y'
    JIF bne,yes
    cmp #'N'
    JIF bne,no
    cmp #'J'
    JIF bne,jump
    cmp #'U'
    JIF bne,use
    cmp #'R'
    JIF bne,ret
    cmp #'Z'
    JIF bne,zero_var
    cmp #'B'
    JIF bne,bump
    cmp #'C'
    JIF bne,compute
    cmp #'X'
    JIF bne,compare_num
    cmp #'E'
    JIF bne,finished
    jmp bad
type:
    lda (ptr),y
    beq typed
    cmp #'#'
    beq number
    tax
    GIZMO_CALL GIZMO_PUTCHAR
    iny
    bra type
number:
    iny
    lda (ptr),y
    jsr var_index
    JIF bcc,bad
    lda vars,x
    jsr print_bcd
    iny
    bra type
typed:
    jsr newline
    jmp execute
accept:
    lda (ptr),y
    beq plain
    cmp #'#'
    JIF beq,bad
    iny
    lda (ptr),y
    jsr var_index
    JIF bcc,bad
    stx target
    jsr read_answer
    lda length
    cmp #1
    beq one
    cmp #2
    JIF beq,bad
    lda answer
    jsr digit
    JIF bcc,bad
    asl a
    asl a
    asl a
    asl a
    sta temp
    lda answer+1
    bra lastdigit
one:
    stz temp
    lda answer
lastdigit:
    jsr digit
    JIF bcc,bad
    ora temp
    ldx target
    sta vars,x
    jmp execute
plain:
    jsr read_answer
    jmp execute
read_answer:
    SAY inputprompt
    jsr readline
    lda cancelled
    ora overflow
    beq answer_ok
    pla
    pla
    jmp finished
answer_ok:
    ldy #0
answercopy:
    lda input,y
    sta answer,y
    beq answerdone
    iny
    bra answercopy
answerdone:
    rts
match:
    stz matched
    ldx #0
matchloop:
    lda (ptr),y
    beq matchend
    cmp #','
    beq matchend
    cmp answer,x
    bne mismatch
    inx
    iny
    bra matchloop
matchend:
    cpx #0
    beq mismatch
    lda #1
    sta matched
    jmp execute
mismatch:
    lda (ptr),y
    JIF bne,execute
    iny
    cmp #','
    bne mismatch
    ldx #0
    bra matchloop
yes:
    lda matched
    JIF bne,execute
    bra conditional
no:
    lda matched
    JIF beq,execute
conditional:
    lda (ptr),y
    jmp dispatch
use:
    ldx depth
    cpx #16
    JIF bcc,bad
    lda line_pc
    sta returns,x
    inc depth
jump:
    lda (ptr),y
    sta target
    stz line_pc
seek:
    lda line_pc
    cmp count
    JIF bcc,bad
    jsr address
    ldy #0
    lda (ptr),y
    cmp #'%'
    bne nextlabel
    iny
    lda (ptr),y
    cmp target
    JIF bne,execute
nextlabel:
    inc line_pc
    bra seek
ret:
    lda depth
    JIF bne,bad
    dec depth
    ldx depth
    lda returns,x
    sta line_pc
    jmp execute
zero_var:
    lda (ptr),y
    jsr var_index
    JIF bcc,bad
    stz vars,x
    jmp execute
bump:
    lda (ptr),y
    jsr var_index
    JIF bcc,bad
    sed
    clc
    lda vars,x
    adc #1
    sta vars,x
    cld
    jmp execute
compute:
    lda (ptr),y
    jsr var_index
    JIF bcc,bad
    stx target
    iny
    lda (ptr),y
    cmp #'='
    JIF beq,bad
    iny
    jsr operand
    JIF bcc,bad
    sta leftval
    lda (ptr),y
    beq saveleft
    sta oper
    iny
    jsr operand
    JIF bcc,bad
    sta rightval
    lda (ptr),y
    JIF beq,bad
    lda oper
    cmp #'+'
    beq addition
    cmp #'-'
    beq subtraction
    cmp #'*'
    beq multiply
    cmp #'/'
    beq divide
    jmp bad
saveleft:
    lda leftval
    bra store
addition:
    sed
    clc
    lda leftval
    adc rightval
    bra store
subtraction:
    sed
    sec
    lda leftval
    sbc rightval
    bra store
multiply:
    stz result
    sed
mul_loop:
    lda rightval
    beq mul_done
    sec
    sbc #1
    sta rightval
    clc
    lda result
    adc leftval
    sta result
    bra mul_loop
mul_done:
    lda result
    bra store
divide:
    lda rightval
    JIF bne,divzero
    stz result
    sed
div_loop:
    lda leftval
    cmp rightval
    bcc div_done
    sec
    sbc rightval
    sta leftval
    clc
    lda result
    adc #1
    sta result
    bra div_loop
div_done:
    lda result
store:
    cld
    ldx target
    sta vars,x
    jmp execute
compare_num:
    jsr operand
    JIF bcc,bad
    sta leftval
    lda (ptr),y
    sta oper
    iny
    jsr operand
    JIF bcc,bad
    sta rightval
    lda (ptr),y
    JIF beq,bad
    stz matched
    lda oper
    cmp #'='
    beq eq
    cmp #'<'
    beq lt
    cmp #'>'
    beq gt
    jmp bad
eq:
    lda leftval
    cmp rightval
    beq true
    jmp execute
lt:
    lda leftval
    cmp rightval
    bcc true
    jmp execute
gt:
    lda leftval
    cmp rightval
    beq false
    bcs true
false:
    jmp execute
true:
    inc matched
    jmp execute
; Read one uppercase variable or one/two decimal digits; Y advances.
operand:
    lda (ptr),y
    jsr var_index
    bcs op_digit
    lda vars,x
    iny
    clc
    rts
op_digit:
    lda (ptr),y
    jsr digit
    bcs invalid
    sta temp
    iny
    lda (ptr),y
    jsr digit
    bcs single
    pha
    lda temp
    asl a
    asl a
    asl a
    asl a
    sta temp
    pla
    ora temp
    iny
    clc
    rts
single:
    lda temp
    clc
    rts
var_index:
    cmp #'A'
    bcc invalid
    cmp #'Z'+1
    bcs invalid
    sec
    sbc #'A'
    tax
    clc
    rts
digit:
    cmp #'0'
    bcc invalid
    cmp #'9'+1
    bcs invalid
    sec
    sbc #'0'
    clc
    rts
invalid:
    sec
    rts
finished:
    SAY endmsg
    jmp editor
bad:
    cld
    SAY errormsg
    jmp editor
line_error:
    SAY longmsg
    jmp editor
limit_error:
    SAY limitmsg
    jmp editor
divzero:
    SAY zeromsg
    jmp editor
quit:
    cld
    lda #0
    rts
; 24 * 64 bytes, page-aligned source buffer.
address:
    sta temp
    and #3
    asl a
    asl a
    asl a
    asl a
    asl a
    asl a
    sta ptr
    lda temp
    lsr a
    lsr a
    clc
    adc #>program
    sta ptr+1
    rts
readline:
    stz length
    stz cancelled
    stz overflow
read:
    GIZMO_CALL GIZMO_GETCHAR
    cmp #10
    bne not_lf
    ldx last_cr
    stz last_cr
    bne read
    bra submit
not_lf:
    stz last_cr
    cmp #27
    beq cancel
    cmp #3
    beq cancel
    cmp #13
    beq cr
    cmp #8
    beq erase
    cmp #127
    beq erase
    cmp #32
    bcc read
    cmp #127
    bcs read
    ldy length
    cpy #63
    bcs over
    sta input,y
    inc length
    tax
    GIZMO_CALL GIZMO_PUTCHAR
    bra read
over:
    lda #1
    sta overflow
    bra read
erase:
    lda overflow
    bne read
    lda length
    beq read
    dec length
    OUT 8
    OUT 32
    OUT 8
    bra read
cancel:
    inc cancelled
    bra submit
cr:
    inc last_cr
submit:
    ldy length
    lda #0
    sta input,y
    jsr newline
    rts
puts:
    sta ptr
    stx ptr+1
printptr:
    ldy #0
pnext:
    lda (ptr),y
    beq pdone
    tax
    GIZMO_CALL GIZMO_PUTCHAR
    iny
    bne pnext
pdone:
    rts
newline:
    OUT 13
    OUT 10
    rts
print_bcd:
    pha
    lsr a
    lsr a
    lsr a
    lsr a
    clc
    adc #'0'
    tax
    GIZMO_CALL GIZMO_PUTCHAR
    pla
    and #15
    clc
    adc #'0'
    tax
    GIZMO_CALL GIZMO_PUTCHAR
    rts
banner: .asciz "Honey Badger PILOT / GizmoOS 0.5\r\nEnter source lines. /RUN /LIST /NEW /DROP /QUIT\r\n"
prompt: .asciz "PILOT> "
inputprompt: .asciz "? "
fullmsg: .asciz "Program full (24 lines).\r\n"
helpmsg: .asciz "Commands: /RUN /LIST /NEW /DROP /QUIT\r\n"
endmsg: .asciz "[END]\r\n"
errormsg: .asciz "[PILOT ERROR]\r\n"
longmsg: .asciz "[LINE TOO LONG]\r\n"
limitmsg: .asciz "[STEP LIMIT]\r\n"
zeromsg: .asciz "DIVISION BY ZERO\r\n"
count: .byte 0
line_pc: .byte 0
length: .byte 0
cancelled: .byte 0
overflow: .byte 0
last_cr: .byte 0
matched: .byte 0
target: .byte 0
opcode: .byte 0
temp: .byte 0
oper: .byte 0
leftval: .byte 0
rightval: .byte 0
result: .byte 0
depth: .byte 0
budget: .word 0
vars: .space 26,0
returns: .space 16,0
input: .space 64,0
answer: .space 64,0
.balign 256,0
program: .space 1536,0
