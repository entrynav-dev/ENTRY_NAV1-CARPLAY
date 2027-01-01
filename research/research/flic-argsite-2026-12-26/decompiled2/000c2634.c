===== FUNCTION @ 000c2634 ===== (GhidraScript)  

/* CSimAuxiliaryInput::onCurrentTrackChanged(int) */

undefined4 __thiscall
CSimAuxiliaryInput::onCurrentTrackChanged(CSimAuxiliaryInput *this,int param_1)

{
  int *piVar1;
  int iVar2;
  undefined4 uVar3;
  
  piVar1 = (int *)usbDevice();
  iVar2 = (**(code **)(*piVar1 + 8))(piVar1);
  if (iVar2 == 1) {
    uVar3 = 1;
  }
  else {
    CStbAuxiliaryInput::CTrackInformation::setCurrentRelativeTrackPosition
              ((CTrackInformation *)(this + 0x6a0),param_1 + 1);
    uVar3 = CStbAuxiliaryInput::CTrackInformation::status
                      ((CTrackInformation *)(this + 0x6a0),1,0xffff);
  }
  return uVar3;
}

 (GhidraScript)  
