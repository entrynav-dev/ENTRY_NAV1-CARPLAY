/* carplay-en1: EntryNav1 hardware layer, helpers that can be tested on the host.
 * SPDX-License-Identifier: GPL-3.0-only */
#ifndef EN1_HAL_H
#define EN1_HAL_H

/* Parse a framebuffer size text: "1280,480" (virtual_size) or "U:1280x480p-0" (modes).
 * 0 with w and h set on success, -1 otherwise. */
int en1_parse_screen_size(const char* text, unsigned* w, unsigned* h);

/* Scale a raw touch coordinate (min..max) to 0..screen-1. */
int en1_scale_axis(int value, int min, int max, int screen);

#endif
