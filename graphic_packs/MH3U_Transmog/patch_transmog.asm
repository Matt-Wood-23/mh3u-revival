[MH3U_Transmog_US_v32]
moduleMatches = 0x9D2F15E5

.origin = codecave

; the profile's armor entries: chest, arms, waist, legs, head
_tmOut:
.uint 0x40
.uint 0x60
.uint 0x50
.uint 0x70
.uint 0x30

; r3 = the local hunter (sPlayer +0x40 + 4 x seat, seat = sGame +0x4B) or 0
_tmLocal:
lis r12, 0x1020
lwz r12, -9316(r12)
cmpwi r12, 0
beq _tmLocalNone
lbz r11, 0x4B(r12)
cmplwi r11, 8
bge _tmLocalNone
lis r12, 0x1031
lwz r12, 19328(r12)
cmpwi r12, 0
beq _tmLocalNone
slwi r11, r11, 2
add r12, r12, r11
lwz r3, 0x40(r12)
blr
_tmLocalNone:
li r3, 0
blr

; r3 = slot (0 weapon, 1 chest .. 5 head) -> r3 = the box entry the chosen Equipment Set has there, or 0
_tmSetEntry:
lis r12, 0x1031
lwz r12, 24400(r12)
cmpwi r12, 0
beq _tmSetNone
li r11, ($set - 1) * 76
add r11, r11, r12
addi r11, r11, 0x4FE0
lhz r10, 0(r11)
cmplwi r10, 0xFFFF
beq _tmSetNone
slwi r3, r3, 1
lhzx r10, r11, r3
cmplwi r10, 1000
bge _tmSetNone
slwi r10, r10, 4
add r3, r12, r10
addi r3, r3, 0x1160
blr
_tmSetNone:
li r3, 0
blr

