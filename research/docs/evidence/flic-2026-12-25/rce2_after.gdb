set pagination off
set confirm off
set architecture arm
target remote :1234
hbreak *0x3f9f1f98
continue
printf "SYSTEM r0=%#x lr=%#x\n", $r0,$lr
x/6wx 0x3f823a68
x/6wx 0x3f823ac8
hbreak *0x3f81a03c
delete 1
continue
printf "AFTER_MEMCPY pc=%#x r0=%#x\n", $pc,$r0
continue
printf "NEXT pc=%#x\n", $pc
quit
