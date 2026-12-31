# carplay-en1: entry-carplay's CarPlay core with an EntryNav1 hardware layer.
# SPDX-License-Identifier: GPL-3.0-only
#
#   make            build/arm/en1_carplay (32-bit ARM hard float, glibc <= 2.15 symbols)
#   make check      ELF and glibc symbol versions of the ARM binary
#   make test       host tests of the EntryNav1 HAL helpers (display size parsing, touch scaling)
#
# The core is references/upstream-entry-carplay (unmodified). The EntryEvo HAL files (cp_display_evo.c,
# cp_touch_evo.c) are replaced by en1_display.c and en1_touch.c; cp_knob_evo.c is a copy with the EntryNav1
# vMOST socket path (/run/vmost_sockstream); cp_alsa_evo.c and cp_source_evo.c are the upstream files.

U        := ../references/upstream-entry-carplay
ZIG      ?= python3 -m ziglang
TARGET   ?= arm-linux-gnueabihf.2.15
MCPU     ?= cortex_a9-neon
ARM_CC   := $(ZIG) cc -target $(TARGET) -mcpu=$(MCPU)
ARM_AR   := $(ZIG) ar
HOST_CC  ?= cc

LW       := $(U)/deps/lwip/src
MONO     := $(U)/deps/monocypher/src
TLS      := $(U)/deps/mbedtls-3.6.7
INC      := -Isrc -I$(U)/src -I$(U)/src/lwip_port -I$(LW)/include -I$(MONO) -I$(MONO)/optional -I$(TLS)/include

LWIP_SRC := $(addprefix $(LW)/core/,init.c def.c inet_chksum.c ip.c mem.c memp.c netif.c pbuf.c sys.c tcp.c \
            tcp_in.c tcp_out.c timeouts.c udp.c) \
            $(addprefix $(LW)/core/ipv6/,ethip6.c icmp6.c inet6.c ip6.c ip6_addr.c ip6_frag.c mld6.c nd6.c) \
            $(addprefix $(LW)/api/,api_lib.c api_msg.c err.c netbuf.c sockets.c tcpip.c) $(LW)/netif/ethernet.c
CRYPTO   := $(MONO)/monocypher.c $(MONO)/optional/monocypher-ed25519.c
CORE     := $(addprefix $(U)/src/,entry_carplay.c cp_util.c cp_acp.c cp_usb_linux.c cp_lockdown.c cp_iap2.c cp_ncm.c \
            cp_net_lwip.c cp_bplist.c cp_crypto.c cp_airplay.c cp_screen.c cp_audio.c cp_mic.c cp_input.c cp_ui.c \
            cp_resample.c cp_panel.c cp_alsa_evo.c cp_source_evo.c lwip_port/sys_arch.c)
HAL      := src/en1_display.c src/en1_touch.c src/cp_knob_evo.c
TLS_LIBS := build/arm/libmbedtls.a build/arm/libmbedx509.a build/arm/libmbedcrypto.a
HOST_TLS := $(U)/build/host/tls/library
CFLAGS   := -Wall -Wextra -std=gnu99 -D_GNU_SOURCE

.PHONY: all test check clean
all: build/arm/en1_carplay

build/arm/en1_carplay: $(CORE) $(HAL) $(LWIP_SRC) $(CRYPTO) $(TLS_LIBS) | build/arm
	$(ARM_CC) -O2 $(CFLAGS) $(INC) $(CORE) $(HAL) $(LWIP_SRC) $(CRYPTO) $(TLS_LIBS) -ldl -lm -pthread -o $@
	$(ARM_CC) -O2 $(CFLAGS) $(INC) $(CORE) $(HAL) $(LWIP_SRC) $(CRYPTO) $(TLS_LIBS) -ldl -lm -pthread -o $@.debug

build/arm:
	mkdir -p build/arm

$(TLS_LIBS): | build/arm
	$(MAKE) -C $(U) ARM_CC="$(ARM_CC)" ARM_AR="$(ARM_AR)" build/arm/tls.stamp
	cp $(U)/build/arm/libmbedtls.a $(U)/build/arm/libmbedx509.a $(U)/build/arm/libmbedcrypto.a build/arm/

check: build/arm/en1_carplay
	file build/arm/en1_carplay
	python3 -I $(U)/tools/check_elf.py build/arm/en1_carplay

test:
	mkdir -p build/host
	$(HOST_CC) -O1 -g $(CFLAGS) -Isrc -I$(U)/src tests/test_en1_hal.c src/en1_display.c src/en1_touch.c -pthread -o build/host/test_en1_hal
	./build/host/test_en1_hal

clean:
	rm -rf build
