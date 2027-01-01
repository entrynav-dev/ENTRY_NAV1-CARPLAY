===== FUNCTION @ 0014d0bc ===== (GhidraScript)  

/* CAbstractDevice::onDeviceReady() */

void __thiscall CAbstractDevice::onDeviceReady(CAbstractDevice *this)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  uint local_20;
  TSvcBitfield<4> aTStack_1c [7];
  undefined1 local_15;
  uint local_14;
  
  iVar1 = std::vector<Partition,std::allocator<Partition>>::size
                    ((vector<Partition,std::allocator<Partition>> *)(this + 0x14));
  if (iVar1 == 0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,2,"onDeviceReady",0x9f,&DAT_001776a0,"Assert failed: %s","m_partitions.size() > 0"
               );
    }
    else {
      implFBLog(0,2,"virtual void CAbstractDevice::onDeviceReady()",0x9f,&DAT_001776a0,
                "Assert failed: %s","m_partitions.size() > 0");
    }
    fprintf(stderr,"Assert failed at %s, line %d: %s","CDeviceManager.cpp",0x9f,
            "m_partitions.size() > 0");
                    /* WARNING: Subroutine does not return */
    abort();
  }
  iVar1 = std::string::empty();
  if (iVar1 != 0) {
    std::string::operator=((string *)(this + 0xc),(string *)(this + 4));
  }
  uVar2 = std::string::c_str();
  iVar1 = g_utf8_validate(uVar2,0xffffffff,0);
  if (iVar1 == 0) {
    std::string::operator=((string *)(this + 0xc),"Generic device");
  }
  if (fbPrettyFunction == '\0') {
    uVar3 = *(undefined4 *)(this + 0x10);
    uVar2 = std::string::c_str();
    implFBLog(0,4,"onDeviceReady",0xa8,&DAT_001776a0,"handle = %u, label = %s",uVar3,uVar2);
  }
  else {
    uVar3 = *(undefined4 *)(this + 0x10);
    uVar2 = std::string::c_str();
    implFBLog(0,4,"virtual void CAbstractDevice::onDeviceReady()",0xa8,&DAT_001776a0,
              "handle = %u, label = %s",uVar3,uVar2);
  }
  CSimAuxiliaryInput::onDeviceStateChanged(gFBlock,1);
  CSimAuxiliaryInput::onCurrentPlaylistChanged(gFBlock);
  iVar1 = (**(code **)(*(int *)this + 8))(this);
  if (iVar1 != 1) {
    TSvcBitfield<4>::TSvcBitfield(aTStack_1c);
    local_20 = 0;
    iVar1 = (**(code **)(*(int *)this + 8))(this);
    if (iVar1 == 9) {
      local_20 = 4;
    }
    else {
      iVar1 = Info_GetCaps(*(uint *)(this + 0x10),&local_20);
      if (iVar1 != 0) {
        if (fbPrettyFunction == '\0') {
          implFBLog(0,2,"onDeviceReady",0xb8,&DAT_001776a0,"Couldn\'t retrieve A4A caps");
        }
        else {
          implFBLog(0,2,"virtual void CAbstractDevice::onDeviceReady()",0xb8,&DAT_001776a0,
                    "Couldn\'t retrieve A4A caps");
        }
        local_20 = 0;
      }
    }
    if (fbPrettyFunction == '\0') {
      implFBLog(0,4,"onDeviceReady",0xbd,&DAT_001776a0,"____ sending caps: %d",local_20);
    }
    else {
      implFBLog(0,4,"virtual void CAbstractDevice::onDeviceReady()",0xbd,&DAT_001776a0,
                "____ sending caps: %d",local_20);
    }
    for (local_14 = 0; (int)local_14 < 0x20; local_14 = local_14 + 1) {
      local_15 = (byte)(local_20 >> (local_14 & 0xff)) & 1;
      TSvcBitfield<4>::setBit(aTStack_1c,local_14,(bool)local_15);
    }
    CStbAuxiliaryInput::CA4ACaps::setA4ACapsMask
              ((CA4ACaps *)(gFBlock + 0xca8),(TSvcBitfield *)aTStack_1c);
    CStbAuxiliaryInput::CA4ACaps::status((CA4ACaps *)(gFBlock + 0xca8),1,0xffff);
  }
  return;
}

 (GhidraScript)  
