===== FUNCTION @ 000cb824 ===== (GhidraScript)  

/* CSimAuxiliaryInput::writeCurrentPlayingDirectoryPath(int, std::string, std::string) */

void __thiscall
CSimAuxiliaryInput::writeCurrentPlayingDirectoryPath
          (CSimAuxiliaryInput *this,uint param_1,string *param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  char *pcVar3;
  CSvcStream aCStack_2c [24];
  TString<unsigned_short> aTStack_14 [4];
  TString<char> aTStack_10 [4];
  string asStack_c [4];
  
  TString<unsigned_short>::TString(aTStack_14);
  uVar1 = std::string::c_str();
  iVar2 = g_utf8_validate(uVar1,0xffffffff,0,uVar1,param_4);
  if (iVar2 != 0) {
    pcVar3 = (char *)std::string::c_str();
    TString<char>::TString(aTStack_10,pcVar3);
    UTF8ToUnicode((TString *)aTStack_10,(TString *)aTStack_14);
    TString<char>::~TString(aTStack_10);
  }
  CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setAuxIn_ObjectName
            ((CAuxIn_CurrentPlayingDirectoryPath *)(this + 0x1600),param_1,(TString *)aTStack_14);
  CSvcStream::CSvcStream(aCStack_2c);
  std::string::string(asStack_c,param_3);
  StreamUtils::writeObjectID(aCStack_2c,asStack_c);
  std::string::~string(asStack_c);
  CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setAuxIn_ObjectID
            ((CAuxIn_CurrentPlayingDirectoryPath *)(this + 0x1600),param_1,aCStack_2c);
  CSvcStream::~CSvcStream(aCStack_2c);
  TString<unsigned_short>::~TString(aTStack_14);
  return;
}

 (GhidraScript)  
