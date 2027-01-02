# Build helper

`lzma1_noeos.c` encodes a file as a raw LZMA1 stream with a known uncompressed
size and no end-of-payload marker. The EVFS SWFL builder needs it because
Python's `lzma` module always writes an EOPM.

```sh
cc -O2 -o tools/lzma1_noeos tools/lzma1_noeos.c -llzma
```

On macOS install `xz` (or `liblzma`) first; on Debian/Ubuntu install
`liblzma-dev`. The compiled binary is ignored by git.
