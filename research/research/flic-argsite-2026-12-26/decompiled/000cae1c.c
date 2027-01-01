===== FUNCTION @ 000cae1c ===== (GhidraScript)  

/* CSimAuxiliaryInput::reportNewTrackInfo(CTrackInfo*, CTrackInfo*, CTrackInfo*) */

undefined4 __thiscall
CSimAuxiliaryInput::reportNewTrackInfo
          (CSimAuxiliaryInput *this,CTrackInfo *param_1,CTrackInfo *param_2,CTrackInfo *param_3)

{
  bool bVar1;
  undefined4 uVar2;
  CTrackInfo *pCVar3;
  string *psVar4;
  int iVar5;
  int *piVar6;
  char *pcVar7;
  int iVar8;
  CTrackInfo *local_e8;
  CTrackInfo *local_e4;
  TString<unsigned_short> aTStack_d4 [4];
  CSvcStream aCStack_d0 [24];
  TString<unsigned_short> aTStack_b8 [4];
  CSvcStream aCStack_b4 [24];
  CTrackInfo aCStack_9c [24];
  uint local_84;
  TSvcBitfield<4> aTStack_80 [4];
  CBufferStream aCStack_7c [24];
  CSvcStream aCStack_64 [24];
  CSvcStream aCStack_4c [24];
  string asStack_34 [4];
  string asStack_30 [4];
  TString<char> aTStack_2c [4];
  string asStack_28 [4];
  TString<char> aTStack_24 [4];
  CTrackInfo *local_20;
  CTrackInfo *local_1c;
  CTrackInfo *local_18;
  byte local_11;
  
  if (fbPrettyFunction == '\0') {
    uVar2 = implFBLog(0,4,"reportNewTrackInfo",0xb8c,&DAT_00161158);
  }
  else {
    uVar2 = implFBLog(0,4,
                      "void CSimAuxiliaryInput::reportNewTrackInfo(CTrackInfo*, CTrackInfo*, CTrackInfo*)"
                      ,0xb8c,&DAT_00161158);
  }
  local_e8 = param_3;
  local_e4 = param_2;
  if (param_1 != (CTrackInfo *)0x0) {
    local_11 = 0;
    pCVar3 = operator_new(0xd4);
    CTrackInfo::CTrackInfo(pCVar3,param_1);
    local_18 = pCVar3;
    fixTrackReporting(this,pCVar3);
    CSvcStream::CSvcStream(aCStack_4c);
    psVar4 = (string *)CTrackInfo::getObjectID();
    std::string::string(asStack_34,psVar4);
    StreamUtils::writeObjectID(aCStack_4c,asStack_34);
    std::string::~string(asStack_34);
    CStbAuxiliaryInput::CAuxIn_MediaPosition::setAuxIn_ObjectID
              ((CAuxIn_MediaPosition *)(this + 0x13f4),aCStack_4c);
    CStbAuxiliaryInput::CAuxIn_MediaPosition::status
              ((CAuxIn_MediaPosition *)(this + 0x13f4),1,0xffff);
    CSvcStream::CSvcStream(aCStack_64);
    CStbAuxiliaryInput::CAuxIn_MetaDataResultConfig::getAuxIn_ResultData();
    iVar5 = CStbAuxiliaryInput::CStringParameterMaxLength::getMaxLength
                      ((CStringParameterMaxLength *)(this + 0x740));
    StreamUtils::writeTrackToStream((IStream *)aCStack_64,local_18,aCStack_7c,iVar5);
    CStbAuxiliaryInput::CAuxIn_CurrentAudioFileInfo::setAuxIn_RelativeObjectPosition
              ((CAuxIn_CurrentAudioFileInfo *)(this + 0x163c),
               (short)*(undefined4 *)(this + 0x1c34) + 1);
    CStbAuxiliaryInput::CAuxIn_CurrentAudioFileInfo::setAuxIn_ResultData
              ((CAuxIn_CurrentAudioFileInfo *)(this + 0x163c),(CSvcStream *)aCStack_7c);
    CStbAuxiliaryInput::CAuxIn_CurrentAudioFileInfo::setAuxIn_AudioMediaData
              ((CAuxIn_CurrentAudioFileInfo *)(this + 0x163c),aCStack_64);
    CSvcFunctionStub::setModified((bool)((char)this + '<'));
    CStbAuxiliaryInput::CAuxIn_CurrentAudioFileInfo::status
              ((CAuxIn_CurrentAudioFileInfo *)(this + 0x163c),1,0xffff);
    piVar6 = (int *)usbDevice();
    iVar5 = (**(code **)(*piVar6 + 8))(piVar6);
    if (iVar5 == 1) {
      if (((*(int *)(this + 0x1c34) < 0) ||
          (iVar5 = (**(code **)(**(int **)(this + 0x1c44) + 0xc))(*(undefined4 *)(this + 0x1c44)),
          iVar5 == 0)) ||
         (iVar8 = *(int *)(this + 0x1c34),
         iVar5 = (**(code **)(**(int **)(this + 0x1c44) + 0x58))(*(undefined4 *)(this + 0x1c44)),
         iVar5 <= iVar8)) {
        bVar1 = false;
      }
      else {
        bVar1 = true;
      }
      if (bVar1) {
        pCVar3 = (CTrackInfo *)
                 (**(code **)(**(int **)(this + 0x1c44) + 0x5c))
                           (*(undefined4 *)(this + 0x1c44),*(undefined4 *)(this + 0x1c34));
        AP::CTrackInfo::CTrackInfo(aCStack_9c,pCVar3);
        if ((local_84 & 4) != 0) {
          local_11 = 1;
        }
        AP::CTrackInfo::~CTrackInfo(aCStack_9c);
      }
    }
    else if ((*(int *)(this + 0x1c10) == 1) || (*(int *)(this + 0x1c10) == 2)) {
      local_11 = 1;
      if ((*(int *)(this + 0x1c30) == 0) ||
         ((iVar5 = CPlaylist::size(), iVar5 == 0 ||
          (iVar5 = CPlaylist::getRandomStatus(), iVar5 == 0)))) {
        bVar1 = false;
      }
      else {
        bVar1 = true;
      }
      if (bVar1) {
        CPlaylist::setRandomStatus(SUB41(*(undefined4 *)(this + 0x1c30),0),0);
        if (param_3 != (CTrackInfo *)0x0) {
          iVar5 = *(int *)(this + 0x1c30);
          CPlaylist::getNextEntry(*(int *)(this + 0x1c30),SUB41(*(undefined4 *)(this + 0x1c34),0));
          local_e8 = (CTrackInfo *)CPlaylist::getEntry(iVar5);
        }
        if (param_2 != (CTrackInfo *)0x0) {
          iVar5 = *(int *)(this + 0x1c30);
          CPlaylist::getPrevEntry(*(int *)(this + 0x1c30));
          local_e4 = (CTrackInfo *)CPlaylist::getEntry(iVar5);
        }
      }
    }
    TSvcBitfield<4>::TSvcBitfield(aTStack_80);
    TSvcBitfield<4>::setBit(aTStack_80,0,(bool)(local_11 ^ 1));
    CStbAuxiliaryInput::CAuxPlayerCapabilities::setAuxPlayerCapabilities
              ((CAuxPlayerCapabilities *)(this + 0x7e0),(TSvcBitfield *)aTStack_80);
    CSvcFunctionStub::setModified((bool)((char)this + -0x20));
    CStbAuxiliaryInput::CAuxPlayerCapabilities::status
              ((CAuxPlayerCapabilities *)(this + 0x7e0),1,0xffff);
    pCVar3 = local_18;
    if (local_18 != (CTrackInfo *)0x0) {
      CTrackInfo::~CTrackInfo(local_18);
      operator_delete(pCVar3);
    }
    CSvcStream::~CSvcStream((CSvcStream *)aCStack_7c);
    CSvcStream::~CSvcStream(aCStack_64);
    uVar2 = CSvcStream::~CSvcStream(aCStack_4c);
  }
  if (local_e8 != (CTrackInfo *)0x0) {
    pCVar3 = operator_new(0xd4);
    CTrackInfo::CTrackInfo(pCVar3,local_e8);
    local_1c = pCVar3;
    fixTrackReporting(this,pCVar3);
    CSvcStream::CSvcStream(aCStack_b4);
    psVar4 = (string *)CTrackInfo::getObjectID();
    std::string::string(asStack_30,psVar4);
    StreamUtils::writeObjectID(aCStack_b4,asStack_30);
    std::string::~string(asStack_30);
    TString<unsigned_short>::TString(aTStack_b8);
    CTrackInfo::getTitle();
    uVar2 = std::string::c_str();
    iVar5 = g_utf8_validate(uVar2,0xffffffff,0);
    if (iVar5 != 0) {
      CTrackInfo::getTitle();
      pcVar7 = (char *)std::string::c_str();
      TString<char>::TString(aTStack_2c,pcVar7);
      UTF8ToUnicode((TString *)aTStack_2c,(TString *)aTStack_b8);
      TString<char>::~TString(aTStack_2c);
    }
    CStbAuxiliaryInput::CAuxIn_NextTrackPosition::setAuxIn_ObjectID
              ((CAuxIn_NextTrackPosition *)(this + 0x12f4),aCStack_b4);
    CStbAuxiliaryInput::CAuxIn_NextTrackPosition::setAuxIn_ObjectName
              ((CAuxIn_NextTrackPosition *)(this + 0x12f4),(TString *)aTStack_b8);
    CStbAuxiliaryInput::CAuxIn_NextTrackPosition::setAuxIn_ObjectProgress
              ((CAuxIn_NextTrackPosition *)(this + 0x12f4),'d');
    CStbAuxiliaryInput::CAuxIn_NextTrackPosition::status
              ((CAuxIn_NextTrackPosition *)(this + 0x12f4),1,0xffff);
    pCVar3 = local_1c;
    if (local_1c != (CTrackInfo *)0x0) {
      CTrackInfo::~CTrackInfo(local_1c);
      operator_delete(pCVar3);
    }
    TString<unsigned_short>::~TString(aTStack_b8);
    uVar2 = CSvcStream::~CSvcStream(aCStack_b4);
  }
  if (local_e4 != (CTrackInfo *)0x0) {
    pCVar3 = operator_new(0xd4);
    CTrackInfo::CTrackInfo(pCVar3,local_e4);
    local_20 = pCVar3;
    fixTrackReporting(this,pCVar3);
    CSvcStream::CSvcStream(aCStack_d0);
    psVar4 = (string *)CTrackInfo::getObjectID();
    std::string::string(asStack_28,psVar4);
    StreamUtils::writeObjectID(aCStack_d0,asStack_28);
    std::string::~string(asStack_28);
    TString<unsigned_short>::TString(aTStack_d4);
    CTrackInfo::getTitle();
    uVar2 = std::string::c_str();
    iVar5 = g_utf8_validate(uVar2,0xffffffff,0);
    if (iVar5 != 0) {
      CTrackInfo::getTitle();
      pcVar7 = (char *)std::string::c_str();
      TString<char>::TString(aTStack_24,pcVar7);
      UTF8ToUnicode((TString *)aTStack_24,(TString *)aTStack_d4);
      TString<char>::~TString(aTStack_24);
    }
    CStbAuxiliaryInput::CAuxIn_PreviousTrackPosition::setAuxIn_ObjectID
              ((CAuxIn_PreviousTrackPosition *)(this + 0x1344),aCStack_d0);
    CStbAuxiliaryInput::CAuxIn_PreviousTrackPosition::setAuxIn_ObjectName
              ((CAuxIn_PreviousTrackPosition *)(this + 0x1344),(TString *)aTStack_d4);
    CStbAuxiliaryInput::CAuxIn_PreviousTrackPosition::setAuxIn_ObjectProgress
              ((CAuxIn_PreviousTrackPosition *)(this + 0x1344),'d');
    CStbAuxiliaryInput::CAuxIn_PreviousTrackPosition::status
              ((CAuxIn_PreviousTrackPosition *)(this + 0x1344),1,0xffff);
    pCVar3 = local_20;
    if (local_20 != (CTrackInfo *)0x0) {
      CTrackInfo::~CTrackInfo(local_20);
      operator_delete(pCVar3);
    }
    TString<unsigned_short>::~TString(aTStack_d4);
    uVar2 = CSvcStream::~CSvcStream(aCStack_d0);
  }
  return uVar2;
}

 (GhidraScript)  