; r3 = armor entry, r4 = pad -> r3 = its model (the game's own lookup, tail call)
_tmModel:
mr r5, r3
lis r3, 0x1031
lwz r3, 19328(r3)
b 0x02159700

; r3 = a marked armor entry, r4 = its type, r5 = pad -> r3 = the model of the look its mark names (the entry briefly
; made the look's piece: type, id)
_tmMarkedModel:
mflr r0
stwu r1, -0x20(r1)
stw r0, 0x24(r1)
stw r30, 0x18(r1)
stw r31, 0x1C(r1)
mr r31, r3
lwz r30, 0(r3)
lhz r0, 0xE(r3)
andi. r0, r0, 0x7FFF
bne _tmMarkedType
li r4, 0
_tmMarkedType:
stb r4, 0(r3)
sth r0, 2(r3)
mr r4, r5
bl _tmModel
stw r30, 0(r31)
lwz r30, 0x18(r1)
lwz r31, 0x1C(r1)
lwz r0, 0x24(r1)
mtlr r0
addi r1, r1, 0x20
blr

; r3 = model -> r3 = the model armorUpdate loads for it (0x40, 0xC8-0xCE, 0xD0 load as model 1)
_tmLoadsAs:
cmplwi r3, 0x40
beq _tmLoadsOne
cmplwi r3, 0xC8
blt _tmLoadsSame
cmplwi r3, 0xCE
ble _tmLoadsOne
cmplwi r3, 0xD0
bne _tmLoadsSame
_tmLoadsOne:
li r3, 1
_tmLoadsSame:
blr

; r3 = weapon model number, r4 = weapon type -> r5 = 1 if the loader treats it as missing (r3 kept)
_tmMissing:
li r5, 1
cmpwi r4, 7
bne _tmMissingLs
cmpwi r3, 0x37
beq _tmMissingYes
_tmMissingLs:
cmpwi r4, 14
bne _tmMissingHammer
cmpwi r3, 0x2E
beq _tmMissingYes
cmpwi r3, 0x2F
beq _tmMissingYes
_tmMissingHammer:
cmpwi r4, 9
beq _tmMissing33
cmpwi r4, 18
bne _tmMissingNo
_tmMissing33:
cmpwi r3, 0x33
beq _tmMissingYes
_tmMissingNo:
li r5, 0
_tmMissingYes:
blr

; setPartModel (player r3, part r4, model r5, force r6), at its entry
_tmSetPart:
cmplwi r4, 5
bge _tmSetPartGo
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r25, 0x14(r1)
mr r31, r3
mr r30, r4
mr r29, r5
mr r28, r6
lwz r26, 0xE30(r31)
cmpwi r26, 0
beq _tmSetPartDone
bl _tmLocal
cmplw r3, r31
beq _tmSetPartLocal
; another hunter: its block B entry marked -> the look's model in place of the real one
slwi r25, r30, 4
add r25, r25, r26
addi r25, r25, 0x358
lhz r0, 0xE(r25)
andi. r0, r0, 0x8000
beq _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
addi r4, r30, 1
mr r5, r26
bl _tmMarkedModel
mr r29, r3
b _tmSetPartDone
_tmSetPartLocal:
; the local hunter: the real piece's model -> the set piece's
addi r3, r30, 1
bl _tmSetEntry
mr. r25, r3
beq _tmSetPartDone
lbz r0, 0(r25)
addi r12, r30, 1
cmpw r0, r12
bne _tmSetPartDone
slwi r3, r30, 4
add r3, r3, r26
addi r3, r3, 0x358
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
mr r29, r3
_tmSetPartDone:
mr r3, r31
mr r4, r30
mr r5, r29
mr r6, r28
lwz r0, 0x34(r1)
mtlr r0
lmw r25, 0x14(r1)
addi r1, r1, 0x30
_tmSetPartGo:
cmpwi r6, 0
b 0x028745CC

; armorUpdate's epilogue (player r30; r23..r31 are restored right after, LR from its frame)
_tmArmor:
stwu r1, -0x10(r1)
mr r23, r3
mr r31, r30
lwz r29, 0xE30(r31)
cmpwi r29, 0
beq _tmArmorEnd
bl _tmLocal
cmplw r3, r31
beq _tmArmorLocal
; another hunter: a part showing the real piece of a marked entry is asked for the look
lhz r0, 0x412(r29)
andi. r0, r0, 0x1F
bne _tmArmorEnd
li r28, 0
_tmArmorOther:
slwi r27, r28, 4
add r27, r27, r29
addi r27, r27, 0x358
lhz r0, 0xE(r27)
andi. r0, r0, 0x8000
beq _tmArmorOtherNext
mr r3, r27
addi r4, r28, 1
mr r5, r29
bl _tmMarkedModel
mr r26, r3
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorOtherNext
mr r3, r27
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorOtherNext
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x028745C8
_tmArmorOtherNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorOther
b _tmArmorEnd
_tmArmorLocal:
lhz r24, 0x412(r29)
andi. r24, r24, 0x1F
li r28, 0
_tmArmorLocalLoop:
addi r3, r28, 1
bl _tmSetEntry
mr. r27, r3
beq _tmArmorLocalNext
lbz r0, 0(r27)
addi r12, r28, 1
cmpw r0, r12
bne _tmArmorLocalNext
cmpwi r24, 0
bne _tmArmorDye
; a part showing the real piece (set while the hunter wasn't the local one yet: loads) is asked for the look
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
mr r3, r27
mr r4, r29
bl _tmModel
mr r26, r3
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorDye
slwi r3, r28, 4
add r3, r3, r29
addi r3, r3, 0x358
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorDye
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x028745C8
_tmArmorDye:
; the set piece's colour into block A (+4..+7), when block A holds the hunter's own piece (its equipped copy,
; sUserData +0x70 + 16 x piece: type, level, id alike)
lis r12, 0x1031
lwz r12, 24400(r12)
slwi r11, r28, 4
add r12, r12, r11
lwz r0, 0x70(r12)
add r11, r11, r29
lwz r10, 0x2F8(r11)
cmplw r0, r10
bne _tmArmorLocalNext
lwz r0, 4(r27)
stw r0, 0x2FC(r11)
_tmArmorLocalNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorLocalLoop
_tmArmorEnd:
mr r3, r23
addi r1, r1, 0x10
lmw r23, 0xC(r1)
b 0x02874570

; the weapon model loader's weaponModelOf call (sPlayer r3, entry r4) -> r3 = model number
_tmWeapon:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r27, 0x1C(r1)
mr r31, r4
bl 0x021598C4
mr r30, r3
lbz r29, 0(r31)
bl _tmLocal
cmpwi r3, 0
beq _tmWeaponOther
lwz r12, 0xE30(r3)
cmpwi r12, 0
beq _tmWeaponOther
addi r11, r12, 0x3B8
cmplw r11, r31
beq _tmWeaponLocal
addi r11, r12, 0x3C8
cmplw r11, r31
beq _tmWeaponLocal
_tmWeaponOther:
; another hunter's weapon, marked: its look's number (the entry's id briefly the look's)
lhz r28, 0xE(r31)
andi. r0, r28, 0x8000
beq _tmWeaponDone
andi. r28, r28, 0x7FFF
beq _tmWeaponDone
lhz r27, 2(r31)
sth r28, 2(r31)
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r31
bl 0x021598C4
sth r27, 2(r31)
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
b _tmWeaponDone
_tmWeaponLocal:
; the local hunter: the set's weapon, if it is of the type worn
li r3, 0
bl _tmSetEntry
mr. r28, r3
beq _tmWeaponDone
lbz r0, 0(r28)
cmpw r0, r29
bne _tmWeaponDone
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r28
bl 0x021598C4
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
_tmWeaponDone:
mr r3, r30
lwz r0, 0x34(r1)
mtlr r0
lmw r27, 0x1C(r1)
addi r1, r1, 0x30
blr

; packProfile's end (out r30; r29..r31 and LR are restored right after): the real gear goes out marked with the set's
; pieces (+0xE = 0x8000 | look id, when not the same piece) and in their colours
_tmPack:
mr r31, r30
li r30, 0
_tmPackLoop:
addi r3, r30, 1
bl _tmSetEntry
cmpwi r3, 0
beq _tmPackNext
lbz r0, 0(r3)
addi r12, r30, 1
cmpw r0, r12
bne _tmPackNext
lis r12, _tmOut@ha
addi r12, r12, _tmOut@l
slwi r11, r30, 2
lwzx r11, r12, r11
add r11, r11, r31
lwz r10, 0(r11)
lwz r9, 0(r3)
xor r10, r10, r9
lis r8, 0xFF00
ori r8, r8, 0xFFFF
and. r10, r10, r8
beq _tmPackDye
lhz r0, 2(r3)
ori r0, r0, 0x8000
sth r0, 0xE(r11)
_tmPackDye:
lwz r0, 4(r3)
stw r0, 4(r11)
_tmPackNext:
addi r30, r30, 1
cmpwi r30, 5
blt _tmPackLoop
li r3, 0
bl _tmSetEntry
mr. r29, r3
beq _tmPackEnd
lbz r0, 0(r29)
lbz r12, 0x20(r31)
cmpw r0, r12
bne _tmPackEnd
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r29
bl 0x021598C4
lbz r4, 0(r29)
bl _tmMissing
cmpwi r5, 0
bne _tmPackEnd
lhz r0, 2(r29)
ori r0, r0, 0x8000
sth r0, 0x2E(r31)
_tmPackEnd:
li r3, 1
b 0x0219AB8C

; r3 = 1 when the local hunter's block A and worn weapon hold its own gear (type, level, id as its equipped copies):
; the status page shows any hunter's gear from there
_tmOwnPage:
mflr r0
stwu r1, -0x10(r1)
stw r0, 0x14(r1)
bl _tmLocal
cmpwi r3, 0
beq _tmOwnNo
lwz r11, 0xE30(r3)
cmpwi r11, 0
beq _tmOwnNo
lis r12, 0x1031
lwz r12, 24400(r12)
cmpwi r12, 0
beq _tmOwnNo
lwz r0, 0x3B8(r11)
lwz r10, 0x60(r12)
cmplw r0, r10
bne _tmOwnNo
addi r11, r11, 0x2E8
addi r12, r12, 0x60
li r10, 5
mtctr r10
_tmOwnLoop:
lwzu r0, 16(r11)
lwzu r10, 16(r12)
cmplw r0, r10
bne _tmOwnNo
bdnz _tmOwnLoop
li r3, 1
b _tmOwnEnd
_tmOwnNo:
li r3, 0
_tmOwnEnd:
lwz r0, 0x14(r1)
mtlr r0
addi r1, r1, 0x10
blr

; the status page's name of a piece (type r4, id r5; the entry in r25) -> r3 = the name; a layered piece: its look's
; name in the look colour (a buffer per slot: weapon, chest .. head; the game keeps the string)
_tmName:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r26, 0x18(r1)
mr r31, r4
mr r30, r5
bl 0x0215956C
mr. r29, r3
beq _tmNameDone
cmpwi r31, 0
beq _tmNameDone
cmpwi r31, 6
beq _tmNameDone
lbz r0, 0(r25)
cmpw r0, r31
bne _tmNameDone
lhz r0, 2(r25)
cmpw r0, r30
bne _tmNameDone
li r27, 0
cmpwi r31, 6
bgt _tmNameMark
mr r27, r31
_tmNameMark:
; marked (another hunter's look, or yours online): layered unless the mark names the piece itself
lhz r0, 0xE(r25)
andi. r12, r0, 0x8000
beq _tmNameOwn
andi. r26, r0, 0x7FFF
cmpw r26, r30
beq _tmNameDone
b _tmNameLayer
_tmNameOwn:
; unmarked: the page holds your own gear and the set has another piece of this type there
bl _tmOwnPage
cmpwi r3, 0
beq _tmNameDone
mr r3, r27
bl _tmSetEntry
mr. r28, r3
beq _tmNameDone
lbz r0, 0(r28)
cmpw r0, r31
bne _tmNameDone
lhz r26, 2(r28)
cmpw r26, r30
beq _tmNameDone
cmpwi r27, 0
bne _tmNameLayer
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r28
bl 0x021598C4
mr r4, r31
bl _tmMissing
cmpwi r5, 0
bne _tmNameDone
_tmNameLayer:
; the look's name (id r26; 0 = no piece)
lis r28, _tmNoPiece@ha
addi r28, r28, _tmNoPiece@l
cmpwi r26, 0
beq _tmNameLook
mr r4, r31
mr r5, r26
bl 0x0215956C
mr. r28, r3
beq _tmNameDone
_tmNameLook:
mr r29, r28
lis r28, _tmNames@ha
addi r28, r28, _tmNames@l
mulli r0, r27, 96
add r28, r28, r0
mr r11, r28
lis r12, _tmColOpen@ha
addi r12, r12, _tmColOpen@l
_tmCopyOpen:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyNameStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
b _tmCopyOpen
_tmCopyNameStart:
mr r12, r29
li r10, 64
mtctr r10
_tmCopyName:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyCloseStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
bdnz _tmCopyName
_tmCopyCloseStart:
lis r12, _tmColClose@ha
addi r12, r12, _tmColClose@l
_tmCopyClose:
lbz r0, 0(r12)
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
cmpwi r0, 0
bne _tmCopyClose
mr r29, r28
_tmNameDone:
mr r3, r29
lwz r0, 0x34(r1)
mtlr r0
lmw r26, 0x18(r1)
addi r1, r1, 0x30
blr

_tmColOpen:
.byte "<COL 7FD4FF>"
_tmColClose:
.byte "</COL>"
_tmNoPiece:
.byte "------"
.align 4
; the name buffers: 6 x 96 bytes
_tmNames:
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

0x028745C8 = b _tmSetPart
0x0287456C = b _tmArmor
0x02846510 = bl _tmWeapon
0x0209A2A4 = bl _tmWeapon
0x0219AB88 = b _tmPack
0x025E93E0 = bl _tmName

[MH3U_Transmog_EU_v32]
moduleMatches = 0xADA406E7, 0xA386FAF4, 0x9F1D81A4, 0x913F7DB7

.origin = codecave

; the profile's armor entries: chest, arms, waist, legs, head
_tmOut:
.uint 0x40
.uint 0x60
.uint 0x50
.uint 0x70
.uint 0x30

; r3 = the local hunter (sPlayer +0x40 + 4 x seat, seat = sGame +0x4B) or 0
_tmLocal:
lis r12, 0x1020
lwz r12, -9316(r12)
cmpwi r12, 0
beq _tmLocalNone
lbz r11, 0x4B(r12)
cmplwi r11, 8
bge _tmLocalNone
lis r12, 0x1031
lwz r12, 19328(r12)
cmpwi r12, 0
beq _tmLocalNone
slwi r11, r11, 2
add r12, r12, r11
lwz r3, 0x40(r12)
blr
_tmLocalNone:
li r3, 0
blr

; r3 = slot (0 weapon, 1 chest .. 5 head) -> r3 = the box entry the chosen Equipment Set has there, or 0
_tmSetEntry:
lis r12, 0x1031
lwz r12, 24400(r12)
cmpwi r12, 0
beq _tmSetNone
li r11, ($set - 1) * 76
add r11, r11, r12
addi r11, r11, 0x4FE0
lhz r10, 0(r11)
cmplwi r10, 0xFFFF
beq _tmSetNone
slwi r3, r3, 1
lhzx r10, r11, r3
cmplwi r10, 1000
bge _tmSetNone
slwi r10, r10, 4
add r3, r12, r10
addi r3, r3, 0x1160
blr
_tmSetNone:
li r3, 0
blr

; r3 = armor entry, r4 = pad -> r3 = its model (the game's own lookup, tail call)
_tmModel:
mr r5, r3
lis r3, 0x1031
lwz r3, 19328(r3)
b 0x02159678

; r3 = a marked armor entry, r4 = its type, r5 = pad -> r3 = the model of the look its mark names (the entry briefly
; made the look's piece: type, id)
_tmMarkedModel:
mflr r0
stwu r1, -0x20(r1)
stw r0, 0x24(r1)
stw r30, 0x18(r1)
stw r31, 0x1C(r1)
mr r31, r3
lwz r30, 0(r3)
lhz r0, 0xE(r3)
andi. r0, r0, 0x7FFF
bne _tmMarkedType
li r4, 0
_tmMarkedType:
stb r4, 0(r3)
sth r0, 2(r3)
mr r4, r5
bl _tmModel
stw r30, 0(r31)
lwz r30, 0x18(r1)
lwz r31, 0x1C(r1)
lwz r0, 0x24(r1)
mtlr r0
addi r1, r1, 0x20
blr

; r3 = model -> r3 = the model armorUpdate loads for it (0x40, 0xC8-0xCE, 0xD0 load as model 1)
_tmLoadsAs:
cmplwi r3, 0x40
beq _tmLoadsOne
cmplwi r3, 0xC8
blt _tmLoadsSame
cmplwi r3, 0xCE
ble _tmLoadsOne
cmplwi r3, 0xD0
bne _tmLoadsSame
_tmLoadsOne:
li r3, 1
_tmLoadsSame:
blr

; r3 = weapon model number, r4 = weapon type -> r5 = 1 if the loader treats it as missing (r3 kept)
_tmMissing:
li r5, 1
cmpwi r4, 7
bne _tmMissingLs
cmpwi r3, 0x37
beq _tmMissingYes
_tmMissingLs:
cmpwi r4, 14
bne _tmMissingHammer
cmpwi r3, 0x2E
beq _tmMissingYes
cmpwi r3, 0x2F
beq _tmMissingYes
_tmMissingHammer:
cmpwi r4, 9
beq _tmMissing33
cmpwi r4, 18
bne _tmMissingNo
_tmMissing33:
cmpwi r3, 0x33
beq _tmMissingYes
_tmMissingNo:
li r5, 0
_tmMissingYes:
blr

; setPartModel (player r3, part r4, model r5, force r6), at its entry
_tmSetPart:
cmplwi r4, 5
bge _tmSetPartGo
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r25, 0x14(r1)
mr r31, r3
mr r30, r4
mr r29, r5
mr r28, r6
lwz r26, 0xE30(r31)
cmpwi r26, 0
beq _tmSetPartDone
bl _tmLocal
cmplw r3, r31
beq _tmSetPartLocal
; another hunter: its block B entry marked -> the look's model in place of the real one
slwi r25, r30, 4
add r25, r25, r26
addi r25, r25, 0x358
lhz r0, 0xE(r25)
andi. r0, r0, 0x8000
beq _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
addi r4, r30, 1
mr r5, r26
bl _tmMarkedModel
mr r29, r3
b _tmSetPartDone
_tmSetPartLocal:
; the local hunter: the real piece's model -> the set piece's
addi r3, r30, 1
bl _tmSetEntry
mr. r25, r3
beq _tmSetPartDone
lbz r0, 0(r25)
addi r12, r30, 1
cmpw r0, r12
bne _tmSetPartDone
slwi r3, r30, 4
add r3, r3, r26
addi r3, r3, 0x358
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
mr r29, r3
_tmSetPartDone:
mr r3, r31
mr r4, r30
mr r5, r29
mr r6, r28
lwz r0, 0x34(r1)
mtlr r0
lmw r25, 0x14(r1)
addi r1, r1, 0x30
_tmSetPartGo:
cmpwi r6, 0
b 0x02874544

; armorUpdate's epilogue (player r30; r23..r31 are restored right after, LR from its frame)
_tmArmor:
stwu r1, -0x10(r1)
mr r23, r3
mr r31, r30
lwz r29, 0xE30(r31)
cmpwi r29, 0
beq _tmArmorEnd
bl _tmLocal
cmplw r3, r31
beq _tmArmorLocal
; another hunter: a part showing the real piece of a marked entry is asked for the look
lhz r0, 0x412(r29)
andi. r0, r0, 0x1F
bne _tmArmorEnd
li r28, 0
_tmArmorOther:
slwi r27, r28, 4
add r27, r27, r29
addi r27, r27, 0x358
lhz r0, 0xE(r27)
andi. r0, r0, 0x8000
beq _tmArmorOtherNext
mr r3, r27
addi r4, r28, 1
mr r5, r29
bl _tmMarkedModel
mr r26, r3
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorOtherNext
mr r3, r27
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorOtherNext
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x02874540
_tmArmorOtherNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorOther
b _tmArmorEnd
_tmArmorLocal:
lhz r24, 0x412(r29)
andi. r24, r24, 0x1F
li r28, 0
_tmArmorLocalLoop:
addi r3, r28, 1
bl _tmSetEntry
mr. r27, r3
beq _tmArmorLocalNext
lbz r0, 0(r27)
addi r12, r28, 1
cmpw r0, r12
bne _tmArmorLocalNext
cmpwi r24, 0
bne _tmArmorDye
; a part showing the real piece (set while the hunter wasn't the local one yet: loads) is asked for the look
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
mr r3, r27
mr r4, r29
bl _tmModel
mr r26, r3
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorDye
slwi r3, r28, 4
add r3, r3, r29
addi r3, r3, 0x358
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorDye
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x02874540
_tmArmorDye:
; the set piece's colour into block A (+4..+7), when block A holds the hunter's own piece (its equipped copy,
; sUserData +0x70 + 16 x piece: type, level, id alike)
lis r12, 0x1031
lwz r12, 24400(r12)
slwi r11, r28, 4
add r12, r12, r11
lwz r0, 0x70(r12)
add r11, r11, r29
lwz r10, 0x2F8(r11)
cmplw r0, r10
bne _tmArmorLocalNext
lwz r0, 4(r27)
stw r0, 0x2FC(r11)
_tmArmorLocalNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorLocalLoop
_tmArmorEnd:
mr r3, r23
addi r1, r1, 0x10
lmw r23, 0xC(r1)
b 0x028744E8

; the weapon model loader's weaponModelOf call (sPlayer r3, entry r4) -> r3 = model number
_tmWeapon:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r27, 0x1C(r1)
mr r31, r4
bl 0x0215983C
mr r30, r3
lbz r29, 0(r31)
bl _tmLocal
cmpwi r3, 0
beq _tmWeaponOther
lwz r12, 0xE30(r3)
cmpwi r12, 0
beq _tmWeaponOther
addi r11, r12, 0x3B8
cmplw r11, r31
beq _tmWeaponLocal
addi r11, r12, 0x3C8
cmplw r11, r31
beq _tmWeaponLocal
_tmWeaponOther:
; another hunter's weapon, marked: its look's number (the entry's id briefly the look's)
lhz r28, 0xE(r31)
andi. r0, r28, 0x8000
beq _tmWeaponDone
andi. r28, r28, 0x7FFF
beq _tmWeaponDone
lhz r27, 2(r31)
sth r28, 2(r31)
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r31
bl 0x0215983C
sth r27, 2(r31)
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
b _tmWeaponDone
_tmWeaponLocal:
; the local hunter: the set's weapon, if it is of the type worn
li r3, 0
bl _tmSetEntry
mr. r28, r3
beq _tmWeaponDone
lbz r0, 0(r28)
cmpw r0, r29
bne _tmWeaponDone
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r28
bl 0x0215983C
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
_tmWeaponDone:
mr r3, r30
lwz r0, 0x34(r1)
mtlr r0
lmw r27, 0x1C(r1)
addi r1, r1, 0x30
blr

; packProfile's end (out r30; r29..r31 and LR are restored right after): the real gear goes out marked with the set's
; pieces (+0xE = 0x8000 | look id, when not the same piece) and in their colours
_tmPack:
mr r31, r30
li r30, 0
_tmPackLoop:
addi r3, r30, 1
bl _tmSetEntry
cmpwi r3, 0
beq _tmPackNext
lbz r0, 0(r3)
addi r12, r30, 1
cmpw r0, r12
bne _tmPackNext
lis r12, _tmOut@ha
addi r12, r12, _tmOut@l
slwi r11, r30, 2
lwzx r11, r12, r11
add r11, r11, r31
lwz r10, 0(r11)
lwz r9, 0(r3)
xor r10, r10, r9
lis r8, 0xFF00
ori r8, r8, 0xFFFF
and. r10, r10, r8
beq _tmPackDye
lhz r0, 2(r3)
ori r0, r0, 0x8000
sth r0, 0xE(r11)
_tmPackDye:
lwz r0, 4(r3)
stw r0, 4(r11)
_tmPackNext:
addi r30, r30, 1
cmpwi r30, 5
blt _tmPackLoop
li r3, 0
bl _tmSetEntry
mr. r29, r3
beq _tmPackEnd
lbz r0, 0(r29)
lbz r12, 0x20(r31)
cmpw r0, r12
bne _tmPackEnd
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r29
bl 0x0215983C
lbz r4, 0(r29)
bl _tmMissing
cmpwi r5, 0
bne _tmPackEnd
lhz r0, 2(r29)
ori r0, r0, 0x8000
sth r0, 0x2E(r31)
_tmPackEnd:
li r3, 1
b 0x0219AB04

; r3 = 1 when the local hunter's block A and worn weapon hold its own gear (type, level, id as its equipped copies):
; the status page shows any hunter's gear from there
_tmOwnPage:
mflr r0
stwu r1, -0x10(r1)
stw r0, 0x14(r1)
bl _tmLocal
cmpwi r3, 0
beq _tmOwnNo
lwz r11, 0xE30(r3)
cmpwi r11, 0
beq _tmOwnNo
lis r12, 0x1031
lwz r12, 24400(r12)
cmpwi r12, 0
beq _tmOwnNo
lwz r0, 0x3B8(r11)
lwz r10, 0x60(r12)
cmplw r0, r10
bne _tmOwnNo
addi r11, r11, 0x2E8
addi r12, r12, 0x60
li r10, 5
mtctr r10
_tmOwnLoop:
lwzu r0, 16(r11)
lwzu r10, 16(r12)
cmplw r0, r10
bne _tmOwnNo
bdnz _tmOwnLoop
li r3, 1
b _tmOwnEnd
_tmOwnNo:
li r3, 0
_tmOwnEnd:
lwz r0, 0x14(r1)
mtlr r0
addi r1, r1, 0x10
blr

; the status page's name of a piece (type r4, id r5; the entry in r25) -> r3 = the name; a layered piece: its look's
; name in the look colour (a buffer per slot: weapon, chest .. head; the game keeps the string)
_tmName:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r26, 0x18(r1)
mr r31, r4
mr r30, r5
bl 0x021594E4
mr. r29, r3
beq _tmNameDone
cmpwi r31, 0
beq _tmNameDone
cmpwi r31, 6
beq _tmNameDone
lbz r0, 0(r25)
cmpw r0, r31
bne _tmNameDone
lhz r0, 2(r25)
cmpw r0, r30
bne _tmNameDone
li r27, 0
cmpwi r31, 6
bgt _tmNameMark
mr r27, r31
_tmNameMark:
; marked (another hunter's look, or yours online): layered unless the mark names the piece itself
lhz r0, 0xE(r25)
andi. r12, r0, 0x8000
beq _tmNameOwn
andi. r26, r0, 0x7FFF
cmpw r26, r30
beq _tmNameDone
b _tmNameLayer
_tmNameOwn:
; unmarked: the page holds your own gear and the set has another piece of this type there
bl _tmOwnPage
cmpwi r3, 0
beq _tmNameDone
mr r3, r27
bl _tmSetEntry
mr. r28, r3
beq _tmNameDone
lbz r0, 0(r28)
cmpw r0, r31
bne _tmNameDone
lhz r26, 2(r28)
cmpw r26, r30
beq _tmNameDone
cmpwi r27, 0
bne _tmNameLayer
lis r3, 0x1031
lwz r3, 19328(r3)
mr r4, r28
bl 0x0215983C
mr r4, r31
bl _tmMissing
cmpwi r5, 0
bne _tmNameDone
_tmNameLayer:
; the look's name (id r26; 0 = no piece)
lis r28, _tmNoPiece@ha
addi r28, r28, _tmNoPiece@l
cmpwi r26, 0
beq _tmNameLook
mr r4, r31
mr r5, r26
bl 0x021594E4
mr. r28, r3
beq _tmNameDone
_tmNameLook:
mr r29, r28
lis r28, _tmNames@ha
addi r28, r28, _tmNames@l
mulli r0, r27, 96
add r28, r28, r0
mr r11, r28
lis r12, _tmColOpen@ha
addi r12, r12, _tmColOpen@l
_tmCopyOpen:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyNameStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
b _tmCopyOpen
_tmCopyNameStart:
mr r12, r29
li r10, 64
mtctr r10
_tmCopyName:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyCloseStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
bdnz _tmCopyName
_tmCopyCloseStart:
lis r12, _tmColClose@ha
addi r12, r12, _tmColClose@l
_tmCopyClose:
lbz r0, 0(r12)
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
cmpwi r0, 0
bne _tmCopyClose
mr r29, r28
_tmNameDone:
mr r3, r29
lwz r0, 0x34(r1)
mtlr r0
lmw r26, 0x18(r1)
addi r1, r1, 0x30
blr

_tmColOpen:
.byte "<COL 7FD4FF>"
_tmColClose:
.byte "</COL>"
_tmNoPiece:
.byte "------"
.align 4
; the name buffers: 6 x 96 bytes
_tmNames:
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

0x02874540 = b _tmSetPart
0x028744E4 = b _tmArmor
0x02846488 = bl _tmWeapon
0x0209A2A8 = bl _tmWeapon
0x0219AB00 = b _tmPack
0x025E9358 = bl _tmName

[MH3U_Transmog_JP_v96]
moduleMatches = 0x348600A0

.origin = codecave

; the profile's armor entries: chest, arms, waist, legs, head
_tmOut:
.uint 0x40
.uint 0x60
.uint 0x50
.uint 0x70
.uint 0x30

; r3 = the local hunter (sPlayer +0x40 + 4 x seat, seat = sGame +0x4B) or 0
_tmLocal:
lis r12, 0x1020
lwz r12, -9780(r12)
cmpwi r12, 0
beq _tmLocalNone
lbz r11, 0x4B(r12)
cmplwi r11, 8
bge _tmLocalNone
lis r12, 0x1031
lwz r12, 18560(r12)
cmpwi r12, 0
beq _tmLocalNone
slwi r11, r11, 2
add r12, r12, r11
lwz r3, 0x40(r12)
blr
_tmLocalNone:
li r3, 0
blr

; r3 = slot (0 weapon, 1 chest .. 5 head) -> r3 = the box entry the chosen Equipment Set has there, or 0
_tmSetEntry:
lis r12, 0x1031
lwz r12, 23632(r12)
cmpwi r12, 0
beq _tmSetNone
li r11, ($set - 1) * 76
add r11, r11, r12
addi r11, r11, 0x4FE0
lhz r10, 0(r11)
cmplwi r10, 0xFFFF
beq _tmSetNone
slwi r3, r3, 1
lhzx r10, r11, r3
cmplwi r10, 1000
bge _tmSetNone
slwi r10, r10, 4
add r3, r12, r10
addi r3, r3, 0x1160
blr
_tmSetNone:
li r3, 0
blr

; r3 = armor entry, r4 = pad -> r3 = its model (the game's own lookup, tail call)
_tmModel:
mr r5, r3
lis r3, 0x1031
lwz r3, 18560(r3)
b 0x0215A748

; r3 = a marked armor entry, r4 = its type, r5 = pad -> r3 = the model of the look its mark names (the entry briefly
; made the look's piece: type, id)
_tmMarkedModel:
mflr r0
stwu r1, -0x20(r1)
stw r0, 0x24(r1)
stw r30, 0x18(r1)
stw r31, 0x1C(r1)
mr r31, r3
lwz r30, 0(r3)
lhz r0, 0xE(r3)
andi. r0, r0, 0x7FFF
bne _tmMarkedType
li r4, 0
_tmMarkedType:
stb r4, 0(r3)
sth r0, 2(r3)
mr r4, r5
bl _tmModel
stw r30, 0(r31)
lwz r30, 0x18(r1)
lwz r31, 0x1C(r1)
lwz r0, 0x24(r1)
mtlr r0
addi r1, r1, 0x20
blr

; r3 = model -> r3 = the model armorUpdate loads for it (the JP game loads every one as itself)
_tmLoadsAs:
blr

; r3 = weapon model number, r4 = weapon type -> r5 = 0 (the JP loader has every model)
_tmMissing:
li r5, 0
blr

; setPartModel (player r3, part r4, model r5, force r6), at its entry
_tmSetPart:
cmplwi r4, 5
bge _tmSetPartGo
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r25, 0x14(r1)
mr r31, r3
mr r30, r4
mr r29, r5
mr r28, r6
lwz r26, 0xE30(r31)
cmpwi r26, 0
beq _tmSetPartDone
bl _tmLocal
cmplw r3, r31
beq _tmSetPartLocal
; another hunter: its block B entry marked -> the look's model in place of the real one
slwi r25, r30, 4
add r25, r25, r26
addi r25, r25, 0x358
lhz r0, 0xE(r25)
andi. r0, r0, 0x8000
beq _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
addi r4, r30, 1
mr r5, r26
bl _tmMarkedModel
mr r29, r3
b _tmSetPartDone
_tmSetPartLocal:
; the local hunter: the real piece's model -> the set piece's
addi r3, r30, 1
bl _tmSetEntry
mr. r25, r3
beq _tmSetPartDone
lbz r0, 0(r25)
addi r12, r30, 1
cmpw r0, r12
bne _tmSetPartDone
slwi r3, r30, 4
add r3, r3, r26
addi r3, r3, 0x358
mr r4, r26
bl _tmModel
cmplw r3, r29
bne _tmSetPartDone
mr r3, r25
mr r4, r26
bl _tmModel
mr r29, r3
_tmSetPartDone:
mr r3, r31
mr r4, r30
mr r5, r29
mr r6, r28
lwz r0, 0x34(r1)
mtlr r0
lmw r25, 0x14(r1)
addi r1, r1, 0x30
_tmSetPartGo:
cmpwi r6, 0
b 0x0287408C

; armorUpdate's epilogue (player r30; r23..r31 are restored right after, LR from its frame)
_tmArmor:
stwu r1, -0x10(r1)
mr r23, r3
mr r31, r30
lwz r29, 0xE30(r31)
cmpwi r29, 0
beq _tmArmorEnd
bl _tmLocal
cmplw r3, r31
beq _tmArmorLocal
; another hunter: a part showing the real piece of a marked entry is asked for the look
lhz r0, 0x412(r29)
andi. r0, r0, 0x1F
bne _tmArmorEnd
li r28, 0
_tmArmorOther:
slwi r27, r28, 4
add r27, r27, r29
addi r27, r27, 0x358
lhz r0, 0xE(r27)
andi. r0, r0, 0x8000
beq _tmArmorOtherNext
mr r3, r27
addi r4, r28, 1
mr r5, r29
bl _tmMarkedModel
mr r26, r3
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorOtherNext
mr r3, r27
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorOtherNext
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x02874088
_tmArmorOtherNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorOther
b _tmArmorEnd
_tmArmorLocal:
lhz r24, 0x412(r29)
andi. r24, r24, 0x1F
li r28, 0
_tmArmorLocalLoop:
addi r3, r28, 1
bl _tmSetEntry
mr. r27, r3
beq _tmArmorLocalNext
lbz r0, 0(r27)
addi r12, r28, 1
cmpw r0, r12
bne _tmArmorLocalNext
cmpwi r24, 0
bne _tmArmorDye
; a part showing the real piece (set while the hunter wasn't the local one yet: loads) is asked for the look
slwi r12, r28, 2
add r12, r12, r29
lwz r25, 0x3D8(r12)
mr r3, r27
mr r4, r29
bl _tmModel
mr r26, r3
bl _tmLoadsAs
cmplw r25, r3
beq _tmArmorDye
slwi r3, r28, 4
add r3, r3, r29
addi r3, r3, 0x358
mr r4, r29
bl _tmModel
bl _tmLoadsAs
cmplw r25, r3
bne _tmArmorDye
mr r3, r31
mr r4, r28
mr r5, r26
li r6, 0
bl 0x02874088
_tmArmorDye:
; the set piece's colour into block A (+4..+7), when block A holds the hunter's own piece (its equipped copy,
; sUserData +0x70 + 16 x piece: type, level, id alike)
lis r12, 0x1031
lwz r12, 23632(r12)
slwi r11, r28, 4
add r12, r12, r11
lwz r0, 0x70(r12)
add r11, r11, r29
lwz r10, 0x2F8(r11)
cmplw r0, r10
bne _tmArmorLocalNext
lwz r0, 4(r27)
stw r0, 0x2FC(r11)
_tmArmorLocalNext:
addi r28, r28, 1
cmpwi r28, 5
blt _tmArmorLocalLoop
_tmArmorEnd:
mr r3, r23
addi r1, r1, 0x10
lmw r23, 0xC(r1)
b 0x02874030

; the weapon model loader's weaponModelOf call (sPlayer r3, entry r4) -> r3 = model number
_tmWeapon:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r27, 0x1C(r1)
mr r31, r4
bl 0x0215A90C
mr r30, r3
lbz r29, 0(r31)
bl _tmLocal
cmpwi r3, 0
beq _tmWeaponOther
lwz r12, 0xE30(r3)
cmpwi r12, 0
beq _tmWeaponOther
addi r11, r12, 0x3B8
cmplw r11, r31
beq _tmWeaponLocal
addi r11, r12, 0x3C8
cmplw r11, r31
beq _tmWeaponLocal
_tmWeaponOther:
; another hunter's weapon, marked: its look's number (the entry's id briefly the look's)
lhz r28, 0xE(r31)
andi. r0, r28, 0x8000
beq _tmWeaponDone
andi. r28, r28, 0x7FFF
beq _tmWeaponDone
lhz r27, 2(r31)
sth r28, 2(r31)
lis r3, 0x1031
lwz r3, 18560(r3)
mr r4, r31
bl 0x0215A90C
sth r27, 2(r31)
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
b _tmWeaponDone
_tmWeaponLocal:
; the local hunter: the set's weapon, if it is of the type worn
li r3, 0
bl _tmSetEntry
mr. r28, r3
beq _tmWeaponDone
lbz r0, 0(r28)
cmpw r0, r29
bne _tmWeaponDone
lis r3, 0x1031
lwz r3, 18560(r3)
mr r4, r28
bl 0x0215A90C
mr r4, r29
bl _tmMissing
cmpwi r5, 0
bne _tmWeaponDone
mr r30, r3
_tmWeaponDone:
mr r3, r30
lwz r0, 0x34(r1)
mtlr r0
lmw r27, 0x1C(r1)
addi r1, r1, 0x30
blr

; packProfile's end (out r30; r29..r31 and LR are restored right after): the real gear goes out marked with the set's
; pieces (+0xE = 0x8000 | look id, when not the same piece) and in their colours
_tmPack:
mr r31, r30
li r30, 0
_tmPackLoop:
addi r3, r30, 1
bl _tmSetEntry
cmpwi r3, 0
beq _tmPackNext
lbz r0, 0(r3)
addi r12, r30, 1
cmpw r0, r12
bne _tmPackNext
lis r12, _tmOut@ha
addi r12, r12, _tmOut@l
slwi r11, r30, 2
lwzx r11, r12, r11
add r11, r11, r31
lwz r10, 0(r11)
lwz r9, 0(r3)
xor r10, r10, r9
lis r8, 0xFF00
ori r8, r8, 0xFFFF
and. r10, r10, r8
beq _tmPackDye
lhz r0, 2(r3)
ori r0, r0, 0x8000
sth r0, 0xE(r11)
_tmPackDye:
lwz r0, 4(r3)
stw r0, 4(r11)
_tmPackNext:
addi r30, r30, 1
cmpwi r30, 5
blt _tmPackLoop
li r3, 0
bl _tmSetEntry
mr. r29, r3
beq _tmPackEnd
lbz r0, 0(r29)
lbz r12, 0x20(r31)
cmpw r0, r12
bne _tmPackEnd
lis r3, 0x1031
lwz r3, 18560(r3)
mr r4, r29
bl 0x0215A90C
lbz r4, 0(r29)
bl _tmMissing
cmpwi r5, 0
bne _tmPackEnd
lhz r0, 2(r29)
ori r0, r0, 0x8000
sth r0, 0x2E(r31)
_tmPackEnd:
li r3, 1
b 0x0219B3C4

; r3 = 1 when the local hunter's block A and worn weapon hold its own gear (type, level, id as its equipped copies):
; the status page shows any hunter's gear from there
_tmOwnPage:
mflr r0
stwu r1, -0x10(r1)
stw r0, 0x14(r1)
bl _tmLocal
cmpwi r3, 0
beq _tmOwnNo
lwz r11, 0xE30(r3)
cmpwi r11, 0
beq _tmOwnNo
lis r12, 0x1031
lwz r12, 23632(r12)
cmpwi r12, 0
beq _tmOwnNo
lwz r0, 0x3B8(r11)
lwz r10, 0x60(r12)
cmplw r0, r10
bne _tmOwnNo
addi r11, r11, 0x2E8
addi r12, r12, 0x60
li r10, 5
mtctr r10
_tmOwnLoop:
lwzu r0, 16(r11)
lwzu r10, 16(r12)
cmplw r0, r10
bne _tmOwnNo
bdnz _tmOwnLoop
li r3, 1
b _tmOwnEnd
_tmOwnNo:
li r3, 0
_tmOwnEnd:
lwz r0, 0x14(r1)
mtlr r0
addi r1, r1, 0x10
blr

; the status page's name of a piece (type r4, id r5; the entry in r25) -> r3 = the name; a layered piece: its look's
; name in the look colour (a buffer per slot: weapon, chest .. head; the game keeps the string)
_tmName:
mflr r0
stwu r1, -0x30(r1)
stw r0, 0x34(r1)
stmw r26, 0x18(r1)
mr r31, r4
mr r30, r5
bl 0x0215A5B4
mr. r29, r3
beq _tmNameDone
cmpwi r31, 0
beq _tmNameDone
cmpwi r31, 6
beq _tmNameDone
lbz r0, 0(r25)
cmpw r0, r31
bne _tmNameDone
lhz r0, 2(r25)
cmpw r0, r30
bne _tmNameDone
li r27, 0
cmpwi r31, 6
bgt _tmNameMark
mr r27, r31
_tmNameMark:
; marked (another hunter's look, or yours online): layered unless the mark names the piece itself
lhz r0, 0xE(r25)
andi. r12, r0, 0x8000
beq _tmNameOwn
andi. r26, r0, 0x7FFF
cmpw r26, r30
beq _tmNameDone
b _tmNameLayer
_tmNameOwn:
; unmarked: the page holds your own gear and the set has another piece of this type there
bl _tmOwnPage
cmpwi r3, 0
beq _tmNameDone
mr r3, r27
bl _tmSetEntry
mr. r28, r3
beq _tmNameDone
lbz r0, 0(r28)
cmpw r0, r31
bne _tmNameDone
lhz r26, 2(r28)
cmpw r26, r30
beq _tmNameDone
cmpwi r27, 0
bne _tmNameLayer
lis r3, 0x1031
lwz r3, 18560(r3)
mr r4, r28
bl 0x0215A90C
mr r4, r31
bl _tmMissing
cmpwi r5, 0
bne _tmNameDone
_tmNameLayer:
; the look's name (id r26; 0 = no piece)
lis r28, _tmNoPiece@ha
addi r28, r28, _tmNoPiece@l
cmpwi r26, 0
beq _tmNameLook
mr r4, r31
mr r5, r26
bl 0x0215A5B4
mr. r28, r3
beq _tmNameDone
_tmNameLook:
mr r29, r28
lis r28, _tmNames@ha
addi r28, r28, _tmNames@l
mulli r0, r27, 96
add r28, r28, r0
mr r11, r28
lis r12, _tmColOpen@ha
addi r12, r12, _tmColOpen@l
_tmCopyOpen:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyNameStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
b _tmCopyOpen
_tmCopyNameStart:
mr r12, r29
li r10, 64
mtctr r10
_tmCopyName:
lbz r0, 0(r12)
cmpwi r0, 0
beq _tmCopyCloseStart
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
bdnz _tmCopyName
_tmCopyCloseStart:
lis r12, _tmColClose@ha
addi r12, r12, _tmColClose@l
_tmCopyClose:
lbz r0, 0(r12)
stb r0, 0(r11)
addi r12, r12, 1
addi r11, r11, 1
cmpwi r0, 0
bne _tmCopyClose
mr r29, r28
_tmNameDone:
mr r3, r29
lwz r0, 0x34(r1)
mtlr r0
lmw r26, 0x18(r1)
addi r1, r1, 0x30
blr

_tmColOpen:
.byte "<COL 7FD4FF>"
_tmColClose:
.byte "</COL>"
_tmNoPiece:
.byte "------"
.align 4
; the name buffers: 6 x 96 bytes
_tmNames:
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
.uint 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

0x02874088 = b _tmSetPart
0x0287402C = b _tmArmor
0x02846088 = bl _tmWeapon
0x0209A118 = bl _tmWeapon
0x0219B3C0 = b _tmPack
0x025E9760 = bl _tmName
