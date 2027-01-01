
/* X11WindowSystem::MapWindow(unsigned long) */

void __thiscall X11WindowSystem::MapWindow(X11WindowSystem *this,ulong param_1)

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
  ostream *poVar10;
  int iVar11;
  code *pcVar12;
  int *piVar13;
  int iVar14;
  allocator *paVar15;
  int local_18c [2];
  int local_184;
  int local_180;
  ulong local_170;
  ulong local_158;
  int local_154;
  int local_148;
  int local_138;
  LogMessageBuffer aLStack_130 [8];
  int local_128;
  int local_124;
  int local_120;
  char *local_11c;
  int local_118;
  int local_114;
  int local_110;
  int local_10c;
  int local_108;
  int local_104;
  int local_100;
  int local_fc;
  int local_f8;
  int local_f4;
  int local_f0;
  int local_ec;
  int local_e8;
  int local_e4;
  int local_e0;
  int local_dc;
  int local_d8;
  int local_d4 [22];
  allocator aaStack_7c [4];
  allocator aaStack_78 [4];
  allocator aaStack_74 [4];
  allocator aaStack_70 [4];
  allocator aaStack_6c [4];
  allocator aaStack_68 [4];
  allocator aaStack_64 [4];
  allocator aaStack_60 [4];
  allocator aaStack_5c [4];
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
  
  iVar14 = DAT_00022bd4 + 0x21c54;
  LogMessageBuffer::LogMessageBuffer(aLStack_130);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_d4,(char *)(DAT_00022bd8 + 0x21c7c),aaStack_2c);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022bdc + 0x21c8c));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
  Log::debug(pLVar2,pvVar4,(string *)local_d4,psVar6);
  paVar15 = *(allocator **)(iVar14 + DAT_00022be0);
  if ((allocator *)(local_d4[0] + -0xc) != paVar15) {
    if (*(int *)(iVar14 + DAT_00022c90) == 0) {
      iVar7 = *(int *)(local_d4[0] + -4);
      *(int *)(local_d4[0] + -4) = iVar7 + -1;
    }
    else {
      piVar13 = (int *)(local_d4[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar7 = *piVar13;
        bVar1 = (bool)hasExclusiveAccess(piVar13);
      } while (!bVar1);
      *piVar13 = iVar7 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar7 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_d4[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_130);
  iVar7 = isWindowValid(this,param_1);
  if (iVar7 != 0) {
    XGetWindowAttributes(*(undefined4 *)(this + 0x6c),param_1,local_18c);
    if ((local_148 == 2) && (local_138 == 0)) {
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_d8,(char *)(DAT_00022bec + 0x21dcc),aaStack_30);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022bf0 + 0x21ddc));
      LogMessageBuffer::operator<<(pLVar5,param_1);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_d8,psVar6);
      if (paVar15 != (allocator *)(local_d8 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar7 = *(int *)(local_d8 + -4);
          *(int *)(local_d8 + -4) = iVar7 + -1;
        }
        else {
          piVar13 = (int *)(local_d8 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar7 = *piVar13;
            bVar1 = (bool)hasExclusiveAccess(piVar13);
          } while (!bVar1);
          *piVar13 = iVar7 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar7 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_d8 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      piVar13 = (int *)getSurfaceForWindow(this,param_1);
      if (piVar13 == (int *)0x0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_130);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_dc,(char *)(DAT_00022c80 + 0x227c0),aaStack_34);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c84 + 0x227d0));
        LogMessageBuffer::operator<<(pLVar5,param_1);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
        Log::warning(pLVar2,pvVar4,(string *)&local_dc,psVar6);
        if (paVar15 != (allocator *)(local_dc + -0xc)) {
          if (*(int *)(iVar14 + DAT_00022c90) == 0) {
            iVar14 = *(int *)(local_dc + -4);
            *(int *)(local_dc + -4) = iVar14 + -1;
          }
          else {
            piVar13 = (int *)(local_dc + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar14 = *piVar13;
              bVar1 = (bool)hasExclusiveAccess(piVar13);
            } while (!bVar1);
            *piVar13 = iVar14 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar14 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_dc + -0xc));
          }
        }
        goto LAB_00021d80;
      }
      iVar7 = piVar13[0x1b];
      if (iVar7 == 0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_130);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_e0,(char *)(DAT_00022c88 + 0x22884),aaStack_38);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c8c + 0x22894));
        LogMessageBuffer::operator<<(pLVar5,param_1);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
        Log::warning(pLVar2,pvVar4,(string *)&local_e0,psVar6);
        if (paVar15 != (allocator *)(local_e0 + -0xc)) {
          if (*(int *)(iVar14 + DAT_00022c90) == 0) {
            iVar14 = *(int *)(local_e0 + -4);
            *(int *)(local_e0 + -4) = iVar14 + -1;
          }
          else {
            piVar13 = (int *)(local_e0 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar14 = *piVar13;
              bVar1 = (bool)hasExclusiveAccess(piVar13);
            } while (!bVar1);
            *piVar13 = iVar14 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar14 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_e0 + -0xc));
          }
        }
        goto LAB_00021d80;
      }
      if (*(char *)(iVar7 + 8) != '\0') {
        LogMessageBuffer::LogMessageBuffer(aLStack_130);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_e4,(char *)(DAT_00022bf4 + 0x21e78),aaStack_3c);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022bf8 + 0x21e88));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
        Log::warning(pLVar2,pvVar4,(string *)&local_e4,psVar6);
        if (paVar15 != (allocator *)(local_e4 + -0xc)) {
          if (*(int *)(iVar14 + DAT_00022c90) == 0) {
            iVar14 = *(int *)(local_e4 + -4);
            *(int *)(local_e4 + -4) = iVar14 + -1;
          }
          else {
            piVar13 = (int *)(local_e4 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar14 = *piVar13;
              bVar1 = (bool)hasExclusiveAccess(piVar13);
            } while (!bVar1);
            *piVar13 = iVar14 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar14 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_e4 + -0xc));
          }
        }
        goto LAB_00021d80;
      }
      *(undefined1 *)(iVar7 + 8) = 1;
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_e8,(char *)(DAT_00022c1c + 0x22130),aaStack_40);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c20 + 0x22140));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_e8,psVar6);
      if (paVar15 != (allocator *)(local_e8 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_e8 + -4);
          *(int *)(local_e8 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_e8 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_e8 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_ec,(char *)(DAT_00022c24 + 0x221ac),aaStack_44);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c28 + 0x221bc));
      LogMessageBuffer::operator<<(pLVar5,local_184);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_ec,psVar6);
      if (paVar15 != (allocator *)(local_ec + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_ec + -4);
          *(int *)(local_ec + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_ec + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_ec + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_f0,(char *)(DAT_00022c2c + 0x2222c),aaStack_48);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c30 + 0x2223c));
      LogMessageBuffer::operator<<(pLVar5,local_180);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_f0,psVar6);
      if (paVar15 != (allocator *)(local_f0 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_f0 + -4);
          *(int *)(local_f0 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_f0 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_f0 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_f4,(char *)(DAT_00022c34 + 0x222ac),aaStack_4c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c38 + 0x222bc));
      LogMessageBuffer::operator<<(pLVar5,local_148);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_f4,psVar6);
      if (paVar15 != (allocator *)(local_f4 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_f4 + -4);
          *(int *)(local_f4 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_f4 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_f4 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_f8,(char *)(DAT_00022c3c + 0x2232c),aaStack_50);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c40 + 0x2233c));
      LogMessageBuffer::operator<<(pLVar5,local_18c[0]);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_f8,psVar6);
      if (paVar15 != (allocator *)(local_f8 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_f8 + -4);
          *(int *)(local_f8 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_f8 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_f8 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_fc,(char *)(DAT_00022c44 + 0x223ac),aaStack_54);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c48 + 0x223bc));
      LogMessageBuffer::operator<<(pLVar5,local_158);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_fc,psVar6);
      if (paVar15 != (allocator *)(local_fc + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_fc + -4);
          *(int *)(local_fc + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_fc + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_fc + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_100,(char *)(DAT_00022c4c + 0x2242c),aaStack_58);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c50 + 0x2243c));
      LogMessageBuffer::operator<<(pLVar5,local_154);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_100,psVar6);
      if (paVar15 != (allocator *)(local_100 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_100 + -4);
          *(int *)(local_100 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_100 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_100 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_104,(char *)(DAT_00022c54 + 0x224ac),aaStack_5c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c58 + 0x224bc));
      LogMessageBuffer::operator<<(pLVar5,local_138);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_104,psVar6);
      if (paVar15 != (allocator *)(local_104 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_104 + -4);
          *(int *)(local_104 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_104 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_104 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_108,(char *)(DAT_00022c5c + 0x2252c),aaStack_60);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c60 + 0x2253c));
      LogMessageBuffer::operator<<(pLVar5,local_170);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_108,psVar6);
      if (paVar15 != (allocator *)(local_108 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_108 + -4);
          *(int *)(local_108 + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_108 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_108 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_10c,(char *)(DAT_00022c64 + 0x225ac),aaStack_64);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c68 + 0x225bc));
      LogMessageBuffer::operator<<
                (pLVar5,*(ulong *)(*(int *)(*(int *)(this + 0x6c) + 0x8c) +
                                   *(int *)(*(int *)(this + 0x6c) + 0x84) * 0x50 + 8));
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_10c,psVar6);
      if (paVar15 != (allocator *)(local_10c + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar11 = *(int *)(local_10c + -4);
          *(int *)(local_10c + -4) = iVar11 + -1;
        }
        else {
          piVar8 = (int *)(local_10c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar11 = *piVar8;
            bVar1 = (bool)hasExclusiveAccess(piVar8);
          } while (!bVar1);
          *piVar8 = iVar11 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar11 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_10c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      iVar11 = **(int **)(this + 0x120);
      piVar13[0xd] = local_184;
      pcVar12 = *(code **)(iVar11 + 0x40);
      *(undefined1 *)(piVar13 + 2) = 1;
      piVar13[0xe] = local_180;
      piVar8 = (int *)(*pcVar12)();
      (**(code **)(*piVar8 + 0x10))(piVar8,piVar13);
      *(undefined1 *)(iVar7 + 0x14) = 1;
      XSync(*(undefined4 *)(this + 0x6c),0);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_110,(char *)(DAT_00022c6c + 0x22688),aaStack_68);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c70 + 0x22698));
      uVar9 = (**(code **)(*piVar13 + 0x18))(piVar13);
      poVar10 = (ostream *)LogMessageBuffer::operator<<(pLVar5,uVar9);
      std::__ostream_insert<char,std::char_traits<char>>
                (poVar10,(char *)(DAT_00022c74 + 0x226cc),0xb);
      std::ostream::_M_insert<unsigned_long>((ulong)poVar10);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_110,psVar6);
      if (paVar15 != (allocator *)(local_110 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar7 = *(int *)(local_110 + -4);
          *(int *)(local_110 + -4) = iVar7 + -1;
        }
        else {
          piVar13 = (int *)(local_110 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar7 = *piVar13;
            bVar1 = (bool)hasExclusiveAccess(piVar13);
          } while (!bVar1);
          *piVar13 = iVar7 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar7 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_110 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_114,(char *)(DAT_00022c78 + 0x22740),aaStack_6c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c7c + 0x22750));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::debug(pLVar2,pvVar4,(string *)&local_114,psVar6);
      if (paVar15 != (allocator *)(local_114 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar7 = *(int *)(local_114 + -4);
          *(int *)(local_114 + -4) = iVar7 + -1;
        }
        else {
          piVar13 = (int *)(local_114 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar7 = *piVar13;
            bVar1 = (bool)hasExclusiveAccess(piVar13);
          } while (!bVar1);
          *piVar13 = iVar7 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar7 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_114 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
    }
    else if (local_138 == 1) {
      LogMessageBuffer::LogMessageBuffer(aLStack_130);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_118,(char *)(DAT_00022bfc + 0x21f38),aaStack_70);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c00 + 0x21f48));
      LogMessageBuffer::operator<<(pLVar5,param_1);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
      Log::info(pLVar2,pvVar4,(string *)&local_118,psVar6);
      if (paVar15 != (allocator *)(local_118 + -0xc)) {
        if (*(int *)(iVar14 + DAT_00022c90) == 0) {
          iVar7 = *(int *)(local_118 + -4);
          *(int *)(local_118 + -4) = iVar7 + -1;
        }
        else {
          piVar13 = (int *)(local_118 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar7 = *piVar13;
            bVar1 = (bool)hasExclusiveAccess(piVar13);
          } while (!bVar1);
          *piVar13 = iVar7 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar7 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_118 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_130);
      iVar7 = XFetchName(*(undefined4 *)(this + 0x6c),param_1,&local_11c);
      if ((-1 < iVar7) && (local_11c != (char *)0x0)) {
        LogMessageBuffer::LogMessageBuffer(aLStack_130);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_120,(char *)(DAT_00022c04 + 0x21fdc),aaStack_74);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c08 + 0x21fec));
        pLVar5 = (LogMessageBuffer *)LogMessageBuffer::operator<<(pLVar5,local_11c);
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
        Log::info(pLVar2,pvVar4,(string *)&local_120,psVar6);
        if (paVar15 != (allocator *)(local_120 + -0xc)) {
          if (*(int *)(iVar14 + DAT_00022c90) == 0) {
            iVar7 = *(int *)(local_120 + -4);
            *(int *)(local_120 + -4) = iVar7 + -1;
          }
          else {
            piVar13 = (int *)(local_120 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar7 = *piVar13;
              bVar1 = (bool)hasExclusiveAccess(piVar13);
            } while (!bVar1);
            *piVar13 = iVar7 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar7 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_120 + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_130);
        iVar7 = strcmp(local_11c,(char *)(DAT_00022c0c + 0x22040));
        if (iVar7 == 0) {
          LogMessageBuffer::LogMessageBuffer(aLStack_130);
          pLVar2 = (Log *)Log::getInstance();
          pLVar3 = (Log *)Log::getInstance();
          pvVar4 = (void *)Log::getLogContext(pLVar3);
          std::string::string((string *)&local_124,(char *)(DAT_00022c10 + 0x22078),aaStack_78);
          pLVar5 = (LogMessageBuffer *)
                   LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022c14 + 0x22088));
          pLVar5 = (LogMessageBuffer *)LogMessageBuffer::operator<<(pLVar5,local_11c);
          pLVar5 = (LogMessageBuffer *)
                   LogMessageBuffer::operator<<(pLVar5,(char *)(DAT_00022c18 + 0x2209c));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
          psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
          Log::info(pLVar2,pvVar4,(string *)&local_124,psVar6);
          if (paVar15 != (allocator *)(local_124 + -0xc)) {
            if (*(int *)(iVar14 + DAT_00022c90) == 0) {
              iVar7 = *(int *)(local_124 + -4);
              *(int *)(local_124 + -4) = iVar7 + -1;
            }
            else {
              piVar13 = (int *)(local_124 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar7 = *piVar13;
                bVar1 = (bool)hasExclusiveAccess(piVar13);
              } while (!bVar1);
              *piVar13 = iVar7 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar7 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_124 + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_130);
          XCompositeUnredirectWindow(*(undefined4 *)(this + 0x6c),param_1,1);
          XMapRaised(*(undefined4 *)(this + 0x6c),param_1);
        }
      }
    }
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_130);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_128,(char *)(DAT_00022be4 + 0x21d3c),aaStack_7c);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_130,(char *)(DAT_00022be8 + 0x21d4c));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_130);
  Log::debug(pLVar2,pvVar4,(string *)&local_128,psVar6);
  if (paVar15 != (allocator *)(local_128 + -0xc)) {
    if (*(int *)(iVar14 + DAT_00022c90) == 0) {
      iVar14 = *(int *)(local_128 + -4);
      *(int *)(local_128 + -4) = iVar14 + -1;
    }
    else {
      piVar13 = (int *)(local_128 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar14 = *piVar13;
        bVar1 = (bool)hasExclusiveAccess(piVar13);
      } while (!bVar1);
      *piVar13 = iVar14 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar14 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_128 + -0xc));
    }
  }
LAB_00021d80:
  LogMessageBuffer::~LogMessageBuffer(aLStack_130);
  return;
}

 (GhidraScript)  