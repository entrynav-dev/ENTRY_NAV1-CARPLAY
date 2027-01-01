===== FUNCTION @ 000c9a74 ===== (GhidraScript)  

/* CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*) */

void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo *param_1)

{
  bool bVar1;
  char cVar2;
  int iVar3;
  string *psVar4;
  undefined4 uVar5;
  int *piVar6;
  char *pcVar7;
  uint uVar8;
  code *pcVar9;
  RaiiHandle<char,void,&g_free> aRStack_a0 [4];
  vector<std::string,std::allocator<std::string>> avStack_9c [12];
  vector<std::string,std::allocator<std::string>> avStack_90 [12];
  string asStack_84 [4];
  string asStack_80 [4];
  string asStack_7c [4];
  string asStack_78 [4];
  vector<std::string,std::allocator<std::string>> avStack_74 [12];
  string asStack_68 [4];
  string asStack_64 [4];
  string asStack_60 [4];
  string asStack_5c [4];
  allocator aaStack_58 [4];
  string asStack_54 [12];
  string asStack_48 [4];
  allocator aaStack_44 [4];
  string asStack_40 [12];
  vector<Partition,std::allocator<Partition>> avStack_34 [12];
  string asStack_28 [4];
  string asStack_24 [4];
  string asStack_20 [4];
  string asStack_1c [4];
  uint local_18;
  int local_14;
  
  if ((((*(int *)(param_1 + 0x1c10) == 1) || (*(int *)(param_1 + 0x1c10) == 2)) ||
      (*(int *)(param_1 + 0x1c10) == 3)) &&
     (iVar3 = std::vector<std::string,std::allocator<std::string>>::size
                        ((vector<std::string,std::allocator<std::string>> *)(param_1 + 0x1bd0)),
     iVar3 == 2)) {
    bVar1 = true;
  }
  else {
    bVar1 = false;
  }
  if (bVar1) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,4,"buildCurrentPlayingDirectoryPath",0xaed,&DAT_00161158,
                "Build path for special category - MTP or USB");
    }
    else {
      implFBLog(0,4,"void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*)",0xaed,
                &DAT_00161158,"Build path for special category - MTP or USB");
    }
    CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setArraySize
              ((CAuxIn_CurrentPlayingDirectoryPath *)(param_1 + 0x1600),2);
    std::string::string(asStack_84);
    for (local_14 = 0; local_14 < 2; local_14 = local_14 + 1) {
      psVar4 = (string *)
               std::vector<std::string,std::allocator<std::string>>::operator[]
                         ((vector<std::string,std::allocator<std::string>> *)(param_1 + 0x1bd0),
                          1 - local_14);
      std::string::operator=(asStack_84,psVar4);
      std::string::string(asStack_64,asStack_84);
      std::string::string(asStack_60,asStack_84);
      writeCurrentPlayingDirectoryPath((CSimAuxiliaryInput *)param_1,local_14,asStack_64,asStack_60)
      ;
      std::string::~string(asStack_60);
      std::string::~string(asStack_64);
    }
    CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::statusPosXY
              ((CAuxIn_CurrentPlayingDirectoryPath *)(param_1 + 0x1600),0,0,1,0xffff);
    std::string::~string(asStack_84);
    return;
  }
  psVar4 = (string *)CTrackInfo::getURL();
  std::string::string(asStack_68,psVar4);
  std::vector<std::string,std::allocator<std::string>>::vector(avStack_74);
  std::string::string(asStack_78);
  std::string::string(asStack_7c);
  std::string::string(asStack_80);
  if (fbPrettyFunction == '\0') {
    uVar5 = std::string::c_str();
    implFBLog(0,4,"buildCurrentPlayingDirectoryPath",0xaff,&DAT_00161158,
              "Build Current playing directory path from %s",uVar5);
  }
  else {
    uVar5 = std::string::c_str();
    implFBLog(0,4,"void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*)",0xaff,
              &DAT_00161158,"Build Current playing directory path from %s",uVar5);
  }
  piVar6 = (int *)usbDevice();
  iVar3 = (**(code **)(*piVar6 + 8))(piVar6);
  if (iVar3 == 2) {
    std::vector<std::string,std::allocator<std::string>>::vector(avStack_90);
    std::allocator<char>::allocator();
    std::string::string(asStack_5c,"mtp-track://[A-Za-z0-9]+/[0-9]+/(.+)/.+",aaStack_58);
    cVar2 = regexMatch(asStack_5c,asStack_68,(vector *)avStack_90);
    std::string::~string(asStack_5c);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_58);
    if (cVar2 == '\x01') {
      psVar4 = (string *)
               std::vector<std::string,std::allocator<std::string>>::operator[](avStack_90,1);
      std::string::operator=(asStack_68,psVar4);
      split(asStack_54,(char *)asStack_68);
      std::vector<std::string,std::allocator<std::string>>::operator=
                (avStack_74,(vector *)asStack_54);
      std::vector<std::string,std::allocator<std::string>>::~vector
                ((vector<std::string,std::allocator<std::string>> *)asStack_54);
      std::string::operator=(asStack_80,asStack_68);
      bVar1 = true;
    }
    else {
      if (fbPrettyFunction == '\0') {
        uVar5 = std::string::c_str();
        implFBLog(0,3,"buildCurrentPlayingDirectoryPath",0xb07,&DAT_00161158,
                  "Couldn\'t parse mount path: \'%s\'",uVar5);
      }
      else {
        uVar5 = std::string::c_str();
        implFBLog(0,3,"void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*)",0xb07
                  ,&DAT_00161158,"Couldn\'t parse mount path: \'%s\'",uVar5);
      }
      bVar1 = false;
    }
    std::vector<std::string,std::allocator<std::string>>::~vector(avStack_90);
