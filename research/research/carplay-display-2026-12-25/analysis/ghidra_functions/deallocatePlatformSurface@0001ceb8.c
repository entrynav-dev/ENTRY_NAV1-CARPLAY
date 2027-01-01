
/* X11WindowSystem::deallocatePlatformSurface(Surface*) */

void __thiscall X11WindowSystem::deallocatePlatformSurface(X11WindowSystem *this,Surface *param_1)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  int *piVar7;
  int iVar8;
  int iVar9;
  allocator *paVar10;
  int iVar11;
  LogMessageBuffer aLStack_4c [8];
  int local_44;
  int local_40;
  int local_3c [4];
  allocator aaStack_2c [4];
  allocator aaStack_28 [4];
  allocator aaStack_24 [4];
  
  iVar9 = DAT_0001d228 + 0x1ced8;
  LogMessageBuffer::LogMessageBuffer(aLStack_4c);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_3c,(char *)(DAT_0001d22c + 0x1cf00),aaStack_24);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_0001d230 + 0x1cf10));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
  Log::debug(pLVar2,pvVar4,(string *)local_3c,psVar6);
  paVar10 = *(allocator **)(iVar9 + DAT_0001d234);
  if ((allocator *)(local_3c[0] + -0xc) != paVar10) {
    if (*(int *)(iVar9 + DAT_0001d248) == 0) {
      iVar11 = *(int *)(local_3c[0] + -4);
      *(int *)(local_3c[0] + -4) = iVar11 + -1;
    }
    else {
      piVar7 = (int *)(local_3c[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar11 = *piVar7;
        bVar1 = (bool)hasExclusiveAccess(piVar7);
      } while (!bVar1);
      *piVar7 = iVar11 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar11 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_3c[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
  iVar11 = *(int *)(param_1 + 0x6c);
  if (iVar11 != 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_4c);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_40,(char *)(DAT_0001d238 + 0x1cf90),aaStack_28);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_0001d23c + 0x1cfa0));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
    Log::debug(pLVar2,pvVar4,(string *)&local_40,psVar6);
    if (paVar10 != (allocator *)(local_40 + -0xc)) {
      if (*(int *)(iVar9 + DAT_0001d248) == 0) {
        iVar8 = *(int *)(local_40 + -4);
        *(int *)(local_40 + -4) = iVar8 + -1;
      }
      else {
        piVar7 = (int *)(local_40 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar8 = *piVar7;
          bVar1 = (bool)hasExclusiveAccess(piVar7);
        } while (!bVar1);
        *piVar7 = iVar8 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar8 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_40 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
    piVar7 = (int *)(**(code **)(**(int **)(this + 0x120) + 0x40))();
    (**(code **)(*piVar7 + 0x14))(piVar7,param_1);
    if (*(int *)(iVar11 + 0xc) != 0) {
      XFreePixmap(*(undefined4 *)(this + 0x6c));
    }
    param_1[8] = (Surface)0x1;
    if (*(int **)(param_1 + 0x6c) != (int *)0x0) {
      (**(code **)(**(int **)(param_1 + 0x6c) + 4))();
    }
    *(undefined4 *)(param_1 + 0x6c) = 0;
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_4c);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_44,(char *)(DAT_0001d240 + 0x1d060),aaStack_2c);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_4c,(char *)(DAT_0001d244 + 0x1d070));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_4c);
  Log::debug(pLVar2,pvVar4,(string *)&local_44,psVar6);
  if (paVar10 != (allocator *)(local_44 + -0xc)) {
    if (*(int *)(iVar9 + DAT_0001d248) == 0) {
      iVar9 = *(int *)(local_44 + -4);
      *(int *)(local_44 + -4) = iVar9 + -1;
    }
    else {
      piVar7 = (int *)(local_44 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar9 = *piVar7;
        bVar1 = (bool)hasExclusiveAccess(piVar7);
      } while (!bVar1);
      *piVar7 = iVar9 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar9 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_44 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_4c);
  return;
}

 (GhidraScript)  