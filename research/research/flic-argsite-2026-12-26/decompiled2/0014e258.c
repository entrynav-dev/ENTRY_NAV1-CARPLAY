===== FUNCTION @ 0014e258 ===== (GhidraScript)  

/* CDeviceManager::extractDeviceLabelAsync() */

void __thiscall CDeviceManager::extractDeviceLabelAsync(CDeviceManager *this)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  if (*(int *)(this + 0xc) == 0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"extractDeviceLabelAsync",0x3c1,&DAT_001776a0,"Assert failed: %s",
                "m_device != NULL");
    }
    else {
      implFBLog(0,2,"void CDeviceManager::extractDeviceLabelAsync()",0x3c1,&DAT_001776a0,
                "Assert failed: %s","m_device != NULL");
    }
    fprintf(stderr,"Assert failed at %s, line %d: %s","CDeviceManager.cpp",0x3c1,"m_device != NULL")
    ;
                    /* WARNING: Subroutine does not return */
    abort();
  }
  if (fbPrettyFunction == '\0') {
    uVar1 = CAbstractDevice::handle(*(CAbstractDevice **)(this + 0xc));
    implFBLog(0,4,"extractDeviceLabelAsync",0x3c3,&DAT_001776a0,"extracting label for device %u...",
              uVar1);
  }
  else {
    uVar1 = CAbstractDevice::handle(*(CAbstractDevice **)(this + 0xc));
    implFBLog(0,4,"void CDeviceManager::extractDeviceLabelAsync()",0x3c3,&DAT_001776a0,
              "extracting label for device %u...",uVar1);
  }
  uVar2 = *(undefined4 *)(this + 8);
  uVar1 = CAbstractDevice::handle(*(CAbstractDevice **)(this + 0xc));
  FUN_0014c29c(uVar2,uVar1,cb_device_label,*(undefined4 *)(this + 0xc));
  return;
}

 (GhidraScript)  
