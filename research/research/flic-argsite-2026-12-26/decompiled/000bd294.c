===== FUNCTION @ 000bd294 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnFileMetadataExtracted(std::string const&, std::string const&, std::string
   const&, std::string const&, std::string const&) */

void CSimAuxiliaryInput::MMOnFileMetadataExtracted
               (string *param_1,string *param_2,string *param_3,string *param_4,string *param_5)

{
  bool bVar1;
  string *psVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  string asStack_24 [4];
  allocator aaStack_20 [4];
  string *local_1c;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnFileMetadataExtracted",0x346,&DAT_00161158);
  }
  else {
    implFBLog(0,4,
              "void CSimAuxiliaryInput::MMOnFileMetadataExtracted(const std::string&, const std::string&, const std::string&, const std::string&, const std::string&)"
              ,0x346,&DAT_00161158);
  }
  local_1c = (string *)CPlaylist::getEntry(*(int *)(param_1 + 0x1c30));
  if (local_1c == (string *)0x0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"MMOnFileMetadataExtracted",0x34c,&DAT_00161158,"current track is NULL");
    }
    else {
      implFBLog(0,2,
                "void CSimAuxiliaryInput::MMOnFileMetadataExtracted(const std::string&, const std::string&, const std::string&, const std::string&, const std::string&)"
                ,0x34c,&DAT_00161158,"current track is NULL");
    }
  }
  else {
    if (local_1c == (string *)0x0) {
      std::allocator<char>::allocator();
      std::string::string(asStack_24,"null",aaStack_20);
      std::allocator<char>::~allocator((allocator<char> *)aaStack_20);
    }
    else {
      psVar2 = (string *)CTrackInfo::getObjectID();
      std::string::string(asStack_24,psVar2);
    }
    bVar1 = std::operator!=(asStack_24,param_2);
    if (bVar1) {
      if (fbPrettyFunction == '\0') {
        uVar3 = std::string::c_str();
        uVar4 = std::string::c_str();
        implFBLog(0,3,"MMOnFileMetadataExtracted",0x353,&DAT_00161158,
                  "track mismatch - curent track: %s, metadata for track: %s",uVar3,uVar4);
      }
      else {
        uVar3 = std::string::c_str();
        uVar4 = std::string::c_str();
        implFBLog(0,3,
                  "void CSimAuxiliaryInput::MMOnFileMetadataExtracted(const std::string&, const std::string&, const std::string&, const std::string&, const std::string&)"
                  ,0x353,&DAT_00161158,"track mismatch - curent track: %s, metadata for track: %s",
                  uVar3,uVar4);
      }
    }
    else {
      if (fbPrettyFunction == '\0') {
        uVar3 = std::string::c_str();
        uVar4 = std::string::c_str();
        uVar5 = std::string::c_str();
        uVar6 = std::string::c_str();
        implFBLog(0,4,"MMOnFileMetadataExtracted",0x359,&DAT_00161158,
                  "Extracted metadata: title = \'%s\', artist = \'%s\', album = \'%s\', genre = \'%s\'"
                  ,uVar3,uVar4,uVar5,uVar6);
      }
      else {
        uVar3 = std::string::c_str();
        uVar4 = std::string::c_str();
        uVar5 = std::string::c_str();
        uVar6 = std::string::c_str();
        implFBLog(0,4,
                  "void CSimAuxiliaryInput::MMOnFileMetadataExtracted(const std::string&, const std::string&, const std::string&, const std::string&, const std::string&)"
                  ,0x359,&DAT_00161158,
                  "Extracted metadata: title = \'%s\', artist = \'%s\', album = \'%s\', genre = \'%s\'"
                  ,uVar3,uVar4,uVar5,uVar6);
      }
      CTrackInfo::setArtist(local_1c);
      CTrackInfo::setGenre(local_1c);
      CTrackInfo::setAlbum(local_1c);
      CTrackInfo::setTitle(local_1c);
      reportNewTrackInfo((CSimAuxiliaryInput *)param_1,(CTrackInfo *)local_1c,(CTrackInfo *)0x0,
                         (CTrackInfo *)0x0);
    }
    std::string::~string(asStack_24);
  }
  return;
}

 (GhidraScript)  
