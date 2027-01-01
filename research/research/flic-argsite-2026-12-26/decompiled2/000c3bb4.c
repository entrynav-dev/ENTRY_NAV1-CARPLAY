===== FUNCTION @ 000c3bb4 ===== (GhidraScript)  

/* CSimAuxiliaryInput::saveLumPlaylist() */

uint __thiscall CSimAuxiliaryInput::saveLumPlaylist(CSimAuxiliaryInput *this)

{
  ushort uVar1;
  uint uVar2;
  int *piVar3;
  int iVar4;
  CAbstractDevice *pCVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  CLastUserModeData *pCVar8;
  string *psVar9;
  uchar *puVar10;
  code *pcVar11;
  CBufferStream aCStack_94 [24];
  CBufferStream aCStack_7c [24];
  string asStack_64 [4];
  CBufferStream aCStack_60 [24];
  CBufferStream aCStack_48 [24];
  int local_30;
  int local_2c;
  int local_28;
  undefined4 local_24;
  uint local_20;
  int local_1c;
  
  uVar2 = CDeviceManager::hasDevice(gDeviceManager);
  if (((uVar2 ^ 1) & 0xff) == 0) {
    piVar3 = (int *)usbDevice();
    iVar4 = (**(code **)(*piVar3 + 8))(piVar3);
    if (iVar4 == 9) {
      uVar2 = 9;
    }
    else {
      if (fbPrettyFunction == '\0') {
        pCVar5 = (CAbstractDevice *)usbDevice();
        CAbstractDevice::id(pCVar5);
        uVar6 = std::string::c_str();
        implFBLog(0,4,"saveLumPlaylist",0x75f,&DAT_00161158,"saving LUM data for device : %s",uVar6)
        ;
      }
      else {
        pCVar5 = (CAbstractDevice *)usbDevice();
        CAbstractDevice::id(pCVar5);
        uVar6 = std::string::c_str();
        implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaylist()",0x75f,&DAT_00161158,
                  "saving LUM data for device : %s",uVar6);
      }
      piVar3 = (int *)usbDevice();
      iVar4 = (**(code **)(*piVar3 + 8))(piVar3);
      if (iVar4 == 1) {
        pCVar5 = (CAbstractDevice *)usbDevice();
        local_24 = CAbstractDevice::handle(pCVar5);
        iVar4 = CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilterType
                          ((CAuxIn_CurrentAudioListFilter *)(this + 0x1844));
        piVar3 = gApplePlugin;
        if (iVar4 == 0) {
          pcVar11 = *(code **)(*gApplePlugin + 0x10);
          CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilter();
          uVar6 = CBufferStream::getBuffer(aCStack_94);
          CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilter();
          uVar7 = CBufferStream::getLength(aCStack_7c);
          (*pcVar11)(piVar3,local_24,uVar6,uVar7);
          CSvcStream::~CSvcStream((CSvcStream *)aCStack_7c);
          uVar2 = CSvcStream::~CSvcStream((CSvcStream *)aCStack_94);
        }
        else {
          uVar2 = (**(code **)(*gApplePlugin + 0x10))(gApplePlugin,local_24,0,0);
        }
      }
      else {
        local_28 = CPlaylist::getEntry(*(int *)(this + 0x1c30));
        if (local_28 == 0) {
          uVar2 = 0;
        }
        else {
          if (fbPrettyFunction == '\0') {
            implFBLog(0,4,"saveLumPlaylist",0x776,&DAT_00161158,"dataSet : %d",
                      *(undefined4 *)(this + 0x1ba0));
          }
          else {
            implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaylist()",0x776,&DAT_00161158,
                      "dataSet : %d",*(undefined4 *)(this + 0x1ba0));
          }
          if (*(int *)(this + 0x1ba0) == -1) {
            local_1c = -1;
            for (local_20 = 0; (int)local_20 < 4; local_20 = local_20 + 1) {
              pCVar8 = (CLastUserModeData *)
                       std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                                 ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                                  (this + 0x1ba4),local_20);
              local_2c = CLastUserModeData::getTimeStamp(pCVar8);
              if ((local_1c < 0) || (local_2c < local_1c)) {
                *(uint *)(this + 0x1ba0) = local_20;
                local_1c = local_2c;
              }
            }
          }
          if (fbPrettyFunction == '\0') {
            uVar6 = enumToString(*(undefined4 *)(this + 0x1c0c));
            uVar7 = enumToString(*(undefined4 *)(this + 0x1c10));
            implFBLog(0,4,"saveLumPlaylist",0x786,&DAT_00161158,
                      "m_currentBrowsingCategory : %s, m_currentPlaylistCategory : %s",uVar6,uVar7);
          }
          else {
            uVar6 = enumToString(*(undefined4 *)(this + 0x1c0c));
            uVar7 = enumToString(*(undefined4 *)(this + 0x1c10));
            implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaylist()",0x786,&DAT_00161158,
                      "m_currentBrowsingCategory : %s, m_currentPlaylistCategory : %s",uVar6,uVar7);
          }
          local_30 = time((time_t *)0x0);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          CLastUserModeData::setTimeStamp(pCVar8,local_30);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          pCVar5 = (CAbstractDevice *)usbDevice();
          psVar9 = (string *)CAbstractDevice::id(pCVar5);
          std::string::string(asStack_64,psVar9);
          CLastUserModeData::setDeviceID(pCVar8,asStack_64);
          std::string::~string(asStack_64);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          piVar3 = (int *)usbDevice();
          iVar4 = (**(code **)(*piVar3 + 8))(piVar3);
          CLastUserModeData::setDeviceType(pCVar8,iVar4);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          iVar4 = CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilterType
                            ((CAuxIn_CurrentAudioListFilter *)(this + 0x1844));
          CLastUserModeData::setAudioFilterType(pCVar8,iVar4);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilter();
          puVar10 = (uchar *)CBufferStream::getBuffer(aCStack_60);
          CStbAuxiliaryInput::CAuxIn_CurrentAudioListFilter::getAuxIn_AudioListFilter();
          uVar1 = CBufferStream::getLength(aCStack_48);
          CLastUserModeData::setAudioFilter(pCVar8,puVar10,uVar1);
          CSvcStream::~CSvcStream((CSvcStream *)aCStack_48);
          CSvcStream::~CSvcStream((CSvcStream *)aCStack_60);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          iVar4 = CStbAuxiliaryInput::CRandomAuxIn::getRandomStateAuxIn
                            ((CRandomAuxIn *)(this + 0x6d8));
          CLastUserModeData::setRandomState(pCVar8,iVar4);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          iVar4 = CStbAuxiliaryInput::CRepeatAuxIn::getRepeatStateAuxIn
                            ((CRepeatAuxIn *)(this + 0x70c));
          CLastUserModeData::setRepeatState(pCVar8,iVar4);
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          CLastUserModeData::setPlaylistCategory(pCVar8,*(int *)(this + 0x1c10));
          pCVar8 = (CLastUserModeData *)
                   std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                             ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                              (this + 0x1ba4),*(uint *)(this + 0x1ba0));
          CLastUserModeData::setPlaylist(pCVar8,*(CPlaylist **)(this + 0x1c30));
          if (fbPrettyFunction == '\0') {
            uVar6 = CPlaylist::size();
            uVar2 = implFBLog(0,4,"saveLumPlaylist",0x799,&DAT_00161158,
                              "saved LUM playlist with %zu tracks",uVar6);
          }
          else {
            uVar6 = CPlaylist::size();
            uVar2 = implFBLog(0,4,"void CSimAuxiliaryInput::saveLumPlaylist()",0x799,&DAT_00161158,
                              "saved LUM playlist with %zu tracks",uVar6);
          }
        }
      }
    }
  }
  return uVar2;
}

 (GhidraScript)  
INFO  REPORT: Save succeeded for processed file: /vmostAuxInUSB (HeadlessAnalyzer)  
