set pagination off
set confirm off
set architecture arm
target remote :1234
hbreak *0x3f9f1f98
continue
printf "SYSTEM pc=%#x r0=%#x lr=%#x\n", $pc,$r0,$lr
x/s $r0
x/4wx 0x3f823ac8
quit
