===== FUNCTION @ 000bebfc ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnTrackRewinded() */

void __thiscall CSimAuxiliaryInput::MMOnTrackRewinded(CSimAuxiliaryInput *this)

{
  bool bVar1;
  int iVar2;
  CTrackInfo *pCVar3;
  CTrackInfo *pCVar4;
  CTrackInfo *pCVar5;
  int iVar6;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnTrackRewinded",0x45e,&DAT_00161158);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnTrackRewinded()",0x45e,&DAT_00161158);
  }
  trySetAutomaticBookmark(this,true);
  iVar2 = CStbAuxiliaryInput::CAuxIn_PlayerStatus::getAuxIn_PlayerStatus
                    ((CAuxIn_PlayerStatus *)(this + 0x12c0));
  if ((iVar2 == 6) || (this[0x1bb1] == (CSimAuxiliaryInput)0x1)) {
    bVar1 = false;
  }
  else {
    bVar1 = true;
  }
  if (bVar1) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,4,"MMOnTrackRewinded",0x46e,&DAT_00161158,
                "Search was cancelled meanwhile, playing the same track");
    }
    else {
      implFBLog(0,4,"void CSimAuxiliaryInput::MMOnTrackRewinded()",0x46e,&DAT_00161158,
                "Search was cancelled meanwhile, playing the same track");
    }
    playTrack(this,*(int *)(this + 0x1c34),false);
  }
  else {
    iVar2 = CPlaylist::getPrevEntry(*(int *)(this + 0x1c30));
    pCVar3 = (CTrackInfo *)CPlaylist::getEntry(*(int *)(this + 0x1c30));
    iVar6 = *(int *)(this + 0x1c30);
    CPlaylist::getPrevEntry(*(int *)(this + 0x1c30));
    pCVar4 = (CTrackInfo *)CPlaylist::getEntry(iVar6);
    iVar6 = *(int *)(this + 0x1c30);
    CPlaylist::getNextEntry(*(int *)(this + 0x1c30),SUB41(iVar2,0));
    pCVar5 = (CTrackInfo *)CPlaylist::getEntry(iVar6);
    reportNewTrackInfo(this,pCVar3,pCVar4,pCVar5);
    playTrack(this,iVar2,true);
    (**(code **)(*(int *)this + 0x5c))(this,8);
    this[0x1bb1] = (CSimAuxiliaryInput)0x1;
  }
  return;
}

 (GhidraScript)  
