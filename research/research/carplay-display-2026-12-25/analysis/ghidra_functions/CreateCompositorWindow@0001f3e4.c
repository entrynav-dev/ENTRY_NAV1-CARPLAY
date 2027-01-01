
/* X11WindowSystem::CreateCompositorWindow() */

undefined4 __thiscall X11WindowSystem::CreateCompositorWindow(X11WindowSystem *this)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  undefined4 *puVar7;
  undefined4 uVar8;
  int iVar9;
  int *piVar10;
  int iVar11;
  allocator *paVar12;
  undefined4 uVar13;
  undefined4 uVar14;
  undefined4 local_f4 [3];
  undefined4 local_e8;
  undefined4 local_e4;
  undefined1 auStack_ac [4];
  undefined4 local_a8;
  undefined4 local_a0;
  undefined4 local_84;
  undefined4 local_7c;
  undefined4 local_78;
  LogMessageBuffer aLStack_70 [8];
  int local_68;
  int local_64;
  int local_60;
  int local_5c;
  int local_58;
  int local_54 [7];
  allocator aaStack_38 [4];
  allocator aaStack_34 [4];
  allocator aaStack_30 [4];
  allocator aaStack_2c [4];
  allocator aaStack_28 [4];
  allocator aaStack_24 [4];
  
  iVar11 = DAT_0001fb40 + 0x1f400;
  LogMessageBuffer::LogMessageBuffer(aLStack_70);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_54,(char *)(DAT_0001fb44 + 0x1f428),aaStack_24);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb48 + 0x1f438));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
  Log::debug(pLVar2,pvVar4,(string *)local_54,psVar6);
  paVar12 = *(allocator **)(iVar11 + DAT_0001fb4c);
  if ((allocator *)(local_54[0] + -0xc) != paVar12) {
    if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
      iVar9 = *(int *)(local_54[0] + -4);
      *(int *)(local_54[0] + -4) = iVar9 + -1;
    }
    else {
      piVar10 = (int *)(local_54[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar9 = *piVar10;
        bVar1 = (bool)hasExclusiveAccess(piVar10);
      } while (!bVar1);
      *piVar10 = iVar9 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar9 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_54[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_70);
  *(undefined4 *)(this + 0x80) = 0;
  uVar13 = *(undefined4 *)
            (*(int *)(*(int *)(this + 0x6c) + 0x8c) + *(int *)(*(int *)(this + 0x6c) + 0x84) * 0x50
            + 8);
  LogMessageBuffer::LogMessageBuffer(aLStack_70);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_58,(char *)(DAT_0001fb50 + 0x1f4cc),aaStack_28);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb54 + 0x1f4dc));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
  Log::debug(pLVar2,pvVar4,(string *)&local_58,psVar6);
  if (paVar12 != (allocator *)(local_58 + -0xc)) {
    if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
      iVar9 = *(int *)(local_58 + -4);
      *(int *)(local_58 + -4) = iVar9 + -1;
    }
    else {
      piVar10 = (int *)(local_58 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar9 = *piVar10;
        bVar1 = (bool)hasExclusiveAccess(piVar10);
      } while (!bVar1);
      *piVar10 = iVar9 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar9 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_58 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_70);
  local_7c = 1;
  local_84 = 0x2810f;
  local_a8 = 0;
  local_a0 = 0;
  puVar7 = (undefined4 *)(**(code **)(this + 0x28))(*(undefined4 *)(this + 0x6c));
  *(undefined4 **)(this + 0x84) = puVar7;
  if (puVar7 != (undefined4 *)0x0) {
    local_78 = XCreateColormap(*(undefined4 *)(this + 0x6c),uVar13,*puVar7,0);
    uVar14 = *(undefined4 *)(this + 0x6c);
    local_7c = 1;
    uVar8 = XInternAtom(uVar14,DAT_0001fb58 + 0x1f584,0);
    iVar9 = XGetSelectionOwner(uVar14,uVar8);
    if (iVar9 == 0) {
      iVar9 = XCreateWindow(*(undefined4 *)(this + 0x6c),uVar13,0,0,*(undefined4 *)(this + 0x78),
                            *(undefined4 *)(this + 0x7c),0,(*(undefined4 **)(this + 0x84))[3],1,
                            **(undefined4 **)(this + 0x84),0x2a08,auStack_ac);
      *(int *)(this + 0x80) = iVar9;
      if (iVar9 != 0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_70);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_64,(char *)(DAT_0001fb64 + 0x1f6ac),aaStack_34);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb68 + 0x1f6bc));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
        Log::debug(pLVar2,pvVar4,(string *)&local_64,psVar6);
        if (paVar12 != (allocator *)(local_64 + -0xc)) {
          if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
            iVar9 = *(int *)(local_64 + -4);
            *(int *)(local_64 + -4) = iVar9 + -1;
          }
          else {
            piVar10 = (int *)(local_64 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar9 = *piVar10;
              bVar1 = (bool)hasExclusiveAccess(piVar10);
            } while (!bVar1);
            *piVar10 = iVar9 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar9 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_64 + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_70);
        XSelectInput(*(undefined4 *)(this + 0x6c),uVar13,0x4a8000);
        LogMessageBuffer::LogMessageBuffer(aLStack_70);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_68,(char *)(DAT_0001fb6c + 0x1f73c),aaStack_38);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb70 + 0x1f74c));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
        Log::debug(pLVar2,pvVar4,(string *)&local_68,psVar6);
        if (paVar12 != (allocator *)(local_68 + -0xc)) {
          if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
            iVar9 = *(int *)(local_68 + -4);
            *(int *)(local_68 + -4) = iVar9 + -1;
          }
          else {
            piVar10 = (int *)(local_68 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar9 = *piVar10;
              bVar1 = (bool)hasExclusiveAccess(piVar10);
            } while (!bVar1);
            *piVar10 = iVar9 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar9 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_68 + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_70);
        local_e8 = *(undefined4 *)(this + 0x78);
        local_e4 = *(undefined4 *)(this + 0x7c);
        local_f4[0] = 2;
        XSetNormalHints(*(undefined4 *)(this + 0x6c),*(undefined4 *)(this + 0x80),local_f4);
        XSetStandardProperties
                  (*(undefined4 *)(this + 0x6c),*(undefined4 *)(this + 0x80),
                   *(undefined4 *)(iVar11 + DAT_0001fb74),*(undefined4 *)(iVar11 + DAT_0001fb74),0,0
                   ,0,local_f4);
        XMapRaised(*(undefined4 *)(this + 0x6c),*(undefined4 *)(this + 0x80));
        XFlush(*(undefined4 *)(this + 0x6c));
        return 1;
      }
      LogMessageBuffer::LogMessageBuffer(aLStack_70);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_60,(char *)(DAT_0001fb78 + 0x1f82c),aaStack_30);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb7c + 0x1f83c));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
      Log::error(pLVar2,pvVar4,(string *)&local_60,psVar6);
      if (paVar12 != (allocator *)(local_60 + -0xc)) {
        if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
          iVar11 = *(int *)(local_60 + -4);
          *(int *)(local_60 + -4) = iVar11 + -1;
        }
        else {
          piVar10 = (int *)(local_60 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_60 + -0xc));
        }
      }
    }
    else {
      LogMessageBuffer::LogMessageBuffer(aLStack_70);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_5c,(char *)(DAT_0001fb5c + 0x1f5c8),aaStack_2c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_70,(char *)(DAT_0001fb60 + 0x1f5d8));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_70);
      Log::error(pLVar2,pvVar4,(string *)&local_5c,psVar6);
      if (paVar12 != (allocator *)(local_5c + -0xc)) {
        if (*(int *)(iVar11 + DAT_0001fb80) == 0) {
          iVar11 = *(int *)(local_5c + -4);
          *(int *)(local_5c + -4) = iVar11 + -1;
        }
        else {
          piVar10 = (int *)(local_5c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_5c + -0xc));
        }
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_70);
  }
  return 0;
}

 (GhidraScript)  