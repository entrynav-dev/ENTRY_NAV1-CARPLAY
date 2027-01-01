===== FUNCTION @ 000bd7b4 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnNewStatus(MMStatus) */

void __thiscall CSimAuxiliaryInput::MMOnNewStatus(CSimAuxiliaryInput *this,int param_2)

{
  bool bVar1;
  undefined4 uVar2;
  ulong uVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  int *piVar7;
  uint uVar8;
  int local_30;
  int local_18;
  undefined4 local_14;
  
  if (fbPrettyFunction == '\0') {
    uVar2 = ::enumToString(param_2);
    implFBLog(0,4,"MMOnNewStatus",0x370,&DAT_00161158,"status = %s",uVar2);
  }
  else {
    uVar2 = ::enumToString(param_2);
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnNewStatus(MMStatus)",0x370,&DAT_00161158,
              "status = %s",uVar2);
  }
  uVar3 = CPlaylist::getEntry(*(int *)(this + 0x1c30));
  iVar4 = CPlaylist::size();
  if ((iVar4 == 0) || (uVar3 == 0)) {
    bVar1 = true;
  }
  else {
    bVar1 = false;
  }
  local_30 = param_2;
  if (bVar1) {
    local_30 = 2;
  }
  switch(local_30) {
  case 2:
    local_14 = 1;
    local_18 = 1;
    break;
  case 3:
    local_14 = 0;
    local_18 = 0;
    iVar4 = (**(code **)(*gMediaPlayer + 0x6c))(gMediaPlayer);
    iVar5 = (**(code **)(*gMediaPlayer + 0x70))(gMediaPlayer);
    onVideoParamsChanged(this,iVar4,iVar5);
    CSvcFunctionStub::setModified((bool)((char)this + 'T'));
    CStbAuxiliaryInput::CCurrentAudioStreamInfoForEQ::status
              ((CCurrentAudioStreamInfoForEQ *)(this + 0xa54),1,0xffff);
    CStbAuxiliaryInput::CMediaEventAuxIn::setMediaEventAuxIn((CMediaEventAuxIn *)(this + 0x66c),0);
    CStbAuxiliaryInput::CMediaEventAuxIn::status((CMediaEventAuxIn *)(this + 0x66c),1,0xffff);
    *(undefined4 *)(this + 0x1c3c) = 0;
    break;
  case 4:
    local_14 = 7;
    local_18 = 5;
    break;
  case 5:
    local_14 = 8;
    local_18 = 6;
    this[0x1bb1] = (CSimAuxiliaryInput)0x0;
    break;
  case 6:
    local_14 = 2;
    local_18 = 2;
    break;
  case 7:
    local_14 = 4;
    local_18 = 1;
    *(int *)(this + 0x1c3c) = *(int *)(this + 0x1c3c) + 1;
    iVar4 = (**(code **)(*gMediaPlayer + 0xc))(gMediaPlayer);
    if ((iVar4 == 3) && (iVar4 = (**(code **)(*gMediaPlayer + 0x10))(gMediaPlayer), iVar4 == 0)) {
      bVar1 = true;
    }
    else {
      bVar1 = false;
    }
    if (bVar1) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,2,"MMOnNewStatus",0x3a4,&DAT_00161158,"Could not decode media source");
      }
      else {
        implFBLog(0,2,"void CSimAuxiliaryInput::MMOnNewStatus(MMStatus)",0x3a4,&DAT_00161158,
                  "Could not decode media source");
      }
      CStbAuxiliaryInput::CMediaEventAuxIn::setMediaEventAuxIn((CMediaEventAuxIn *)(this + 0x66c),1)
      ;
      CStbAuxiliaryInput::CMediaEventAuxIn::status((CMediaEventAuxIn *)(this + 0x66c),1,0xffff);
    }
    else {
      iVar4 = (**(code **)(*gMediaPlayer + 0xc))(gMediaPlayer);
      if (iVar4 == 4) {
        this[0x1c40] = (CSimAuxiliaryInput)0x1;
        if (fbPrettyFunction == '\0') {
          implFBLog(0,2,"MMOnNewStatus",0x3a9,&DAT_00161158,"Unrecoverable error occurred");
        }
        else {
          implFBLog(0,2,"void CSimAuxiliaryInput::MMOnNewStatus(MMStatus)",0x3a9,&DAT_00161158,
                    "Unrecoverable error occurred");
        }
        CStbAuxiliaryInput::CMediaEventAuxIn::setMediaEventAuxIn
                  ((CMediaEventAuxIn *)(this + 0x66c),1);
        CStbAuxiliaryInput::CMediaEventAuxIn::status((CMediaEventAuxIn *)(this + 0x66c),1,0xffff);
      }
      else {
        CStbAuxiliaryInput::CMediaEventAuxIn::setMediaEventAuxIn
                  ((CMediaEventAuxIn *)(this + 0x66c),10);
        CStbAuxiliaryInput::CMediaEventAuxIn::status((CMediaEventAuxIn *)(this + 0x66c),1,0xffff);
      }
    }
    break;
  default:
    local_14 = 4;
    local_18 = 1;
  }
  CStbAuxiliaryInput::CDeckStatusAuxIn::setDeckStatusAuxIn
            ((CDeckStatusAuxIn *)(this + 0x604),local_14);
  CStbAuxiliaryInput::CDeckStatusAuxIn::status((CDeckStatusAuxIn *)(this + 0x604),1,0xffff);
  CStbAuxiliaryInput::CAuxIn_PlayerStatus::setAuxIn_PlayerStatus
            ((CAuxIn_PlayerStatus *)(this + 0x12c0),local_18);
  if ((this[0x1bb1] != (CSimAuxiliaryInput)0x1) || (local_18 == 6)) {
    CSvcFunctionStub::setModified((bool)((char)this + -0x40));
    CStbAuxiliaryInput::CAuxIn_PlayerStatus::status((CAuxIn_PlayerStatus *)(this + 0x12c0),1,0xffff)
    ;
  }
  if ((local_30 == 7) &&
     (uVar8 = *(uint *)(this + 0x1c3c), uVar6 = CPlaylist::size(), uVar8 < uVar6)) {
    bVar1 = true;
  }
  else {
    bVar1 = false;
  }
  if (bVar1) {
    saveLumPlaystate(this);
    (**(code **)(*(int *)this + 0x78))(this,1);
    return;
  }
  uVar6 = (**(code **)(*gMediaPlayer + 0x54))(gMediaPlayer);
  uVar8 = (**(code **)(*gMediaPlayer + 0x58))(gMediaPlayer);
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnNewStatus",0x3d3,&DAT_00161158,"set track time: %u/%u",uVar6,uVar8);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::MMOnNewStatus(MMStatus)",0x3d3,&DAT_00161158,
              "set track time: %u/%u",uVar6,uVar8);
  }
  CStbAuxiliaryInput::CAuxIn_TrackTime::setCurrentTrackTime
            ((CAuxIn_TrackTime *)(this + 0x1288),uVar6);
  CStbAuxiliaryInput::CAuxIn_TrackTime::setTotalTrackTime((CAuxIn_TrackTime *)(this + 0x1288),uVar8)
  ;
  if (this[0x1bb1] != (CSimAuxiliaryInput)0x1) {
    CStbAuxiliaryInput::CAuxIn_TrackTime::statusPosX((CAuxIn_TrackTime *)(this + 0x1288),0,1,0xffff)
    ;
  }
  if (local_30 == 3) {
    piVar7 = (int *)usbDevice();
    iVar4 = (**(code **)(*piVar7 + 8))(piVar7);
    if (iVar4 != 1) {
      bVar1 = true;
      goto LAB_000bdfdc;
    }
  }
  bVar1 = false;
LAB_000bdfdc:
  if (bVar1) {
    if (uVar3 == 0) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,3,"MMOnNewStatus",1000,&DAT_00161158,"current track is NULL");
      }
      else {
        implFBLog(0,3,"void CSimAuxiliaryInput::MMOnNewStatus(MMStatus)",1000,&DAT_00161158,
                  "current track is NULL");
      }
    }
    else {
      (**(code **)(*gMediaPlayer + 0x58))(gMediaPlayer);
      CTrackInfo::setPlayTime(uVar3);
    }
  }
  return;
}

 (GhidraScript)  
