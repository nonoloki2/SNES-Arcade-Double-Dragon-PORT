ifeq ($(strip $(PVSNESLIB_HOME)),)
$(error "Please create an environment variable PVSNESLIB_HOME by following this guide: https://github.com/alekmaul/pvsneslib/wiki/Installation")
endif

# efeitos sonoros (SPC700): modulo .it gerado por tools/ddport/build_sfx.py
AUDIOFILES := res/sfx.it
export SOUNDBANK := res/soundbank

# ROMNAME and variables are  used in snes_rules file
export ROMNAME := ddragon
export ROMTITLE := DOUBLE DRAGON SNES

include ${PVSNESLIB_HOME}/devkitsnes/snes_rules

#---------------------------------------------------------------------------------
# Force the build to go through a wrapper. Instead of running 'make' directly, we define a custom rule
.PHONY: all cleanLogs

all: buildWithSummary
SMCONVFLAGS := -s -o $(SOUNDBANK) -V -b 5
musics: $(SOUNDBANK).obj
buildActual: musics $(OBJS) $(ROMNAME).sfc
	
clean: cleanBuildRes cleanRom cleanGfx cleanLogs

