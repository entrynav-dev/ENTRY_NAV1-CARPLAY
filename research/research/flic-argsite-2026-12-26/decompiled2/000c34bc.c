===== FUNCTION @ 000c34bc ===== (GhidraScript)  

/* CSimAuxiliaryInput::saveLumPlaystate() */

uint __thiscall CSimAuxiliaryInput::saveLumPlaystate(CSimAuxiliaryInput *this)

{
  uint uVar1;
  int *piVar2;
  int iVar3;
  CAbstractDevice *pCVar4;
  undefined4 uVar5;
  CLastUserModeData *pCVar6;
  string *psVar7;
  string asStack_34 [4];
  string asStack_30 [4];
  int local_2c;
  int local_28;
  int local_24;
  int local_20;
  uint local_1c;
  int local_18;
  int local_14;
  
  uVar1 = CDeviceManager::hasDevice(gDeviceManager);
  if (((uVar1 ^ 1) & 0xff) == 0) {
    piVar2 = (int *)usbDevice();
    iVar3 = (**(code **)(*piVar2 + 8))(piVar2);
    if (iVar3 == 9) {
      uVar1 = 9;
    }
    else {
      if (fbPrettyFunction == '\0') {
        pCVar4 = (CAbstractDevice *)usbDevice();
        CAbstractDevice::id(pCVar4);
        uVar5 = std::string::c_str();
        implFBLog(0,4,"saveLumPlaystate",0x71a,&DAT_00161158,
                  "saving LUM playstate for device %s in data set %d",uVar5,
                  *(undefined4 *)(this + 0x1ba0));
      }
      else {
        pCVar4 = (CAbstractDevice *)usbDevice();
        CAbstractDevice::id(pCVar4);
        uVar5 = std::string::c_str();
        implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaystate()",0x71a,&DAT_00161158,
                  "saving LUM playstate for device %s in data set %d",uVar5,
                  *(undefined4 *)(this + 0x1ba0));
      }
      piVar2 = (int *)usbDevice();
      iVar3 = (**(code **)(*piVar2 + 8))(piVar2);
      if (iVar3 == 1) {
        uVar1 = 1;
      }
      else {
        local_20 = CPlaylist::getEntry(*(int *)(this + 0x1c30));
        if (local_20 == 0) {
          uVar1 = 0;
        }
        else {
          local_14 = (**(code **)(*gMediaPlayer + 0x54))(gMediaPlayer);
          if (local_14 == -1) {
            local_14 = 0;
          }
          iVar3 = (**(code **)(*gMediaPlayer + 0x58))(gMediaPlayer);
          local_24 = iVar3;
          if (((*(int *)(this + 0x1c3c) < 1) || (*(int *)(this + 0x1ba0) == -1)) || (local_14 != 0))
          {
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"saveLumPlaystate",0x735,&DAT_00161158,
                        "current track saved time: %d / %d",local_14,iVar3);
            }
            else {
              implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaystate()",0x735,&DAT_00161158,
                        "current track saved time: %d / %d",local_14,iVar3);
            }
            trySetAutomaticBookmark(this,false);
            if (fbPrettyFunction == '\0') {
              uVar5 = CTrackInfo::getBookmark();
              implFBLog(0,4,"saveLumPlaystate",0x738,&DAT_00161158,"saved bookmark - %u ms",uVar5,
                        iVar3);
            }
            else {
              uVar5 = CTrackInfo::getBookmark();
              implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaystate()",0x738,&DAT_00161158,
                        "saved bookmark - %u ms",uVar5,iVar3);
            }
            if (*(int *)(this + 0x1ba0) == -1) {
              local_18 = -1;
              for (local_1c = 0; (int)local_1c < 4; local_1c = local_1c + 1) {
                pCVar6 = (CLastUserModeData *)
                         std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::
                         operator[]((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                    (this + 0x1ba4),local_1c);
                local_28 = CLastUserModeData::getTimeStamp(pCVar6);
                if ((local_18 < 0) || (local_28 < local_18)) {
                  *(uint *)(this + 0x1ba0) = local_1c;
                  local_18 = local_28;
                }
              }
            }
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            pCVar4 = (CAbstractDevice *)usbDevice();
            psVar7 = (string *)CAbstractDevice::id(pCVar4);
            std::string::string(asStack_34,psVar7);
            CLastUserModeData::setDeviceID(pCVar6,asStack_34);
            std::string::~string(asStack_34);
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            piVar2 = (int *)usbDevice();
            iVar3 = (**(code **)(*piVar2 + 8))(piVar2);
            CLastUserModeData::setDeviceType(pCVar6,iVar3);
            local_2c = time((time_t *)0x0);
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            CLastUserModeData::setTimeStamp(pCVar6,local_2c);
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            psVar7 = (string *)CTrackInfo::getObjectID();
            std::string::string(asStack_30,psVar7);
            CLastUserModeData::setCurrentTrackID(pCVar6,asStack_30);
            std::string::~string(asStack_30);
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            CLastUserModeData::setCurrentTrackTime(pCVar6,local_14);
            pCVar6 = (CLastUserModeData *)
                     std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                               ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                (this + 0x1ba4),*(uint *)(this + 0x1ba0));
            uVar1 = CLastUserModeData::setCurrentTrackTotalTime(pCVar6,local_24);
          }
          else if (fbPrettyFunction == '\0') {
            uVar1 = implFBLog(0,4,"saveLumPlaystate",0x731,&DAT_00161158,
                              "quit saving LUM data. Keep the last stable state.");
          }
          else {
            uVar1 = implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaystate()",0x731,&DAT_00161158,
                              "quit saving LUM data. Keep the last stable state.");
          }
        }
      }
    }
  }
  return uVar1;
}

 (GhidraScript)  
