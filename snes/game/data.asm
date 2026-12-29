.include "hdr.asm"

; Dados gerados por tools/ddport (fora do Git). Cada .incbin fica em sua propria secao (um banco LoROM).
.section ".rodata_c1" superfree
street_fixed:
.incbin "gfx/street_fixed.bin"
street_pal:
.incbin "gfx/street_pal.bin"
street_objpal:
.incbin "gfx/street_objpal.bin"
street_streamidx:
.incbin "gfx/street_streamidx.bin"
.ends

.section ".rodata_c3" superfree
street_map:
.incbin "gfx/street_map.bin"
.ends

.include "gfx/street_streams.asm"

.section ".rodata_c4" superfree
actors_obj:
.incbin "gfx/actors_obj.bin"
.ends

.section ".rodata_c5" superfree
hud_chars:
.incbin "gfx/hud_chars.bin"
hud_pal:
.incbin "gfx/hud_pal.bin"
.ends
