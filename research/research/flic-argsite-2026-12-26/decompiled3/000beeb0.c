===== FUNCTION @ 000beeb0 ===== (GhidraScript)  

undefined4 FUN_000beeb0(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined4 uVar2;
  int unaff_r11;
  
  implFBLog(param_1,param_2,"void CSimAuxiliaryInput::MMOnTrackChanged(int)",0x487);
  iVar1 = CPlaylist::size();
  if (iVar1 == 0) {
    uVar2 = 0;
  }
  else {
    *(undefined4 *)(*(int *)(unaff_r11 + -8) + 0x1c34) = *(undefined4 *)(unaff_r11 + -0xc);
    CSimAuxiliaryInput::onCurrentTrackChanged
              (*(CSimAuxiliaryInput **)(unaff_r11 + -8),*(int *)(*(int *)(unaff_r11 + -8) + 0x1c34))
    ;
    iVar1 = CPlaylist::size();
    uVar2 = CSimAuxiliaryInput::onTotalTracksChanged(*(CSimAuxiliaryInput **)(unaff_r11 + -8),iVar1)
    ;
  }
  return uVar2;
}

 (GhidraScript)  
