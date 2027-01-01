===== FUNCTION @ 000be2e8 ===== (GhidraScript)  

/* CSimAuxiliaryInput::MMOnTrackDisplayUpdate(AP::CTrackInfo const&, std::string const&, std::string
   const&, int, int) */

void __thiscall
CSimAuxiliaryInput::MMOnTrackDisplayUpdate
          (CSimAuxiliaryInput *this,CTrackInfo *param_1,string *param_2,string *param_3,int param_4,
          int param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 uVar7;
  int iVar8;
  undefined4 uVar9;
  CTrackInfo aCStack_2b0 [212];
  CTrackInfo aCStack_1dc [212];
  CTrackInfo aCStack_108 [212];
  string asStack_34 [4];
  uint local_30;
  uint local_2c;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnTrackDisplayUpdate",0x40b,&DAT_00161158,"trackIndex = %d, numTracks = %d",
              param_4,param_5);
  }
  else {
    implFBLog(0,4,
              "void CSimAuxiliaryInput::MMOnTrackDisplayUpdate(const AP::CTrackInfo&, const std::string&, const std::string&, int, int)"
              ,0x40b,&DAT_00161158,"trackIndex = %d, numTracks = %d",param_4,param_5);
  }
  if (fbPrettyFunction == '\0') {
    uVar1 = std::string::c_str();
    uVar2 = std::string::c_str();
    uVar3 = std::string::c_str();
    uVar4 = std::string::c_str();
    uVar5 = std::string::c_str();
    uVar9 = *(undefined4 *)(param_1 + 0x14);
    uVar6 = std::string::c_str();
    uVar7 = std::string::c_str();
    implFBLog(0,4,"MMOnTrackDisplayUpdate",0x40f,&DAT_00161158,
              "objectId = %s, title = %s, artist = %s, album = %s, genre = %s, duration = %d, prevTitle = %s, nextTitle = %s"
              ,uVar1,uVar2,uVar3,uVar4,uVar5,uVar9,uVar6,uVar7);
  }
  else {
    uVar1 = std::string::c_str();
    uVar2 = std::string::c_str();
    uVar3 = std::string::c_str();
    uVar4 = std::string::c_str();
    uVar5 = std::string::c_str();
    uVar9 = *(undefined4 *)(param_1 + 0x14);
    uVar6 = std::string::c_str();
    uVar7 = std::string::c_str();
    implFBLog(0,4,
              "void CSimAuxiliaryInput::MMOnTrackDisplayUpdate(const AP::CTrackInfo&, const std::string&, const std::string&, int, int)"
              ,0x40f,&DAT_00161158,
              "objectId = %s, title = %s, artist = %s, album = %s, genre = %s, duration = %d, prevTitle = %s, nextTitle = %s"
              ,uVar1,uVar2,uVar3,uVar4,uVar5,uVar9,uVar6,uVar7);
  }
  CStbAuxiliaryInput::CTrackInformation::setCurrentRelativeTrackPosition
            ((CTrackInformation *)(this + 0x6a0),param_4 + 1);
  CStbAuxiliaryInput::CTrackInformation::setCurrentNumberTracks
            ((CTrackInformation *)(this + 0x6a0),param_5);
  CStbAuxiliaryInput::CTrackInformation::status((CTrackInformation *)(this + 0x6a0),1,0xffff);
  CTrackInfo::CTrackInfo(aCStack_108);
  CTrackInfo::setTitle((string *)aCStack_108);
  CTrackInfo::setArtist((string *)aCStack_108);
  CTrackInfo::setAlbum((string *)aCStack_108);
  CTrackInfo::setGenre((string *)aCStack_108);
  CTrackInfo::setPlayTime((ulong)aCStack_108);
  uVar1 = (**(code **)(**(int **)(this + 0x1c44) + 8))(*(undefined4 *)(this + 0x1c44));
  string_printf((char *)asStack_34,"apple://%lu#%d",uVar1,param_4);
  CTrackInfo::setURL((string *)aCStack_108);
  CTrackInfo::setObjectID((string *)aCStack_108);
  CTrackInfo::setTitleID((string *)aCStack_108);
  CTrackInfo::CTrackInfo(aCStack_1dc);
  CTrackInfo::setTitle((string *)aCStack_1dc);
  CTrackInfo::CTrackInfo(aCStack_2b0);
  CTrackInfo::setTitle((string *)aCStack_2b0);
  reportNewTrackInfo(this,aCStack_108,aCStack_1dc,aCStack_2b0);
  iVar8 = (**(code **)(**(int **)(this + 0x1c44) + 0x48))(*(undefined4 *)(this + 0x1c44));
  local_2c = iVar8 * 1000;
  local_30 = *(int *)(param_1 + 0x14) * 1000;
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"MMOnTrackDisplayUpdate",0x42e,&DAT_00161158,"set track time: %u/%u",local_2c,
              local_30);
  }
  else {
    implFBLog(0,4,
              "void CSimAuxiliaryInput::MMOnTrackDisplayUpdate(const AP::CTrackInfo&, const std::string&, const std::string&, int, int)"
              ,0x42e,&DAT_00161158,"set track time: %u/%u",local_2c,local_30);
  }
  CStbAuxiliaryInput::CAuxIn_TrackTime::setCurrentTrackTime
            ((CAuxIn_TrackTime *)(this + 0x1288),local_2c);
  CStbAuxiliaryInput::CAuxIn_TrackTime::setTotalTrackTime
            ((CAuxIn_TrackTime *)(this + 0x1288),local_30);
  CStbAuxiliaryInput::CAuxIn_TrackTime::statusPosX((CAuxIn_TrackTime *)(this + 0x1288),0,1,0xffff);
  CTrackInfo::~CTrackInfo(aCStack_2b0);
  CTrackInfo::~CTrackInfo(aCStack_1dc);
  std::string::~string(asStack_34);
  CTrackInfo::~CTrackInfo(aCStack_108);
  return;
}

 (GhidraScript)  
