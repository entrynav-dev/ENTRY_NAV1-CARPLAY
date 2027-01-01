set pagination off
set confirm off
set architecture arm
target remote :1234
hbreak *0x3f818ea0
continue
printf "WRITE1 pc=%#x r0=%#x r2=%#x r3=%#x\n", $pc,$r0,$r2,$r3
hbreak *0x3f818734
delete 1
continue
printf "AFTER pc=%#x r0=%#x\n", $pc,$r0
continue
printf "CRASH pc=%#x r0=%#x r3=%#x lr=%#x\n", $pc,$r0,$r3,$lr
x/4i $pc-8
quit
