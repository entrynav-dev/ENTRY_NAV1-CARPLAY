===== FUNCTION @ 000bd6c0 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnNewPlayState(AP::PlayState, AP::PlayState) */

void __thiscall
CSimAuxiliaryInput::MMOnNewPlayState(CSimAuxiliaryInput *this,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  if (fbPrettyFunction == '\0') {
    uVar1 = AP::enumToString(param_2);
    uVar2 = AP::enumToString(param_3);
    implFBLog(0,4,"MMOnNewPlayState",0x368,&DAT_00161158,"oldState  = %s, newState = %s",uVar1,uVar2
             );
  }
  else {
    uVar1 = AP::enumToString(param_2);
    uVar2 = AP::enumToString(param_3);
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnNewPlayState(AP::PlayState, AP::PlayState)",0x368,
              &DAT_00161158,"oldState  = %s, newState = %s",uVar1,uVar2);
  }
  MMOnNewStatus(this,param_3);
  return;
}

 (GhidraScript)  