joined_r0x000ca304:
    if (!bVar1) goto LAB_000ca518;
  }
  else {
    piVar6 = (int *)usbDevice();
    iVar3 = (**(code **)(*piVar6 + 8))(piVar6);
    if (iVar3 == 3) {
      std::vector<std::string,std::allocator<std::string>>::vector(avStack_9c);
      std::allocator<char>::allocator();
      std::string::string(asStack_48,"/media/(.+)/.+",aaStack_44);
      cVar2 = regexMatch(asStack_48,asStack_68,(vector *)avStack_9c);
      std::string::~string(asStack_48);
      std::allocator<char>::~allocator((allocator<char> *)aaStack_44);
      if (cVar2 == '\x01') {
        psVar4 = (string *)
                 std::vector<std::string,std::allocator<std::string>>::operator[](avStack_9c,1);
        std::string::operator=(asStack_68,psVar4);
        split(asStack_40,(char *)asStack_68);
        std::vector<std::string,std::allocator<std::string>>::operator=
                  (avStack_74,(vector *)asStack_40);
        std::vector<std::string,std::allocator<std::string>>::~vector
                  ((vector<std::string,std::allocator<std::string>> *)asStack_40);
        usbDevice();
        CAbstractDevice::partitions();
        iVar3 = std::vector<Partition,std::allocator<Partition>>::size(avStack_34);
        std::vector<Partition,std::allocator<Partition>>::~vector(avStack_34);
        if (iVar3 == 1) {
          uVar5 = std::vector<std::string,std::allocator<std::string>>::begin(avStack_74);
          std::vector<std::string,std::allocator<std::string>>::erase(avStack_74,uVar5);
        }
        CTrackInfo::getURL();
        uVar5 = std::string::c_str();
        pcVar7 = (char *)g_uri_unescape_string(uVar5,0);
        RaiiHandle<char,void,&g_free>::RaiiHandle(aRStack_a0,pcVar7);
        iVar3 = RaiiHandle<char,void,&g_free>::get(aRStack_a0);
        if (iVar3 == 0) {
          if (fbPrettyFunction == '\0') {
            implFBLog(0,3,"buildCurrentPlayingDirectoryPath",0xb2e,&DAT_00161158,
                      "currentTrack url contains illegal characters");
          }
          else {
            implFBLog(0,3,"void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*)",
                      0xb2e,&DAT_00161158,"currentTrack url contains illegal characters");
          }
          psVar4 = (string *)CTrackInfo::getURL();
          std::string::operator=(asStack_80,psVar4);
        }
        else {
          pcVar7 = RaiiHandle::operator_cast_to_char_((RaiiHandle *)aRStack_a0);
          std::string::operator=(asStack_80,pcVar7);
        }
        uVar8 = std::string::find_last_of((char *)asStack_80,0x162068);
        std::string::erase((uint)asStack_80,uVar8);
        RaiiHandle<char,void,&g_free>::~RaiiHandle(aRStack_a0);
        bVar1 = true;
      }
      else {
        if (fbPrettyFunction == '\0') {
          uVar5 = std::string::c_str();
          implFBLog(0,3,"buildCurrentPlayingDirectoryPath",0xb17,&DAT_00161158,
                    "Couldn\'t parse mount path: \'%s\'",uVar5);
        }
        else {
          uVar5 = std::string::c_str();
          implFBLog(0,3,"void CSimAuxiliaryInput::buildCurrentPlayingDirectoryPath(CTrackInfo*)",
                    0xb17,&DAT_00161158,"Couldn\'t parse mount path: \'%s\'",uVar5);
        }
        bVar1 = false;
      }
      std::vector<std::string,std::allocator<std::string>>::~vector(avStack_9c);
      goto joined_r0x000ca304;
    }
  }
  uVar8 = std::vector<std::string,std::allocator<std::string>>::size(avStack_74);
  CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setArraySize
            ((CAuxIn_CurrentPlayingDirectoryPath *)(param_1 + 0x1600),uVar8);
  local_18 = std::vector<std::string,std::allocator<std::string>>::size(avStack_74);
  while (local_18 = local_18 - 1, -1 < (int)local_18) {
    psVar4 = (string *)
             std::vector<std::string,std::allocator<std::string>>::operator[](avStack_74,local_18);
    std::string::operator=(asStack_78,psVar4);
    piVar6 = gContentManager;
    pcVar9 = *(code **)(*gContentManager + 0x48);
    std::string::string(asStack_24,asStack_80);
    (*pcVar9)(asStack_28,piVar6,asStack_24);
    std::string::operator=(asStack_7c,asStack_28);
    std::string::~string(asStack_28);
    std::string::~string(asStack_24);
    iVar3 = std::vector<std::string,std::allocator<std::string>>::size(avStack_74);
    iVar3 = iVar3 - local_18;
    std::string::string(asStack_20,asStack_7c);
    std::string::string(asStack_1c,asStack_78);
    writeCurrentPlayingDirectoryPath((CSimAuxiliaryInput *)param_1,iVar3 + -1,asStack_20,asStack_1c)
    ;
    std::string::~string(asStack_1c);
    std::string::~string(asStack_20);
    iVar3 = std::string::find_last_of((char *)asStack_80,0x162068);
    if (iVar3 != -1) {
      uVar8 = std::string::find_last_of((char *)asStack_80,0x162068);
      std::string::erase((uint)asStack_80,uVar8);
    }
  }
  CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::statusPosXY
            ((CAuxIn_CurrentPlayingDirectoryPath *)(param_1 + 0x1600),0,0,1,0xffff);
LAB_000ca518:
  std::string::~string(asStack_80);
  std::string::~string(asStack_7c);
  std::string::~string(asStack_78);
  std::vector<std::string,std::allocator<std::string>>::~vector(avStack_74);
  std::string::~string(asStack_68);
  return;
}

 (GhidraScript)  
