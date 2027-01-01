===== FUNCTION @ 000c6374 ===== (GhidraScript)  

/* CSimAuxiliaryInput::restoreLumPlaylist(bool) */

undefined4 __thiscall CSimAuxiliaryInput::restoreLumPlaylist(CSimAuxiliaryInput *this,bool param_1)

{
  bool bVar1;
  char cVar2;
  CAbstractDevice *pCVar3;
  undefined4 uVar4;
  int *piVar5;
  int iVar6;
  uint uVar7;
  CTrackInfo *this_00;
  undefined4 uVar8;
  string *psVar9;
  CLastUserModeData *pCVar10;
  CPlaylist *pCVar11;
  CPlaylist *this_01;
  char *pcVar12;
  undefined4 uVar13;
  code *pcVar14;
  RaiiHandle<char,void,&g_free> aRStack_b0 [4];
  string asStack_ac [4];
  string asStack_a8 [4];
  CSvcStream aCStack_a4 [24];
  undefined4 local_8c;
  int local_88;
  string asStack_84 [4];
  CSvcStream aCStack_80 [24];
  string asStack_68 [4];
  string asStack_64 [4];
  string asStack_60 [4];
  allocator aaStack_5c [4];
  string asStack_58 [4];
  allocator aaStack_54 [4];
  string *local_50;
  string *local_4c;
  string *local_48;
  CPlaylist *local_44;
  undefined4 local_40;
  uint local_3c;
  undefined4 local_38;
  int local_34;
  CTrackInfo *local_30;
  int local_2c;
  vector<char,std::allocator<char>> *local_28;
  uint local_24;
  uint local_20;
  int local_1c;
  
  if (fbPrettyFunction == '\0') {
    pCVar3 = (CAbstractDevice *)usbDevice();
    CAbstractDevice::id(pCVar3);
    uVar4 = std::string::c_str();
    implFBLog(0,4,"restoreLumPlaylist",0x88a,&DAT_00161158,"searching in cache for device = %s",
              uVar4);
  }
  else {
    pCVar3 = (CAbstractDevice *)usbDevice();
    CAbstractDevice::id(pCVar3);
    uVar4 = std::string::c_str();
    implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",0x88a
              ,&DAT_00161158,"searching in cache for device = %s",uVar4);
  }
  if (*(int *)(this + 0x1c34) != -1) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"restoreLumPlaylist",0x88d,&DAT_00161158,
                "m_currentTrack is %d, defaulting to -1",*(undefined4 *)(this + 0x1c34));
    }
    else {
      implFBLog(0,2,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                0x88d,&DAT_00161158,"m_currentTrack is %d, defaulting to -1",
                *(undefined4 *)(this + 0x1c34));
    }
    *(undefined4 *)(this + 0x1c34) = 0xffffffff;
  }
  *(undefined4 *)(this + 0x1ba0) = 0xffffffff;
  cVar2 = CDeviceManager::hasDevice(gDeviceManager);
  if (cVar2 != '\x01') {
    return 2;
  }
  piVar5 = (int *)usbDevice();
  iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
  piVar5 = gApplePlugin;
  if (iVar6 == 1) {
    pcVar14 = *(code **)(*gApplePlugin + 0x18);
    uVar4 = (**(code **)(**(int **)(this + 0x1c44) + 8))(*(undefined4 *)(this + 0x1c44));
    local_28 = (vector<char,std::allocator<char>> *)(*pcVar14)(piVar5,uVar4);
    iVar6 = std::vector<char,std::allocator<char>>::size(local_28);
    if (iVar6 != 0) {
      CSvcStream::CSvcStream(aCStack_a4);
      uVar7 = std::vector<char,std::allocator<char>>::data(local_28);
      std::vector<char,std::allocator<char>>::size(local_28);
      CBufferStream::copyFromBuffer(aCStack_a4,uVar7);
      if (fbPrettyFunction == '\0') {
        uVar4 = std::vector<char,std::allocator<char>>::size(local_28);
        implFBLog(0,4,"restoreLumPlaylist",0x89f,&DAT_00161158,
                  "Apple - restoring audiolist filter, size = %u",uVar4);
      }
      else {
        uVar4 = std::vector<char,std::allocator<char>>::size(local_28);
        implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                  0x89f,&DAT_00161158,"Apple - restoring audiolist filter, size = %u",uVar4);
      }
      onCurrentAudioListFilterChanged(this,0,aCStack_a4);
      CSvcStream::~CSvcStream(aCStack_a4);
    }
    local_1c = 0;
    while (iVar6 = (**(code **)(**(int **)(this + 0x1c44) + 0x58))(*(undefined4 *)(this + 0x1c44)),
          local_1c < iVar6) {
      local_2c = (**(code **)(**(int **)(this + 0x1c44) + 0x5c))
                           (*(undefined4 *)(this + 0x1c44),local_1c);
      this_00 = operator_new(0xd4);
      CTrackInfo::CTrackInfo(this_00);
      local_30 = this_00;
      uVar4 = (**(code **)(**(int **)(this + 0x1c44) + 8))(*(undefined4 *)(this + 0x1c44));
      string_printf((char *)asStack_a8,"apple://%lu#%d",uVar4,local_1c);
      CTrackInfo::setURL((string *)local_30);
      CTrackInfo::setObjectID((string *)local_30);
      CTrackInfo::setTitleID((string *)local_30);
      CTrackInfo::setAudioType((uint)local_30);
      CTrackInfo::setAudioFileAttributes((ulong)local_30);
      cVar2 = std::string::empty();
      if (cVar2 != '\x01') {
        CTrackInfo::setFilename((string *)local_30);
        CTrackInfo::setTitle((string *)local_30);
        if (*(int *)(local_2c + 0x14) != -1) {
          CTrackInfo::setAlbum((string *)local_30);
          CTrackInfo::setArtist((string *)local_30);
          CTrackInfo::setGenre((string *)local_30);
          CTrackInfo::setPlayTime((ulong)local_30);
        }
      }
      CPlaylist::addEntry(*(CTrackInfo **)(this + 0x1c30));
      std::string::~string(asStack_a8);
      local_1c = local_1c + 1;
    }
    uVar4 = (**(code **)(**(int **)(this + 0x1c44) + 0x44))(*(undefined4 *)(this + 0x1c44));
    *(undefined4 *)(this + 0x1c34) = uVar4;
    return 0;
  }
  for (local_20 = 0; (int)local_20 < 4; local_20 = local_20 + 1) {
    std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
              ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)(this + 0x1ba4),
               local_20);
    CLastUserModeData::getDeviceID();
    pCVar10 = (CLastUserModeData *)
              std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                        ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                         (this + 0x1ba4),local_20);
    local_34 = CLastUserModeData::getDeviceType(pCVar10);
    if (fbPrettyFunction == '\0') {
      uVar4 = std::string::c_str();
      pCVar3 = (CAbstractDevice *)usbDevice();
      CAbstractDevice::id(pCVar3);
      uVar13 = std::string::c_str();
      piVar5 = (int *)usbDevice();
      uVar8 = (**(code **)(*piVar5 + 8))(piVar5);
      implFBLog(0,4,"restoreLumPlaylist",0x8cd,&DAT_00161158,
                "comparing cache entry %s of type %d with %s of type = %d",uVar4,local_34,uVar13,
                uVar8);
    }
    else {
      uVar4 = std::string::c_str();
      pCVar3 = (CAbstractDevice *)usbDevice();
      CAbstractDevice::id(pCVar3);
      uVar13 = std::string::c_str();
      piVar5 = (int *)usbDevice();
      uVar8 = (**(code **)(*piVar5 + 8))(piVar5);
      implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                0x8cd,&DAT_00161158,"comparing cache entry %s of type %d with %s of type = %d",uVar4
                ,local_34,uVar13,uVar8);
    }
    pCVar3 = (CAbstractDevice *)usbDevice();
    psVar9 = (string *)CAbstractDevice::id(pCVar3);
    iVar6 = std::operator==(psVar9,asStack_ac);
    if (iVar6 == 0) {
LAB_000c6ba4:
      bVar1 = false;
    }
    else {
      piVar5 = (int *)usbDevice();
      iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
      if (iVar6 != local_34) goto LAB_000c6ba4;
      bVar1 = true;
    }
    if (bVar1) {
      *(uint *)(this + 0x1ba0) = local_20;
    }
    std::string::~string(asStack_ac);
    if (bVar1) break;
  }
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"restoreLumPlaylist",0x8d4,&DAT_00161158,"dataSet  = %d",
              *(undefined4 *)(this + 0x1ba0));
  }
  else {
    implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",0x8d4
              ,&DAT_00161158,"dataSet  = %d",*(undefined4 *)(this + 0x1ba0));
  }
  if (*(int *)(this + 0x1ba0) == -1) {
    if (param_1) {
      autoplay(this);
      return 1;
    }
    return 2;
  }
  pCVar10 = (CLastUserModeData *)
            std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                      ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                       (this + 0x1ba4),*(uint *)(this + 0x1ba0));
  local_38 = CLastUserModeData::getAudioFilterType(pCVar10);
  pCVar10 = (CLastUserModeData *)
            std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                      ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                       (this + 0x1ba4),*(uint *)(this + 0x1ba0));
  local_3c = CLastUserModeData::getAudioFilter(pCVar10);
  pCVar10 = (CLastUserModeData *)
            std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                      ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                       (this + 0x1ba4),*(uint *)(this + 0x1ba0));
  local_40 = CLastUserModeData::getAudioFilterSize(pCVar10);
  CSvcStream::CSvcStream(aCStack_80);
  CBufferStream::copyFromBuffer(aCStack_80,local_3c);
  pCVar10 = (CLastUserModeData *)
            std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                      ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                       (this + 0x1ba4),*(uint *)(this + 0x1ba0));
  iVar6 = CLastUserModeData::getPlaylist(pCVar10);
  if (iVar6 == 0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"restoreLumPlaylist",0x8e7,&DAT_00161158,
                "LUM playlist is NULL, fallback to autoplay!");
    }
    else {
      implFBLog(0,2,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                0x8e7,&DAT_00161158,"LUM playlist is NULL, fallback to autoplay!");
    }
    if (param_1) {
      autoplay(this);
      uVar4 = 1;
    }
    else {
      uVar4 = 2;
    }
    goto LAB_000c7a28;
  }
  pCVar10 = (CLastUserModeData *)
            std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                      ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                       (this + 0x1ba4),*(uint *)(this + 0x1ba0));
  pCVar11 = (CPlaylist *)CLastUserModeData::getPlaylist(pCVar10);
  this_01 = operator_new(0x44);
  CPlaylist::CPlaylist(this_01,pCVar11);
  local_44 = this_01;
  if (this_01 == (CPlaylist *)0x0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,3,"restoreLumPlaylist",0x8f3,&DAT_00161158,"playlist is NULL");
    }
    else {
      implFBLog(0,3,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                0x8f3,&DAT_00161158,"playlist is NULL");
    }
    uVar4 = 2;
    goto LAB_000c7a28;
  }
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"restoreLumPlaylist",0x8f7,&DAT_00161158,"restoring LUM playlist...");
  }
  else {
    implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",0x8f7
              ,&DAT_00161158,"restoring LUM playlist...");
  }
  local_24 = 0;
  while (uVar7 = CPlaylist::size(), local_24 < uVar7) {
    if (local_24 % 1000 == 0) {
      notifyWatchdog();
    }
    local_48 = (string *)CPlaylist::getEntry((int)local_44);
    if (local_48 == (string *)0x0) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,3,"restoreLumPlaylist",0x902,&DAT_00161158,"playlist entry %d is NULL",local_24)
        ;
      }
      else {
        implFBLog(0,3,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                  0x902,&DAT_00161158,"playlist entry %d is NULL",local_24);
      }
      (**(code **)(*(int *)local_44 + 0xc))(local_44,local_24);
    }
    else {
      CTrackInfo::setAudioFileAttributes((ulong)local_48);
      uVar7 = CTrackInfo::getURL();
      pcVar12 = (char *)CTrackInfo::getURL();
      std::string::find_last_of(pcVar12,0x162068);
      std::string::substr((uint)asStack_68,uVar7);
      local_4c = asStack_68;
      CTrackInfo::setFilename(local_48);
      std::string::find_last_of((char *)local_4c,0x16206c);
      std::string::substr((uint)asStack_64,(uint)local_4c);
      local_50 = asStack_64;
      uVar4 = std::string::c_str();
      pcVar12 = (char *)g_uri_unescape_string(uVar4,0);
      RaiiHandle<char,void,&g_free>::RaiiHandle(aRStack_b0,pcVar12);
      iVar6 = RaiiHandle<char,void,&g_free>::get(aRStack_b0);
      if (iVar6 == 0) {
        CTrackInfo::setTitle(local_48);
      }
      else {
        pcVar12 = RaiiHandle::operator_cast_to_char_((RaiiHandle *)aRStack_b0);
        std::allocator<char>::allocator();
        std::string::string(asStack_60,pcVar12,aaStack_5c);
        CTrackInfo::setTitle(local_48);
        std::string::~string(asStack_60);
        std::allocator<char>::~allocator((allocator<char> *)aaStack_5c);
      }
      local_24 = local_24 + 1;
      RaiiHandle<char,void,&g_free>::~RaiiHandle(aRStack_b0);
      std::string::~string(asStack_64);
      std::string::~string(asStack_68);
    }
  }
  if ((local_44 == (CPlaylist *)0x0) || (iVar6 = CPlaylist::size(), iVar6 == 0)) {
    bVar1 = true;
  }
  else {
    bVar1 = false;
  }
  if (bVar1) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,4,"restoreLumPlaylist",0x919,&DAT_00161158,
                "The playlist restored from LUM is empty - switching to autoplay.");
    }
    else {
      implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                0x919,&DAT_00161158,
                "The playlist restored from LUM is empty - switching to autoplay.");
    }
    if (param_1) {
      autoplay(this);
      uVar4 = 1;
    }
    else {
      uVar4 = 2;
    }
    goto LAB_000c7a28;
  }
  if (fbPrettyFunction == '\0') {
    uVar4 = CPlaylist::size();
    implFBLog(0,4,"restoreLumPlaylist",0x921,&DAT_00161158,
              "LUM playlist restored has been restored - size of playlist: %d ",uVar4);
  }
  else {
    uVar4 = CPlaylist::size();
    implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",0x921
              ,&DAT_00161158,"LUM playlist restored has been restored - size of playlist: %d ",uVar4
             );
  }
  if (*(int *)(this + 0x1c30) != 0) {
    (**(code **)(**(int **)(this + 0x1c30) + 4))(*(undefined4 *)(this + 0x1c30));
  }
  *(CPlaylist **)(this + 0x1c30) = local_44;
  CPlaylist::setLUMplaylist(SUB41(*(undefined4 *)(this + 0x1c30),0));
  std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
            ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)(this + 0x1ba4),
             *(uint *)(this + 0x1ba0));
  CLastUserModeData::getCurrentTrackID();
  if (fbPrettyFunction == '\0') {
    uVar4 = std::string::c_str();
    implFBLog(0,4,"restoreLumPlaylist",0x929,&DAT_00161158,"current track objectID: %s",uVar4);
  }
  else {
    uVar4 = std::string::c_str();
    implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",0x929
              ,&DAT_00161158,"current track objectID: %s",uVar4);
  }
  CPlaylist::getEntry(*(string **)(this + 0x1c30),(CTrackInfo **)asStack_84,&local_88);
  if (local_88 == 0) {
    if (param_1) {
      autoplay(this);
      uVar4 = 1;
    }
    else {
      uVar4 = 2;
    }
  }
  else {
    piVar5 = (int *)usbDevice();
    iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
    if ((iVar6 == 2) && (*(int *)(this + 0x2070) == 1)) {
      bVar1 = true;
    }
    else {
      bVar1 = false;
    }
    if (bVar1) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,4,"restoreLumPlaylist",0x943,&DAT_00161158,"LUM reset for MTP devices");
      }
      else {
        implFBLog(0,4,"CSimAuxiliaryInput::LumStatus CSimAuxiliaryInput::restoreLumPlaylist(bool)",
                  0x943,&DAT_00161158,"LUM reset for MTP devices");
      }
      pCVar10 = (CLastUserModeData *)
                std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                          ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                           (this + 0x1ba4),*(uint *)(this + 0x1ba0));
      std::allocator<char>::allocator();
      std::string::string(asStack_58,"",aaStack_54);
      CLastUserModeData::setCurrentTrackID(pCVar10,asStack_58);
      std::string::~string(asStack_58);
      std::allocator<char>::~allocator((allocator<char> *)aaStack_54);
    }
    piVar5 = (int *)usbDevice();
    iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
    if (iVar6 == 3) {
      CTrackInfo::getURL();
      uVar4 = std::string::c_str();
      iVar6 = g_file_test(uVar4,1);
      if (iVar6 != 0) {
        CTrackInfo::getURL();
        uVar4 = std::string::c_str();
        iVar6 = g_file_test(uVar4,0x10);
        if (iVar6 != 0) goto LAB_000c7788;
      }
LAB_000c781c:
      bVar1 = true;
    }
    else {
LAB_000c7788:
      piVar5 = (int *)usbDevice();
      iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
      piVar5 = gContentManager;
      if (iVar6 == 2) {
        pcVar14 = *(code **)(*gContentManager + 0x74);
        uVar4 = CTrackInfo::getURL();
        uVar13 = CTrackInfo::getObjectID();
        cVar2 = (*pcVar14)(piVar5,uVar4,uVar13);
        if (cVar2 != '\x01') goto LAB_000c781c;
      }
      bVar1 = false;
    }
    if (bVar1) {
      if (param_1) {
        autoplay(this);
        uVar4 = 1;
      }
      else {
        uVar4 = 2;
      }
    }
    else {
      *(undefined4 *)(this + 0x1c34) = local_8c;
      pCVar10 = (CLastUserModeData *)
                std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                          ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                           (this + 0x1ba4),*(uint *)(this + 0x1ba0));
      uVar4 = CLastUserModeData::getPlaylistCategory(pCVar10);
      setCurrentPlaylistCategory(this,uVar4);
      setCurrentBrowsingCategory(this,0);
      piVar5 = (int *)usbDevice();
      iVar6 = (**(code **)(*piVar5 + 8))(piVar5);
      if (iVar6 != 1) {
        pCVar10 = (CLastUserModeData *)
                  std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                            ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                             (this + 0x1ba4),*(uint *)(this + 0x1ba0));
        iVar6 = CLastUserModeData::getRandomState(pCVar10);
        if (iVar6 == 0xc) {
          if (*(int *)(this + 0x1c34) == -1) {
            CPlaylist::setRandomStatus(SUB41(*(undefined4 *)(this + 0x1c30),0),1);
          }
          else {
            CPlaylist::setRandomStatus(SUB41(*(undefined4 *)(this + 0x1c30),0),1);
          }
          onRandomChanged(this,0xc);
        }
        else {
          onRandomChanged(this,0);
        }
      }
      onCurrentAudioListFilterChanged(this,local_38,aCStack_80);
      iVar6 = CPlaylist::size();
      onTotalTracksChanged(this,iVar6);
      pCVar3 = (CAbstractDevice *)usbDevice();
      iVar6 = CAbstractDevice::getIndexingStatus(pCVar3);
      if (iVar6 == 3) {
        updateMetadataForCurrentPlaylist(this);
      }
      uVar4 = 0;
    }
  }
  std::string::~string(asStack_84);
LAB_000c7a28:
  CSvcStream::~CSvcStream(aCStack_80);
  return uVar4;
}

 (GhidraScript)  
