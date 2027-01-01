===== FUNCTION @ 000c7b1c ===== (GhidraScript)  

/* CSimAuxiliaryInput::autoplay() */

void __thiscall CSimAuxiliaryInput::autoplay(CSimAuxiliaryInput *this)

{
  CAbstractDevice *this_00;
  int iVar1;
  undefined4 uVar2;
  CPlaylist *pCVar3;
  int *piVar4;
  code *pcVar5;
  CMetadataQuery aCStack_84 [72];
  CSvcStream aCStack_3c [24];
  string asStack_24 [4];
  string asStack_20 [4];
  string asStack_1c [4];
  undefined4 local_18;
  CPlaylist *local_14;
  
  usbDevice();
  CAbstractDevice::autoplayObjectID();
  this_00 = (CAbstractDevice *)usbDevice();
  iVar1 = CAbstractDevice::getIndexingStatus(this_00);
  if (iVar1 == 3) {
    (**(code **)(*gContentManager + 0x84))(gContentManager,1);
  }
  if (fbPrettyFunction == '\0') {
    uVar2 = std::string::c_str();
    implFBLog(0,4,"autoplay",0x97f,&DAT_00161158,"Autoplaying objectId \'%s\' ...",uVar2);
  }
  else {
    uVar2 = std::string::c_str();
    implFBLog(0,4,"void CSimAuxiliaryInput::autoplay()",0x97f,&DAT_00161158,
              "Autoplaying objectId \'%s\' ...",uVar2);
  }
  iVar1 = std::string::compare((char *)asStack_24);
  if (iVar1 == 0) {
    if (*(int *)(this + 0x1c30) != 0) {
      (**(code **)(**(int **)(this + 0x1c30) + 4))(*(undefined4 *)(this + 0x1c30));
    }
    pCVar3 = operator_new(0x44);
    CPlaylist::CPlaylist(pCVar3);
    *(CPlaylist **)(this + 0x1c30) = pCVar3;
    onCurrentPlaylistChanged(this);
    onTotalTracksChanged(this,0);
  }
  else {
    iVar1 = std::string::empty();
    if (iVar1 == 0) {
      CMetadataQuery::CMetadataQuery(aCStack_84);
      piVar4 = gContentManager;
      pcVar5 = *(code **)(*gContentManager + 0x10);
      std::string::string(asStack_20,asStack_24);
      local_14 = (CPlaylist *)(*pcVar5)(piVar4,asStack_20);
      std::string::~string(asStack_20);
      if (local_14 == (CPlaylist *)0x0) {
        pCVar3 = operator_new(0x44);
        CPlaylist::CPlaylist(pCVar3);
        local_14 = pCVar3;
      }
      CPlaylist::sortPlaylist(local_14,2);
      CMetadataQuery::~CMetadataQuery(aCStack_84);
    }
    else {
      pCVar3 = operator_new(0x44);
      CPlaylist::CPlaylist(pCVar3);
      local_14 = pCVar3;
    }
    iVar1 = CPlaylist::size();
    if (iVar1 == 0) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,3,"autoplay",0x99f,&DAT_00161158,"Autoplay directory empty!");
      }
      else {
        implFBLog(0,3,"void CSimAuxiliaryInput::autoplay()",0x99f,&DAT_00161158,
                  "Autoplay directory empty!");
      }
    }
    if (*(int *)(this + 0x1c30) != 0) {
      (**(code **)(**(int **)(this + 0x1c30) + 4))(*(undefined4 *)(this + 0x1c30));
    }
    *(CPlaylist **)(this + 0x1c30) = local_14;
    setCurrentBrowsingCategory(this,0);
    setCurrentPlaylistCategory(this,0);
    local_18 = 1;
    CSvcStream::CSvcStream(aCStack_3c);
    std::string::string(asStack_1c,asStack_24);
    StreamUtils::writeObjectID(aCStack_3c,asStack_1c);
    std::string::~string(asStack_1c);
    CBufferStream::seek2(aCStack_3c,0,0);
    onCurrentAudioListFilterChanged(this,local_18,aCStack_3c);
    onCurrentPlaylistChanged(this);
    iVar1 = CPlaylist::size();
    onTotalTracksChanged(this,iVar1);
    piVar4 = (int *)usbDevice();
    iVar1 = (**(code **)(*piVar4 + 8))(piVar4);
    if (iVar1 != 1) {
      onRandomChanged(this,0);
    }
    CSvcStream::~CSvcStream(aCStack_3c);
  }
  std::string::~string(asStack_24);
  return;
}

 (GhidraScript)  
