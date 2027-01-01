
/* X11WindowSystem::allocatePlatformSurface(Surface*) */

void __thiscall X11WindowSystem::allocatePlatformSurface(X11WindowSystem *this,Surface *param_1)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  ulong uVar7;
  int iVar8;
  int *piVar9;
  int iVar10;
  allocator *paVar11;
  LogMessageBuffer aLStack_4c [8];
  int local_44;
  int local_40;
  int local_3c [4];
  allocator aaStack_2c [4];
  allocator aaStack_28 [4];
  allocator aaStack_24 [8];
  
  iVar10 = DAT_00023614 + 0x232ec;
  LogMessageBuffer::LogMessageBuffer(aLStack_4c);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_3c,(char *)(DAT_00023618 + 0x23314),aaStack_24);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_0002361c + 0x23324));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
  Log::debug(pLVar2,pvVar4,(string *)local_3c,psVar6);
  paVar11 = *(allocator **)(iVar10 + DAT_00023620);
  if ((allocator *)(local_3c[0] + -0xc) != paVar11) {
    if (*(int *)(iVar10 + DAT_00023634) == 0) {
      iVar8 = *(int *)(local_3c[0] + -4);
      *(int *)(local_3c[0] + -4) = iVar8 + -1;
    }
    else {
      piVar9 = (int *)(local_3c[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar8 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_3c[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
  if (*(int *)(param_1 + 0x6c) == 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_4c);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_40,(char *)(DAT_0002362c + 0x23428),aaStack_28);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_00023630 + 0x23438));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
    Log::debug(pLVar2,pvVar4,(string *)&local_40,psVar6);
    if (paVar11 != (allocator *)(local_40 + -0xc)) {
      if (*(int *)(iVar10 + DAT_00023634) == 0) {
        iVar8 = *(int *)(local_40 + -4);
        *(int *)(local_40 + -4) = iVar8 + -1;
      }
      else {
        piVar9 = (int *)(local_40 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar8 = *piVar9;
          bVar1 = (bool)hasExclusiveAccess(piVar9);
        } while (!bVar1);
        *piVar9 = iVar8 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar8 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_40 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
    uVar7 = *(ulong *)(param_1 + 0x7c);
    if (param_1[0x88] == (Surface)0x0) {
      uVar7 = 0xffffffff;
    }
    NewWindow(this,param_1,uVar7);
    uVar7 = *(ulong *)(param_1 + 0x7c);
    if (param_1[0x88] == (Surface)0x0) {
      uVar7 = 0xffffffff;
    }
    MapWindow(this,uVar7);
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_4c);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_44,(char *)(DAT_00023624 + 0x233a4),aaStack_2c);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_00023628 + 0x233b4));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
  Log::debug(pLVar2,pvVar4,(string *)&local_44,psVar6);
  if (paVar11 != (allocator *)(local_44 + -0xc)) {
    if (*(int *)(iVar10 + DAT_00023634) == 0) {
      iVar10 = *(int *)(local_44 + -4);
      *(int *)(local_44 + -4) = iVar10 + -1;
    }
    else {
      piVar9 = (int *)(local_44 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar10 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar10 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_44 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
  return;
}

 (GhidraScript)  