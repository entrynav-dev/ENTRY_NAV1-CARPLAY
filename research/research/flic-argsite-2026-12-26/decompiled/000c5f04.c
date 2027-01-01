===== FUNCTION @ 000c5f04 ===== (GhidraScript)  

/* CSimAuxiliaryInput::restoreLumPlaystate() */

uint __thiscall CSimAuxiliaryInput::restoreLumPlaystate(CSimAuxiliaryInput *this)

{
  bool bVar1;
  uint uVar2;
  CLastUserModeData *pCVar3;
  uint uVar4;
  int iVar5;
  int *piVar6;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"restoreLumPlaystate",0x85a,&DAT_00161158,
              "m_currentTrack = %d, m_pendingTrackInformationPosition = %d",
              *(undefined4 *)(this + 0x1c34),*(undefined4 *)(this + 0x1c2c));
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::restoreLumPlaystate()",0x85a,&DAT_00161158,
              "m_currentTrack = %d, m_pendingTrackInformationPosition = %d",
              *(undefined4 *)(this + 0x1c34),*(undefined4 *)(this + 0x1c2c));
  }
  uVar2 = CDeviceManager::hasDevice(gDeviceManager);
  if (((uVar2 ^ 1) & 0xff) == 0) {
    if (*(int *)(this + 0x1c34) == -1) {
      uVar2 = (**(code **)(*(int *)this + 0x6c))(this,1);
    }
    else {
      if (*(int *)(this + 0x1ba0) != -1) {
        pCVar3 = (CLastUserModeData *)
                 std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                           ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                            (this + 0x1ba4),*(uint *)(this + 0x1ba0));
        uVar2 = CLastUserModeData::getCurrentTrackTime(pCVar3);
        pCVar3 = (CLastUserModeData *)
                 std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                           ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                            (this + 0x1ba4),*(uint *)(this + 0x1ba0));
        uVar4 = CLastUserModeData::getCurrentTrackTotalTime(pCVar3);
        if (fbPrettyFunction == '\0') {
          implFBLog(0,4,"restoreLumPlaystate",0x86a,&DAT_00161158,
                    "current track saved time: %d / %d",uVar2,uVar4);
        }
        else {
          implFBLog(0,4,"void CSimAuxiliaryInput::restoreLumPlaystate()",0x86a,&DAT_00161158,
                    "current track saved time: %d / %d",uVar2,uVar4);
        }
        CStbAuxiliaryInput::CAuxIn_TrackTime::setCurrentTrackTime
                  ((CAuxIn_TrackTime *)(this + 0x1288),uVar2);
        CStbAuxiliaryInput::CAuxIn_TrackTime::setTotalTrackTime
                  ((CAuxIn_TrackTime *)(this + 0x1288),uVar4);
        CStbAuxiliaryInput::CAuxIn_TrackTime::statusPosX
                  ((CAuxIn_TrackTime *)(this + 0x1288),0,1,0xffff);
        iVar5 = CPlaylist::size();
        if ((iVar5 == 0) || (uVar2 = CPlaylist::size(), uVar2 <= *(uint *)(this + 0x1c34))) {
          bVar1 = false;
        }
        else {
          bVar1 = true;
        }
        if (!bVar1) {
          if (fbPrettyFunction == '\0') {
            uVar2 = implFBLog(0,3,"restoreLumPlaystate",0x879,&DAT_00161158,
                              "no valid current playlist, setAudioListFilter in progress");
            return uVar2;
          }
          uVar2 = implFBLog(0,3,"void CSimAuxiliaryInput::restoreLumPlaystate()",0x879,&DAT_00161158
                            ,"no valid current playlist, setAudioListFilter in progress");
          return uVar2;
        }
        uVar2 = CPlaylist::getEntry(*(int *)(this + 0x1c30));
        CTrackInfo::setBookmark(uVar2);
      }
      iVar5 = *(int *)(this + 0x1c34);
      *(undefined4 *)(this + 0x1c34) = 0xffffffff;
      (**(code **)(*(int *)this + 0x6c))(this,iVar5 + 1);
      piVar6 = (int *)usbDevice();
      uVar2 = (**(code **)(*piVar6 + 8))(piVar6);
      if (uVar2 == 1) {
        uVar2 = (**(code **)(**(int **)(this + 0x1c44) + 0xa8))(*(undefined4 *)(this + 0x1c44));
      }
    }
  }
  return uVar2;
}

 (GhidraScript)  
