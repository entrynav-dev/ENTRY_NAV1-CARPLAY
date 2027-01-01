
/* X11WindowSystem::DestroyWindow(unsigned long) */

void __thiscall X11WindowSystem::DestroyWindow(X11WindowSystem *this,ulong param_1)

{
  bool bVar1;
  int iVar2;
  Log *pLVar3;
  Log *pLVar4;
  void *pvVar5;
  LogMessageBuffer *pLVar6;
  string *psVar7;
  int *piVar8;
  int *piVar9;
  uint uVar10;
  int iVar11;
  allocator *paVar12;
  LogMessageBuffer aLStack_58 [8];
  int local_50;
  int local_4c;
  int local_48;
  int local_44 [5];
  allocator aaStack_30 [4];
  allocator aaStack_2c [4];
  allocator aaStack_28 [4];
  allocator aaStack_24 [4];
  
  iVar11 = DAT_00021c08;
  iVar2 = isWindowValid(this,param_1);
  iVar11 = iVar11 + 0x21774;
  if (iVar2 != 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_58);
    pLVar3 = (Log *)Log::getInstance();
    pLVar4 = (Log *)Log::getInstance();
    pvVar5 = (void *)Log::getLogContext(pLVar4);
    std::string::string((string *)local_44,(char *)(DAT_00021c0c + 0x217ac),aaStack_24);
    pLVar6 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_58,(char *)(DAT_00021c10 + 0x217bc));
    LogMessageBuffer::operator<<(pLVar6,param_1);
    psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_58);
    Log::debug(pLVar3,pvVar5,(string *)local_44,psVar7);
    paVar12 = *(allocator **)(iVar11 + DAT_00021c14);
    if ((allocator *)(local_44[0] + -0xc) != paVar12) {
      if (*(int *)(iVar11 + DAT_00021c30) == 0) {
        iVar2 = *(int *)(local_44[0] + -4);
        *(int *)(local_44[0] + -4) = iVar2 + -1;
      }
      else {
        piVar8 = (int *)(local_44[0] + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *piVar8;
          bVar1 = (bool)hasExclusiveAccess(piVar8);
        } while (!bVar1);
        *piVar8 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_44[0] + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_58);
    piVar8 = (int *)getSurfaceForWindow(this,param_1);
    if (piVar8 == (int *)0x0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_58);
      pLVar3 = (Log *)Log::getInstance();
      pLVar4 = (Log *)Log::getInstance();
      pvVar5 = (void *)Log::getLogContext(pLVar4);
      std::string::string((string *)&local_48,(char *)(DAT_00021c28 + 0x219d4),aaStack_28);
      pLVar6 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_58,(char *)(DAT_00021c2c + 0x219e4));
      LogMessageBuffer::operator<<(pLVar6,param_1);
      psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_58);
      Log::warning(pLVar3,pvVar5,(string *)&local_48,psVar7);
      if (paVar12 != (allocator *)(local_48 + -0xc)) {
        if (*(int *)(iVar11 + DAT_00021c30) == 0) {
          iVar11 = *(int *)(local_48 + -4);
          *(int *)(local_48 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_48 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_48 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_58);
    }
    else {
      piVar9 = (int *)(**(code **)(**(int **)(this + 0x120) + 0x40))();
      (**(code **)(*piVar9 + 0x14))(piVar9,piVar8);
      LogMessageBuffer::LogMessageBuffer(aLStack_58);
      pLVar3 = (Log *)Log::getInstance();
      pLVar4 = (Log *)Log::getInstance();
      pvVar5 = (void *)Log::getLogContext(pLVar4);
      std::string::string((string *)&local_4c,(char *)(DAT_00021c18 + 0x21868),aaStack_2c);
      pLVar6 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_58,(char *)(DAT_00021c1c + 0x21878));
      LogMessageBuffer::operator<<(pLVar6,param_1);
      psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_58);
      Log::debug(pLVar3,pvVar5,(string *)&local_4c,psVar7);
      if (paVar12 != (allocator *)(local_4c + -0xc)) {
        if (*(int *)(iVar11 + DAT_00021c30) == 0) {
          iVar2 = *(int *)(local_4c + -4);
          *(int *)(local_4c + -4) = iVar2 + -1;
        }
        else {
          piVar9 = (int *)(local_4c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *piVar9;
            bVar1 = (bool)hasExclusiveAccess(piVar9);
          } while (!bVar1);
          *piVar9 = iVar2 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_4c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_58);
      UnMapWindow(this,param_1);
      LogMessageBuffer::LogMessageBuffer(aLStack_58);
      pLVar3 = (Log *)Log::getInstance();
      pLVar4 = (Log *)Log::getInstance();
      pvVar5 = (void *)Log::getLogContext(pLVar4);
      std::string::string((string *)&local_50,(char *)(DAT_00021c20 + 0x218f4),aaStack_30);
      pLVar6 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_58,(char *)(DAT_00021c24 + 0x21904));
      uVar10 = (**(code **)(*piVar8 + 0x18))(piVar8);
      LogMessageBuffer::operator<<(pLVar6,uVar10);
      psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_58);
      Log::debug(pLVar3,pvVar5,(string *)&local_50,psVar7);
      if (paVar12 != (allocator *)(local_50 + -0xc)) {
        if (*(int *)(iVar11 + DAT_00021c30) == 0) {
          iVar11 = *(int *)(local_50 + -4);
          *(int *)(local_50 + -4) = iVar11 + -1;
        }
        else {
          piVar9 = (int *)(local_50 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar9;
            bVar1 = (bool)hasExclusiveAccess(piVar9);
          } while (!bVar1);
          *piVar9 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_50 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_58);
      *(undefined1 *)(piVar8 + 0x22) = 0;
      *(undefined1 *)(piVar8 + 2) = 1;
      if (*(char *)((int)piVar8 + 0x19) != '\0') {
        *(undefined1 *)((int)piVar8 + 0x19) = 0;
      }
      *(undefined1 *)((int)piVar8 + 0x3d) = 0;
      if ((int *)piVar8[0x1b] != (int *)0x0) {
        (**(code **)(*(int *)piVar8[0x1b] + 4))();
      }
      piVar8[0x1b] = 0;
    }
  }
  return;
}

 (GhidraScript)  