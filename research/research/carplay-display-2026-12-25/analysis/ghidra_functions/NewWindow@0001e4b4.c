
/* X11WindowSystem::NewWindow(Surface*, unsigned long) */

void __thiscall X11WindowSystem::NewWindow(X11WindowSystem *this,Surface *param_1,ulong param_2)

{
  bool bVar1;
  char *pcVar2;
  int iVar3;
  Log *pLVar4;
  Log *pLVar5;
  void *pvVar6;
  LogMessageBuffer *pLVar7;
  string *psVar8;
  ostream *poVar9;
  size_t sVar10;
  int *piVar11;
  int iVar12;
  allocator *paVar13;
  int iVar14;
  undefined1 auStack_13c [8];
  undefined4 local_134;
  undefined4 local_130;
  int local_11c;
  undefined4 local_e0;
  undefined4 uStack_dc;
  undefined4 uStack_d8;
  undefined4 uStack_d4;
  undefined4 local_d0;
  undefined4 uStack_cc;
  undefined1 local_c8;
  LogMessageBuffer aLStack_c4 [8];
  int local_bc;
  int local_b8;
  int local_b4;
  int local_b0;
  int local_ac;
  int local_a8;
  int local_a4;
  int local_a0;
  int local_9c;
  int local_98;
  char *local_94;
  int local_90;
  int local_8c [13];
  allocator aaStack_58 [4];
  allocator aaStack_54 [4];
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
  
  iVar14 = DAT_0001f210;
  iVar3 = isWindowValid(this,param_2);
  iVar14 = iVar14 + 0x1e4e0;
  if (iVar3 == 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_b8,(char *)(DAT_0001f260 + 0x1ea3c),aaStack_54);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f264 + 0x1ea4c));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_b8,psVar8);
    paVar13 = *(allocator **)(iVar14 + DAT_0001f21c);
    if ((allocator *)(local_b8 + -0xc) != paVar13) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar3 = *(int *)(local_b8 + -4);
        *(int *)(local_b8 + -4) = iVar3 + -1;
      }
      else {
        piVar11 = (int *)(local_b8 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_b8 + -0xc));
      }
    }
  }
  else {
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)local_8c,(char *)(DAT_0001f214 + 0x1e514),aaStack_2c);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f218 + 0x1e524));
    LogMessageBuffer::operator<<(pLVar7,param_2);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::info(pLVar4,pvVar6,(string *)local_8c,psVar8);
    paVar13 = *(allocator **)(iVar14 + DAT_0001f21c);
    if ((allocator *)(local_8c[0] + -0xc) != paVar13) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar3 = *(int *)(local_8c[0] + -4);
        *(int *)(local_8c[0] + -4) = iVar3 + -1;
      }
      else {
        piVar11 = (int *)(local_8c[0] + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_8c[0] + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    XGetWindowAttributes(*(undefined4 *)(this + 0x6c),param_2,auStack_13c);
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_90,(char *)(DAT_0001f220 + 0x1e5ac),aaStack_30);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f224 + 0x1e5bc));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_90,psVar8);
    if (paVar13 != (allocator *)(local_90 + -0xc)) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar3 = *(int *)(local_90 + -4);
        *(int *)(local_90 + -4) = iVar3 + -1;
      }
      else {
        piVar11 = (int *)(local_90 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_90 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    iVar3 = XFetchName(*(undefined4 *)(this + 0x6c),param_2,&local_94);
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_98,(char *)(DAT_0001f228 + 0x1e63c),aaStack_34);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f22c + 0x1e64c));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_98,psVar8);
    if (paVar13 != (allocator *)(local_98 + -0xc)) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar12 = *(int *)(local_98 + -4);
        *(int *)(local_98 + -4) = iVar12 + -1;
      }
      else {
        piVar11 = (int *)(local_98 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_98 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    if ((iVar3 < 0) || (local_94 == (char *)0x0)) {
      LogMessageBuffer::LogMessageBuffer(aLStack_c4);
      pLVar4 = (Log *)Log::getInstance();
      pLVar5 = (Log *)Log::getInstance();
      pvVar6 = (void *)Log::getLogContext(pLVar5);
      std::string::string((string *)&local_a4,(char *)(DAT_0001f26c + 0x1eb04),aaStack_40);
      pLVar7 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f270 + 0x1eb14));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
      psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
      Log::debug(pLVar4,pvVar6,(string *)&local_a4,psVar8);
      if (paVar13 != (allocator *)(local_a4 + -0xc)) {
        if (*(int *)(iVar14 + DAT_0001f268) == 0) {
          iVar3 = *(int *)(local_a4 + -4);
          *(int *)(local_a4 + -4) = iVar3 + -1;
        }
        else {
          piVar11 = (int *)(local_a4 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar3 = *piVar11;
            bVar1 = (bool)hasExclusiveAccess(piVar11);
          } while (!bVar1);
          *piVar11 = iVar3 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar3 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_a4 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    }
    else {
      LogMessageBuffer::LogMessageBuffer(aLStack_c4);
      pLVar4 = (Log *)Log::getInstance();
      pLVar5 = (Log *)Log::getInstance();
      pvVar6 = (void *)Log::getLogContext(pLVar5);
      std::string::string((string *)&local_9c,(char *)(DAT_0001f230 + 0x1e6d0),aaStack_38);
      pLVar7 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f234 + 0x1e6e0));
      poVar9 = (ostream *)LogMessageBuffer::operator<<(pLVar7,param_2);
      std::__ostream_insert<char,std::char_traits<char>>(poVar9,(char *)(DAT_0001f238 + 0x1e6fc),1);
      pcVar2 = local_94;
      if (local_94 == (char *)0x0) {
        std::ios::clear(poVar9 + *(int *)(*(int *)poVar9 + -0xc),
                        *(uint *)(poVar9 + *(int *)(*(int *)poVar9 + -0xc) + 0x14) | 1);
      }
      else {
        sVar10 = strlen(local_94);
        std::__ostream_insert<char,std::char_traits<char>>(poVar9,pcVar2,sVar10);
      }
      psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
      Log::debug(pLVar4,pvVar6,(string *)&local_9c,psVar8);
      if (paVar13 != (allocator *)(local_9c + -0xc)) {
        if (*(int *)(iVar14 + DAT_0001f268) == 0) {
          iVar3 = *(int *)(local_9c + -4);
          *(int *)(local_9c + -4) = iVar3 + -1;
        }
        else {
          piVar11 = (int *)(local_9c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar3 = *piVar11;
            bVar1 = (bool)hasExclusiveAccess(piVar11);
          } while (!bVar1);
          *piVar11 = iVar3 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar3 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_9c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
      local_e0 = *(undefined4 *)(DAT_0001f23c + 0x1e76c);
      uStack_dc = *(undefined4 *)(DAT_0001f23c + 0x1e770);
      uStack_d8 = *(undefined4 *)(DAT_0001f23c + 0x1e774);
      uStack_d4 = *(undefined4 *)(DAT_0001f23c + 0x1e778);
      local_d0 = *(undefined4 *)(DAT_0001f23c + 0x1e77c);
      uStack_cc = *(undefined4 *)(DAT_0001f23c + 0x1e780);
      local_c8 = (undefined1)*(undefined4 *)(DAT_0001f23c + 0x1e784);
      iVar3 = strcmp(local_94,(char *)&local_e0);
      if (iVar3 == 0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_c4);
        pLVar4 = (Log *)Log::getInstance();
        pLVar5 = (Log *)Log::getInstance();
        pvVar6 = (void *)Log::getLogContext(pLVar5);
        std::string::string((string *)&local_a0,(char *)(DAT_0001f27c + 0x1ec20),aaStack_3c);
        pLVar7 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f280 + 0x1ec30));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
        psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
        Log::debug(pLVar4,pvVar6,(string *)&local_a0,psVar8);
        if (paVar13 != (allocator *)(local_a0 + -0xc)) {
          if (*(int *)(iVar14 + DAT_0001f268) == 0) {
            iVar3 = *(int *)(local_a0 + -4);
            *(int *)(local_a0 + -4) = iVar3 + -1;
          }
          else {
            piVar11 = (int *)(local_a0 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar3 = *piVar11;
              bVar1 = (bool)hasExclusiveAccess(piVar11);
            } while (!bVar1);
            *piVar11 = iVar3 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar3 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_a0 + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
        XCompositeUnredirectWindow(*(undefined4 *)(this + 0x6c),param_2,1);
        XMoveWindow(*(undefined4 *)(this + 0x6c),param_2,0x32,500);
        XMapRaised(*(undefined4 *)(this + 0x6c),param_2);
      }
    }
    if (local_11c == 1) {
      LogMessageBuffer::LogMessageBuffer(aLStack_c4);
      pLVar4 = (Log *)Log::getInstance();
      pLVar5 = (Log *)Log::getInstance();
      pvVar6 = (void *)Log::getLogContext(pLVar5);
      std::string::string((string *)&local_a8,(char *)(DAT_0001f274 + 0x1eb8c),aaStack_44);
      pLVar7 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f278 + 0x1eb9c));
      LogMessageBuffer::operator<<(pLVar7,param_2);
      psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
      Log::debug(pLVar4,pvVar6,(string *)&local_a8,psVar8);
      if (paVar13 != (allocator *)(local_a8 + -0xc)) {
        if (*(int *)(iVar14 + DAT_0001f268) == 0) {
          iVar3 = *(int *)(local_a8 + -4);
          *(int *)(local_a8 + -4) = iVar3 + -1;
        }
        else {
          piVar11 = (int *)(local_a8 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar3 = *piVar11;
            bVar1 = (bool)hasExclusiveAccess(piVar11);
          } while (!bVar1);
          *piVar11 = iVar3 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar3 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_a8 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
      XDamageCreate(*(undefined4 *)(this + 0x6c),param_2,3);
    }
    XFree(local_94);
    XLowerWindow(*(undefined4 *)(this + 0x6c),param_2);
    piVar11 = *(int **)(this + 0x120);
    if (param_1[0x88] == (Surface)0x0) {
      *(ulong *)(param_1 + 0x7c) = param_2;
      param_1[0x88] = (Surface)0x1;
    }
    piVar11 = (int *)(**(code **)(*piVar11 + 0x40))();
    iVar3 = (**(code **)(*piVar11 + 0x18))(piVar11,param_1);
    *(undefined1 *)(iVar3 + 8) = 0;
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_ac,(char *)(DAT_0001f240 + 0x1e820),aaStack_48);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f244 + 0x1e830));
    LogMessageBuffer::operator<<(pLVar7,param_2);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_ac,psVar8);
    if (paVar13 != (allocator *)(local_ac + -0xc)) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar12 = *(int *)(local_ac + -4);
        *(int *)(local_ac + -4) = iVar12 + -1;
      }
      else {
        piVar11 = (int *)(local_ac + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_ac + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    *(int *)(param_1 + 0x6c) = iVar3;
    *(undefined4 *)(param_1 + 0x34) = local_134;
    *(undefined4 *)(param_1 + 0x38) = local_130;
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_b0,(char *)(DAT_0001f248 + 0x1e8b4),aaStack_4c);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f24c + 0x1e8c4));
    LogMessageBuffer::operator<<(pLVar7,*(int *)(param_1 + 0x34));
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_b0,psVar8);
    if (paVar13 != (allocator *)(local_b0 + -0xc)) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar3 = *(int *)(local_b0 + -4);
        *(int *)(local_b0 + -4) = iVar3 + -1;
      }
      else {
        piVar11 = (int *)(local_b0 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_b0 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
    LogMessageBuffer::LogMessageBuffer(aLStack_c4);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_b4,(char *)(DAT_0001f250 + 0x1e934),aaStack_50);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f254 + 0x1e944));
    LogMessageBuffer::operator<<(pLVar7,*(int *)(param_1 + 0x38));
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
    Log::debug(pLVar4,pvVar6,(string *)&local_b4,psVar8);
    if (paVar13 != (allocator *)(local_b4 + -0xc)) {
      if (*(int *)(iVar14 + DAT_0001f268) == 0) {
        iVar3 = *(int *)(local_b4 + -4);
        *(int *)(local_b4 + -4) = iVar3 + -1;
      }
      else {
        piVar11 = (int *)(local_b4 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_b4 + -0xc));
      }
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
  LogMessageBuffer::LogMessageBuffer(aLStack_c4);
  pLVar4 = (Log *)Log::getInstance();
  pLVar5 = (Log *)Log::getInstance();
  pvVar6 = (void *)Log::getLogContext(pLVar5);
  std::string::string((string *)&local_bc,(char *)(DAT_0001f258 + 0x1e9b4),aaStack_58);
  pLVar7 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_c4,(char *)(DAT_0001f25c + 0x1e9c4));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
  psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_c4);
  Log::info(pLVar4,pvVar6,(string *)&local_bc,psVar8);
  if (paVar13 != (allocator *)(local_bc + -0xc)) {
    if (*(int *)(iVar14 + DAT_0001f268) == 0) {
      iVar14 = *(int *)(local_bc + -4);
      *(int *)(local_bc + -4) = iVar14 + -1;
    }
    else {
      piVar11 = (int *)(local_bc + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar14 = *piVar11;
        bVar1 = (bool)hasExclusiveAccess(piVar11);
      } while (!bVar1);
      *piVar11 = iVar14 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar14 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_bc + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_c4);
  return;
}

 (GhidraScript)  