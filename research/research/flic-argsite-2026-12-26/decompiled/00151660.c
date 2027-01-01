===== FUNCTION @ 00151660 ===== (GhidraScript)  

/* CDeviceManager::decodeLabel(std::string) */

CDeviceManager * __thiscall CDeviceManager::decodeLabel(CDeviceManager *this,string *param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  char *pcVar4;
  
  iVar1 = CSimAuxiliaryInput::getSystemLanguage(gFBlock);
  std::string::string((string *)this,param_2);
  if (iVar1 == 0xff) {
    uVar2 = std::string::c_str();
    uVar3 = std::string::size();
    iVar1 = g_utf8_validate(uVar2,uVar3,0);
    if (iVar1 == 1) {
      std::string::operator=((string *)this,param_2);
      if (fbPrettyFunction == '\0') {
        uVar2 = std::string::c_str();
        implFBLog(0,3,"decodeLabel",0x5d8,&DAT_001776a0,
                  "HMI language not retrieved yet, but label seems to be valid UTF8. Returning %s",
                  uVar2);
      }
      else {
        uVar2 = std::string::c_str();
        implFBLog(0,3,"static std::string CDeviceManager::decodeLabel(std::string)",0x5d8,
                  &DAT_001776a0,
                  "HMI language not retrieved yet, but label seems to be valid UTF8. Returning %s",
                  uVar2);
      }
    }
    else {
      std::string::operator=((string *)this,"Generic device");
      if (fbPrettyFunction == '\0') {
        uVar2 = std::string::c_str();
        implFBLog(0,3,"decodeLabel",0x5dd,&DAT_001776a0,
                  "HMI language not retrieved yet. Sending placeholder %s",uVar2);
      }
      else {
        uVar2 = std::string::c_str();
        implFBLog(0,3,"static std::string CDeviceManager::decodeLabel(std::string)",0x5dd,
                  &DAT_001776a0,"HMI language not retrieved yet. Sending placeholder %s",uVar2);
      }
    }
  }
  else {
    uVar2 = std::string::c_str();
    uVar3 = std::string::size();
    pcVar4 = (char *)guess_and_convert_string_by_prio(uVar2,uVar3,iVar1);
    if (pcVar4 == (char *)0x0) {
      std::string::operator=((string *)this,param_2);
    }
    else {
      std::string::operator=((string *)this,pcVar4);
      g_free(pcVar4);
    }
  }
  return this;
}

 (GhidraScript)  
INFO  REPORT: Save succeeded for processed file: /vmostAuxInUSB (HeadlessAnalyzer)  
