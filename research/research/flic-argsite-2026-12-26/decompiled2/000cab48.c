===== FUNCTION @ 000cab48 ===== (GhidraScript)  

/* CSimAuxiliaryInput::fixTrackReporting(CTrackInfo*) */

undefined4 __thiscall
CSimAuxiliaryInput::fixTrackReporting(CSimAuxiliaryInput *this,CTrackInfo *param_1)

{
  char *pcVar1;
  int iVar2;
  undefined4 uVar3;
  string asStack_28 [4];
  allocator aaStack_24 [4];
  string asStack_20 [4];
  allocator aaStack_1c [4];
  string asStack_18 [4];
  allocator aaStack_14 [4];
  string asStack_10 [4];
  allocator aaStack_c [4];
  
  pcVar1 = (char *)CTrackInfo::getArtist();
  iVar2 = std::string::find(pcVar1,0x16252c);
  if (iVar2 != -1) {
    std::allocator<char>::allocator();
    std::string::string(asStack_28,"",aaStack_24);
    CTrackInfo::setArtist((string *)param_1);
    std::string::~string(asStack_28);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_24);
  }
  pcVar1 = (char *)CTrackInfo::getAlbum();
  iVar2 = std::string::find(pcVar1,0x16252c);
  if (iVar2 != -1) {
    std::allocator<char>::allocator();
    std::string::string(asStack_20,"",aaStack_1c);
    CTrackInfo::setAlbum((string *)param_1);
    std::string::~string(asStack_20);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_1c);
  }
  pcVar1 = (char *)CTrackInfo::getGenre();
  iVar2 = std::string::find(pcVar1,0x16252c);
  if (iVar2 != -1) {
    std::allocator<char>::allocator();
    std::string::string(asStack_18,"",aaStack_14);
    CTrackInfo::setGenre((string *)param_1);
    std::string::~string(asStack_18);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_14);
  }
  pcVar1 = (char *)CTrackInfo::getComposer();
  iVar2 = std::string::find(pcVar1,0x16252c);
  if (iVar2 == -1) {
    uVar3 = 0xffffffff;
  }
  else {
    std::allocator<char>::allocator();
    std::string::string(asStack_10,"",aaStack_c);
    CTrackInfo::setComposer((string *)param_1);
    std::string::~string(asStack_10);
    uVar3 = std::allocator<char>::~allocator((allocator<char> *)aaStack_c);
  }
  return uVar3;
}

 (GhidraScript)  
