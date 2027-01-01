===== FUNCTION @ 0014cd98 ===== (GhidraScript)  

/* CAbstractDevice::onDeviceLabelExtracted(std::string const&) */

void __thiscall CAbstractDevice::onDeviceLabelExtracted(CAbstractDevice *this,string *param_1)

{
  char cVar1;
  undefined4 uVar2;
  int iVar3;
  string *psVar4;
  
  if (fbPrettyFunction == '\0') {
    uVar2 = std::string::c_str();
    implFBLog(0,4,"onDeviceLabelExtracted",0x85,&DAT_001776a0,&DAT_001776c8,uVar2);
  }
  else {
    uVar2 = std::string::c_str();
    implFBLog(0,4,"virtual void CAbstractDevice::onDeviceLabelExtracted(const std::string&)",0x85,
              &DAT_001776a0,&DAT_001776c8,uVar2);
  }
  iVar3 = (**(code **)(*(int *)this + 8))(this);
  if (iVar3 == 1) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"onDeviceLabelExtracted",0x88,&DAT_001776a0,"Assert failed: %s",
                "type() != MMDevice_Apple");
    }
    else {
      implFBLog(0,2,"virtual void CAbstractDevice::onDeviceLabelExtracted(const std::string&)",0x88,
                &DAT_001776a0,"Assert failed: %s","type() != MMDevice_Apple");
    }
    fprintf(stderr,"Assert failed at %s, line %d: %s","CDeviceManager.cpp",0x88,
            "type() != MMDevice_Apple");
                    /* WARNING: Subroutine does not return */
    abort();
  }
  cVar1 = std::string::empty();
  if (cVar1 == '\x01') {
    psVar4 = (string *)model(this);
    std::string::operator=((string *)(this + 0xc),psVar4);
  }
  else {
    std::string::operator=((string *)(this + 0xc),param_1);
  }
  return;
}

 (GhidraScript)  
