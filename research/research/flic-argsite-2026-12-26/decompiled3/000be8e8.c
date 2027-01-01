===== FUNCTION @ 000be8e8 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnFinishedPlayingTrack() */

void __thiscall CSimAuxiliaryInput::MMOnFinishedPlayingTrack(CSimAuxiliaryInput *this)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  CTrackInfo *pCVar4;
  CTrackInfo *pCVar5;
  CTrackInfo *pCVar6;
  int local_1c;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnFinishedPlayingTrack",0x438,&DAT_00161158);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnFinishedPlayingTrack()",0x438,&DAT_00161158);
  }
  iVar2 = CPlaylist::size();
  if (iVar2 == 0) {
    (**(code **)(*gMediaPlayer + 0x24))(gMediaPlayer);
    CStbAuxiliaryInput::CDeckStatusAuxIn::setDeckStatusAuxIn((CDeckStatusAuxIn *)(this + 0x604),1);
    CStbAuxiliaryInput::CDeckStatusAuxIn::status((CDeckStatusAuxIn *)(this + 0x604),1,0xffff);
    CStbAuxiliaryInput::CAuxIn_PlayerStatus::setAuxIn_PlayerStatus
              ((CAuxIn_PlayerStatus *)(this + 0x12c0),1);
    CStbAuxiliaryInput::CAuxIn_PlayerStatus::status((CAuxIn_PlayerStatus *)(this + 0x12c0),1,0xffff)
    ;
  }
  else {
    trySetAutomaticBookmark(this,true);
    piVar3 = (int *)usbDevice();
    iVar2 = (**(code **)(*piVar3 + 8))(piVar3);
    if ((iVar2 == 2) && (iVar2 = CPlaylist::isLUMplaylist(), iVar2 != 0)) {
      bVar1 = true;
    }
    else {
      bVar1 = false;
    }
    if (bVar1) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,4,"MMOnFinishedPlayingTrack",0x44a,&DAT_00161158,"Is a Lum Playlist");
      }
      else {
        implFBLog(0,4,"void CSimAuxiliaryInput::MMOnFinishedPlayingTrack()",0x44a,&DAT_00161158,
                  "Is a Lum Playlist");
      }
      local_1c = nextValidTrack(this);
    }
    else {
      local_1c = CPlaylist::getNextEntry
                           (*(int *)(this + 0x1c30),SUB41(*(undefined4 *)(this + 0x1c34),0));
    }
    pCVar4 = (CTrackInfo *)CPlaylist::getEntry(*(int *)(this + 0x1c30));
    iVar2 = *(int *)(this + 0x1c30);
    CPlaylist::getPrevEntry(*(int *)(this + 0x1c30));
    pCVar5 = (CTrackInfo *)CPlaylist::getEntry(iVar2);
    iVar2 = *(int *)(this + 0x1c30);
    CPlaylist::getNextEntry(*(int *)(this + 0x1c30),SUB41(local_1c,0));
    pCVar6 = (CTrackInfo *)CPlaylist::getEntry(iVar2);
    reportNewTrackInfo(this,pCVar4,pCVar5,pCVar6);
    playTrack(this,local_1c,false);
  }
  return;
}

 (GhidraScript)  
