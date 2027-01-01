===== FUNCTION @ 000c2750 ===== (GhidraScript)  

/* CSimAuxiliaryInput::loadLumDataFromPersistentStorage() */

void __thiscall CSimAuxiliaryInput::loadLumDataFromPersistentStorage(CSimAuxiliaryInput *this)

{
  int *piVar1;
  CLastUserModeData *pCVar2;
  int iVar3;
  CPlaylist *pCVar4;
  undefined4 uVar5;
  code *pcVar6;
  string asStack_a8 [4];
  string asStack_a4 [4];
  allocator aaStack_a0 [4];
  string asStack_9c [4];
  string asStack_98 [4];
  allocator aaStack_94 [4];
  string asStack_90 [4];
  allocator aaStack_8c [4];
  string asStack_88 [4];
  allocator aaStack_84 [4];
  string asStack_80 [4];
  allocator aaStack_7c [4];
  string asStack_78 [4];
  allocator aaStack_74 [4];
  string asStack_70 [4];
  allocator aaStack_6c [4];
  string asStack_68 [4];
  string asStack_64 [4];
  allocator aaStack_60 [4];
  string asStack_5c [4];
  allocator aaStack_58 [4];
  string asStack_54 [4];
  allocator aaStack_50 [4];
  string asStack_4c [4];
  allocator aaStack_48 [4];
  string asStack_44 [4];
  allocator aaStack_40 [4];
  string asStack_3c [4];
  allocator aaStack_38 [4];
  string asStack_34 [4];
  allocator aaStack_30 [4];
  string asStack_2c [4];
  string asStack_28 [6];
  ushort local_22;
  uchar *local_20;
  uint local_1c;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"loadLumDataFromPersistentStorage",0x6ec,&DAT_00161158);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::loadLumDataFromPersistentStorage()",0x6ec,&DAT_00161158)
    ;
  }
  for (local_1c = 0; (int)local_1c < 4; local_1c = local_1c + 1) {
    intToStr((int)asStack_a8);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_a4,"TimeStamp",aaStack_a0);
    iVar3 = (*pcVar6)(piVar1,asStack_a4,asStack_a8);
    CLastUserModeData::setTimeStamp(pCVar2,iVar3);
    std::string::~string(asStack_a4);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_a0);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 0x18);
    std::allocator<char>::allocator();
    std::string::string(asStack_98,"DeviceID",aaStack_94);
    (*pcVar6)(asStack_9c,piVar1,asStack_98,asStack_a8);
    CLastUserModeData::setDeviceID(pCVar2,asStack_9c);
    std::string::~string(asStack_9c);
    std::string::~string(asStack_98);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_94);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_90,"DeviceType",aaStack_8c);
    iVar3 = (*pcVar6)(piVar1,asStack_90,asStack_a8);
    CLastUserModeData::setDeviceType(pCVar2,iVar3);
    std::string::~string(asStack_90);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_8c);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_88,"RandomState",aaStack_84);
    iVar3 = (*pcVar6)(piVar1,asStack_88,asStack_a8);
    CLastUserModeData::setRandomState(pCVar2,iVar3);
    std::string::~string(asStack_88);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_84);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_80,"RepeatState",aaStack_7c);
    iVar3 = (*pcVar6)(piVar1,asStack_80,asStack_a8);
    CLastUserModeData::setRepeatState(pCVar2,iVar3);
    std::string::~string(asStack_80);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_7c);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_78,"CurrentTrackTime",aaStack_74);
    iVar3 = (*pcVar6)(piVar1,asStack_78,asStack_a8);
    CLastUserModeData::setCurrentTrackTime(pCVar2,iVar3);
    std::string::~string(asStack_78);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_74);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_70,"CurrentTrackTotalTime",aaStack_6c);
    iVar3 = (*pcVar6)(piVar1,asStack_70,asStack_a8);
    CLastUserModeData::setCurrentTrackTotalTime(pCVar2,iVar3);
    std::string::~string(asStack_70);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_6c);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 0x18);
    std::allocator<char>::allocator();
    std::string::string(asStack_64,"CurrentTrackID",aaStack_60);
    (*pcVar6)(asStack_68,piVar1,asStack_64,asStack_a8);
    CLastUserModeData::setCurrentTrackID(pCVar2,asStack_68);
    std::string::~string(asStack_68);
    std::string::~string(asStack_64);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_60);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_5c,"AudioFilterType",aaStack_58);
    iVar3 = (*pcVar6)(piVar1,asStack_5c,asStack_a8);
    CLastUserModeData::setAudioFilterType(pCVar2,iVar3);
    std::string::~string(asStack_5c);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_58);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_54,"AudioFilterSize",aaStack_50);
    iVar3 = (*pcVar6)(piVar1,asStack_54,asStack_a8);
    CLastUserModeData::setAudioFilterSize(pCVar2,iVar3);
    std::string::~string(asStack_54);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_50);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 0x14);
    std::allocator<char>::allocator();
    std::string::string(asStack_4c,"AudioFilter",aaStack_48);
    local_20 = (uchar *)(*pcVar6)(piVar1,asStack_4c,asStack_a8,0);
    std::string::~string(asStack_4c);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_48);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_44,"AudioFilterSize",aaStack_40);
    local_22 = (*pcVar6)(piVar1,asStack_44,asStack_a8);
    std::string::~string(asStack_44);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_40);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    CLastUserModeData::setAudioFilter(pCVar2,local_20,local_22);
    g_free(local_20);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 8);
    std::allocator<char>::allocator();
    std::string::string(asStack_3c,"PlaylistCategory",aaStack_38);
    iVar3 = (*pcVar6)(piVar1,asStack_3c,asStack_a8);
    CLastUserModeData::setPlaylistCategory(pCVar2,iVar3);
    std::string::~string(asStack_3c);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_38);
    pCVar2 = (CLastUserModeData *)
             std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                       ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                        (this + 0x1ba4),local_1c);
    piVar1 = gSerializer;
    pcVar6 = *(code **)(*gSerializer + 0x20);
    std::allocator<char>::allocator();
    std::string::string(asStack_34,"Playlist",aaStack_30);
    pCVar4 = (CPlaylist *)(*pcVar6)(piVar1,asStack_34,asStack_a8);
    CLastUserModeData::setPlaylist(pCVar2,pCVar4);
    std::string::~string(asStack_34);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_30);
    if (fbPrettyFunction == '\0') {
      std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)(this + 0x1ba4),
                 local_1c);
      CLastUserModeData::getDeviceID();
      uVar5 = std::string::c_str();
      implFBLog(0,4,"loadLumDataFromPersistentStorage",0x70c,&DAT_00161158,
                "loaded LUM data for device: %s",uVar5);
      std::string::~string(asStack_28);
    }
    else {
      std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)(this + 0x1ba4),
                 local_1c);
      CLastUserModeData::getDeviceID();
      uVar5 = std::string::c_str();
      implFBLog(0,4,"void CSimAuxiliaryInput::loadLumDataFromPersistentStorage()",0x70c,
                &DAT_00161158,"loaded LUM data for device: %s",uVar5);
      std::string::~string(asStack_2c);
    }
    std::string::~string(asStack_a8);
  }
  return;
}

 (GhidraScript)  
