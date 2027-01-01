===== FUNCTION @ 000bee74 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnTrackChanged(int) */

undefined4 __thiscall CSimAuxiliaryInput::MMOnTrackChanged(CSimAuxiliaryInput *this,int param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnTrackChanged",0x487,&DAT_00161158);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnTrackChanged(int)",0x487,&DAT_00161158);
  }
  iVar1 = CPlaylist::size();
  if (iVar1 == 0) {
    uVar2 = 0;
  }
  else {
    *(int *)(this + 0x1c34) = param_1;
    onCurrentTrackChanged(this,*(int *)(this + 0x1c34));
    iVar1 = CPlaylist::size();
    uVar2 = onTotalTracksChanged(this,iVar1);
  }
  return uVar2;
}

 (GhidraScript)  
