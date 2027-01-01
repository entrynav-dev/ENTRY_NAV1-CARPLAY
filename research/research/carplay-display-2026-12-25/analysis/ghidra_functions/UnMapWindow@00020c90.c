
/* X11WindowSystem::UnMapWindow(unsigned long) */

void __thiscall X11WindowSystem::UnMapWindow(X11WindowSystem *this,ulong param_1)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  int iVar7;
  int *piVar8;
  uint uVar9;
  int *piVar10;
  int iVar11;
  int iVar12;
  allocator *paVar13;
  LogMessageBuffer aLStack_a8 [8];
  int local_a0;
  int local_9c;
  int local_98;
  int local_94;
  int local_90;
  int local_8c;
  int local_88;
  int local_84;
  int local_80;
  int local_7c [11];
  allocator aaStack_50 [4];
  allocator aaStack_4c [4];
  allocator aaStack_48 [4];
  allocator aaStack_44 [4];
  allocator aaStack_40 [4];
  allocator aaStack_3c [4];
  allocator aaStack_38 [4];
  allocator aaStack_34 [4];
  allocator aaStack_30 [4];
  allocator aaStack_2c [8];
  
  iVar12 = DAT_000216f4 + 0x20cb0;
  LogMessageBuffer::LogMessageBuffer(aLStack_a8);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_7c,(char *)(DAT_000216f8 + 0x20cd8),aaStack_2c);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_000216fc + 0x20ce8));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
  Log::debug(pLVar2,pvVar4,(string *)local_7c,psVar6);
  paVar13 = *(allocator **)(iVar12 + DAT_00021700);
  if ((allocator *)(local_7c[0] + -0xc) != paVar13) {
    if (*(int *)(iVar12 + DAT_00021734) == 0) {
      iVar7 = *(int *)(local_7c[0] + -4);
      *(int *)(local_7c[0] + -4) = iVar7 + -1;
    }
    else {
      piVar8 = (int *)(local_7c[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar7 = *piVar8;
        bVar1 = (bool)hasExclusiveAccess(piVar8);
      } while (!bVar1);
      *piVar8 = iVar7 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar7 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_7c[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
  iVar7 = isWindowValid(this,param_1);
  if (iVar7 != 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_a8);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_80,(char *)(DAT_00021704 + 0x20d70),aaStack_30);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021708 + 0x20d80));
    LogMessageBuffer::operator<<(pLVar5,param_1);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
    Log::debug(pLVar2,pvVar4,(string *)&local_80,psVar6);
    if (paVar13 != (allocator *)(local_80 + -0xc)) {
      if (*(int *)(iVar12 + DAT_00021734) == 0) {
        iVar7 = *(int *)(local_80 + -4);
        *(int *)(local_80 + -4) = iVar7 + -1;
      }
      else {
        piVar8 = (int *)(local_80 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar7 = *piVar8;
          bVar1 = (bool)hasExclusiveAccess(piVar8);
        } while (!bVar1);
        *piVar8 = iVar7 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar7 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_80 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
    piVar8 = (int *)getSurfaceForWindow(this,param_1);
    if (piVar8 == (int *)0x0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_a8);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_84,(char *)(DAT_00021748 + 0x21294),aaStack_34);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_0002174c + 0x212a4));
      LogMessageBuffer::operator<<(pLVar5,param_1);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
      Log::warning(pLVar2,pvVar4,(string *)&local_84,psVar6);
      if (paVar13 != (allocator *)(local_84 + -0xc)) {
        if (*(int *)(iVar12 + DAT_00021734) == 0) {
          iVar12 = *(int *)(local_84 + -4);
          *(int *)(local_84 + -4) = iVar12 + -1;
        }
        else {
          piVar8 = (int *)(local_84 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_84 + -0xc));
        }
      }
      goto LAB_00021040;
    }
    iVar7 = piVar8[0x1b];
    if (iVar7 == 0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_a8);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_88,(char *)(DAT_00021738 + 0x21140),aaStack_38);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_0002173c + 0x21150));
      LogMessageBuffer::operator<<(pLVar5,param_1);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
      Log::warning(pLVar2,pvVar4,(string *)&local_88,psVar6);
      if (paVar13 != (allocator *)(local_88 + -0xc)) {
        if (*(int *)(iVar12 + DAT_00021734) == 0) {
          iVar12 = *(int *)(local_88 + -4);
          *(int *)(local_88 + -4) = iVar12 + -1;
        }
        else {
          piVar8 = (int *)(local_88 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_88 + -0xc));
        }
      }
      goto LAB_00021040;
    }
    *(undefined1 *)(iVar7 + 0x14) = 0;
    LogMessageBuffer::LogMessageBuffer(aLStack_a8);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_8c,(char *)(DAT_0002170c + 0x20e18),aaStack_3c);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021710 + 0x20e28));
    uVar9 = (**(code **)(*piVar8 + 0x18))(piVar8);
    LogMessageBuffer::operator<<(pLVar5,uVar9);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
    Log::debug(pLVar2,pvVar4,(string *)&local_8c,psVar6);
    if (paVar13 != (allocator *)(local_8c + -0xc)) {
      if (*(int *)(iVar12 + DAT_00021734) == 0) {
        iVar11 = *(int *)(local_8c + -4);
        *(int *)(local_8c + -4) = iVar11 + -1;
      }
      else {
        piVar10 = (int *)(local_8c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar11 = *piVar10;
          bVar1 = (bool)hasExclusiveAccess(piVar10);
        } while (!bVar1);
        *piVar10 = iVar11 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar11 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_8c + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
    if (*(char *)(iVar7 + 8) == '\0') {
      LogMessageBuffer::LogMessageBuffer(aLStack_a8);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_90,(char *)(DAT_0002172c + 0x21080),aaStack_40);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021730 + 0x21090));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
      Log::warning(pLVar2,pvVar4,(string *)&local_90,psVar6);
      if (paVar13 != (allocator *)(local_90 + -0xc)) {
        if (*(int *)(iVar12 + DAT_00021734) == 0) {
          iVar12 = *(int *)(local_90 + -4);
          *(int *)(local_90 + -4) = iVar12 + -1;
        }
        else {
          piVar8 = (int *)(local_90 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_90 + -0xc));
        }
      }
      goto LAB_00021040;
    }
    *(undefined1 *)(iVar7 + 8) = 0;
    LogMessageBuffer::LogMessageBuffer(aLStack_a8);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_94,(char *)(DAT_00021714 + 0x20ec4),aaStack_44);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021718 + 0x20ed4));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
    Log::debug(pLVar2,pvVar4,(string *)&local_94,psVar6);
    if (paVar13 != (allocator *)(local_94 + -0xc)) {
      if (*(int *)(iVar12 + DAT_00021734) == 0) {
        iVar11 = *(int *)(local_94 + -4);
        *(int *)(local_94 + -4) = iVar11 + -1;
      }
      else {
        piVar10 = (int *)(local_94 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar11 = *piVar10;
          bVar1 = (bool)hasExclusiveAccess(piVar10);
        } while (!bVar1);
        *piVar10 = iVar11 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar11 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_94 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
    piVar10 = (int *)(**(code **)(**(int **)(this + 0x120) + 0x40))();
    (**(code **)(*piVar10 + 0x14))(piVar10,piVar8);
    XSync(*(undefined4 *)(this + 0x6c),0);
    LogMessageBuffer::LogMessageBuffer(aLStack_a8);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_98,(char *)(DAT_0002171c + 0x20f6c),aaStack_48);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021720 + 0x20f7c));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
    Log::debug(pLVar2,pvVar4,(string *)&local_98,psVar6);
    if (paVar13 != (allocator *)(local_98 + -0xc)) {
      if (*(int *)(iVar12 + DAT_00021734) == 0) {
        iVar11 = *(int *)(local_98 + -4);
        *(int *)(local_98 + -4) = iVar11 + -1;
      }
      else {
        piVar10 = (int *)(local_98 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar11 = *piVar10;
          bVar1 = (bool)hasExclusiveAccess(piVar10);
        } while (!bVar1);
        *piVar10 = iVar11 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar11 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_98 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
    if (*(int *)(iVar7 + 0xc) != 0) {
      iVar7 = XFreePixmap(*(undefined4 *)(this + 0x6c));
      LogMessageBuffer::LogMessageBuffer(aLStack_a8);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_9c,(char *)(DAT_00021740 + 0x21210),aaStack_4c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021744 + 0x21220));
      LogMessageBuffer::operator<<(pLVar5,iVar7);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
      Log::debug(pLVar2,pvVar4,(string *)&local_9c,psVar6);
      if (paVar13 != (allocator *)(local_9c + -0xc)) {
        if (*(int *)(iVar12 + DAT_00021734) == 0) {
          iVar7 = *(int *)(local_9c + -4);
          *(int *)(local_9c + -4) = iVar7 + -1;
        }
        else {
          piVar10 = (int *)(local_9c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar7 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar7 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar7 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_9c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
    }
    *(undefined1 *)(piVar8 + 2) = 1;
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_a8);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_a0,(char *)(DAT_00021724 + 0x20ffc),aaStack_50);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_a8,(char *)(DAT_00021728 + 0x2100c));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_a8);
  Log::debug(pLVar2,pvVar4,(string *)&local_a0,psVar6);
  if (paVar13 != (allocator *)(local_a0 + -0xc)) {
    if (*(int *)(iVar12 + DAT_00021734) == 0) {
      iVar12 = *(int *)(local_a0 + -4);
      *(int *)(local_a0 + -4) = iVar12 + -1;
    }
    else {
      piVar8 = (int *)(local_a0 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar8;
        bVar1 = (bool)hasExclusiveAccess(piVar8);
      } while (!bVar1);
      *piVar8 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_a0 + -0xc));
    }
  }
LAB_00021040:
  LogMessageBuffer::~LogMessageBuffer(aLStack_a8);
  return;
}

 (GhidraScript)  