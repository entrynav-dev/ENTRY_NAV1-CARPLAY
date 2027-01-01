
/* GLESGraphicsystem::init(_XDisplay*, unsigned long) */

undefined4 __thiscall
GLESGraphicsystem::init(GLESGraphicsystem *this,_XDisplay *param_1,ulong param_2)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  ostream *poVar7;
  int iVar8;
  uint uVar9;
  int *piVar10;
  allocator *paVar11;
  int iVar12;
  undefined4 local_140;
  undefined4 uStack_13c;
  undefined4 uStack_138;
  undefined4 uStack_134;
  undefined4 local_130;
  undefined4 uStack_12c;
  undefined4 uStack_128;
  undefined4 uStack_124;
  undefined4 local_120;
  undefined4 local_11c;
  undefined4 uStack_118;
  undefined4 uStack_114;
  undefined4 local_110;
  undefined4 uStack_10c;
  undefined4 uStack_108;
  LogMessageBuffer aLStack_104 [8];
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
  int local_d4;
  int local_d0;
  int local_cc;
  int local_c8;
  int local_c4;
  int local_c0;
  int local_bc;
  int local_b8;
  undefined1 auStack_b4 [4];
  undefined1 auStack_b0 [4];
  int local_ac [18];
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
  allocator aaStack_2c [4];
  allocator aaStack_28 [4];
  allocator aaStack_24 [8];
  
  iVar12 = DAT_0001a7c4;
  *(_XDisplay **)(this + 0x14) = param_1;
  *(ulong *)(this + 0x18) = param_2;
  iVar12 = iVar12 + 0x19888;
  LogMessageBuffer::LogMessageBuffer(aLStack_104);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)local_ac,(char *)(DAT_0001a7c8 + 0x198b0),aaStack_24);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7cc + 0x198c0));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
  Log::info(pLVar2,pvVar4,(string *)local_ac,psVar6);
  paVar11 = *(allocator **)(iVar12 + DAT_0001a7d0);
  if ((allocator *)(local_ac[0] + -0xc) != paVar11) {
    if (*(int *)(iVar12 + DAT_0001a860) == 0) {
      iVar8 = *(int *)(local_ac[0] + -4);
      *(int *)(local_ac[0] + -4) = iVar8 + -1;
    }
    else {
      piVar10 = (int *)(local_ac[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar10;
        bVar1 = (bool)hasExclusiveAccess(piVar10);
      } while (!bVar1);
      *piVar10 = iVar8 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_ac[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_104);
  LogMessageBuffer::LogMessageBuffer(aLStack_104);
  pLVar2 = (Log *)Log::getInstance();
  pLVar3 = (Log *)Log::getInstance();
  pvVar4 = (void *)Log::getLogContext(pLVar3);
  std::string::string((string *)&local_b8,(char *)(DAT_0001a7d4 + 0x19934),aaStack_28);
  pLVar5 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7d8 + 0x19944));
  poVar7 = LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
  std::ostream::_M_insert<void_const*>(poVar7);
  psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
  Log::debug(pLVar2,pvVar4,(string *)&local_b8,psVar6);
  if (paVar11 != (allocator *)(local_b8 + -0xc)) {
    if (*(int *)(iVar12 + DAT_0001a860) == 0) {
      iVar8 = *(int *)(local_b8 + -4);
      *(int *)(local_b8 + -4) = iVar8 + -1;
    }
    else {
      piVar10 = (int *)(local_b8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar10;
        bVar1 = (bool)hasExclusiveAccess(piVar10);
      } while (!bVar1);
      *piVar10 = iVar8 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_b8 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_104);
  iVar8 = eglGetDisplay(*(undefined4 *)(this + 0x14));
  *(int *)(this + 0x30) = iVar8;
  if (iVar8 == 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_104);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_bc,(char *)(DAT_0001a840 + 0x1a100),aaStack_2c);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a844 + 0x1a110));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
    Log::error(pLVar2,pvVar4,(string *)&local_bc,psVar6);
    if (paVar11 != (allocator *)(local_bc + -0xc)) {
      if (*(int *)(iVar12 + DAT_0001a860) == 0) {
        iVar12 = *(int *)(local_bc + -4);
        *(int *)(local_bc + -4) = iVar12 + -1;
      }
      else {
        piVar10 = (int *)(local_bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar10;
          bVar1 = (bool)hasExclusiveAccess(piVar10);
        } while (!bVar1);
        *piVar10 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_bc + -0xc));
      }
    }
  }
  else {
    LogMessageBuffer::LogMessageBuffer(aLStack_104);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)&local_c0,(char *)(DAT_0001a7dc + 0x199cc),aaStack_30);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7e0 + 0x199dc));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
    Log::debug(pLVar2,pvVar4,(string *)&local_c0,psVar6);
    if (paVar11 != (allocator *)(local_c0 + -0xc)) {
      if (*(int *)(iVar12 + DAT_0001a860) == 0) {
        iVar8 = *(int *)(local_c0 + -4);
        *(int *)(local_c0 + -4) = iVar8 + -1;
      }
      else {
        piVar10 = (int *)(local_c0 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar8 = *piVar10;
          bVar1 = (bool)hasExclusiveAccess(piVar10);
        } while (!bVar1);
        *piVar10 = iVar8 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar8 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_c0 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_104);
    iVar8 = eglInitialize(*(undefined4 *)(this + 0x30),auStack_b0,auStack_b4);
    if (iVar8 == 0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_104);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_c4,(char *)(DAT_0001a800 + 0x19c38),aaStack_34);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a804 + 0x19c48));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
      Log::error(pLVar2,pvVar4,(string *)&local_c4,psVar6);
      if (paVar11 != (allocator *)(local_c4 + -0xc)) {
        if (*(int *)(iVar12 + DAT_0001a860) == 0) {
          iVar12 = *(int *)(local_c4 + -4);
          *(int *)(local_c4 + -4) = iVar12 + -1;
        }
        else {
          piVar10 = (int *)(local_c4 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_c4 + -0xc));
        }
      }
    }
    else {
      LogMessageBuffer::LogMessageBuffer(aLStack_104);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_c8,(char *)(DAT_0001a7e4 + 0x19a60),aaStack_38);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7e8 + 0x19a70));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
      Log::debug(pLVar2,pvVar4,(string *)&local_c8,psVar6);
      if (paVar11 != (allocator *)(local_c8 + -0xc)) {
        if (*(int *)(iVar12 + DAT_0001a860) == 0) {
          iVar8 = *(int *)(local_c8 + -4);
          *(int *)(local_c8 + -4) = iVar8 + -1;
        }
        else {
          piVar10 = (int *)(local_c8 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar8 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar8 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar8 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_c8 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_104);
      eglBindAPI(0x30a0);
      local_140 = *(undefined4 *)(DAT_0001a7ec + 0x19c48);
      uStack_13c = *(undefined4 *)(DAT_0001a7ec + 0x19c4c);
      uStack_138 = *(undefined4 *)(DAT_0001a7ec + 0x19c50);
      uStack_134 = *(undefined4 *)(DAT_0001a7ec + 0x19c54);
      local_130 = *(undefined4 *)(DAT_0001a7ec + 0x19c58);
      uStack_12c = *(undefined4 *)(DAT_0001a7ec + 0x19c5c);
      uStack_128 = *(undefined4 *)(DAT_0001a7ec + 0x19c60);
      uStack_124 = *(undefined4 *)(DAT_0001a7ec + 0x19c64);
      local_120 = *(undefined4 *)(DAT_0001a7ec + 0x19c68);
      LogMessageBuffer::LogMessageBuffer(aLStack_104);
      pLVar2 = (Log *)Log::getInstance();
      pLVar3 = (Log *)Log::getInstance();
      pvVar4 = (void *)Log::getLogContext(pLVar3);
      std::string::string((string *)&local_cc,(char *)(DAT_0001a7f0 + 0x19b10),aaStack_3c);
      pLVar5 = (LogMessageBuffer *)
               LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7f4 + 0x19b20));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
      psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
      Log::debug(pLVar2,pvVar4,(string *)&local_cc,psVar6);
      if (paVar11 != (allocator *)(local_cc + -0xc)) {
        if (*(int *)(iVar12 + DAT_0001a860) == 0) {
          iVar8 = *(int *)(local_cc + -4);
          *(int *)(local_cc + -4) = iVar8 + -1;
        }
        else {
          piVar10 = (int *)(local_cc + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar8 = *piVar10;
            bVar1 = (bool)hasExclusiveAccess(piVar10);
          } while (!bVar1);
          *piVar10 = iVar8 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar8 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_cc + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_104);
      iVar8 = eglChooseConfig(*(undefined4 *)(this + 0x30),&local_140,this + 0x20,1,&local_d0);
      if ((iVar8 == 0) || (local_d0 != 1)) {
        LogMessageBuffer::LogMessageBuffer(aLStack_104);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_d4,(char *)(DAT_0001a7f8 + 0x19bb0),aaStack_40);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a7fc + 0x19bc0));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
        Log::debug(pLVar2,pvVar4,(string *)&local_d4,psVar6);
        if (paVar11 != (allocator *)(local_d4 + -0xc)) {
          if (*(int *)(iVar12 + DAT_0001a860) == 0) {
            iVar12 = *(int *)(local_d4 + -4);
            *(int *)(local_d4 + -4) = iVar12 + -1;
          }
          else {
            piVar10 = (int *)(local_d4 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar12 = *piVar10;
              bVar1 = (bool)hasExclusiveAccess(piVar10);
            } while (!bVar1);
            *piVar10 = iVar12 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar12 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_d4 + -0xc));
          }
        }
      }
      else {
        local_d8 = 0;
        eglGetConfigAttrib(*(undefined4 *)(this + 0x30),*(undefined4 *)(this + 0x20),0x3028);
        local_110 = *(undefined4 *)(DAT_0001a808 + 0x19eb0);
        uStack_10c = *(undefined4 *)(DAT_0001a808 + 0x19eb4);
        uStack_108 = *(undefined4 *)(DAT_0001a808 + 0x19eb8);
        LogMessageBuffer::LogMessageBuffer(aLStack_104);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_dc,(char *)(DAT_0001a80c + 0x19d38),aaStack_44);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a810 + 0x19d48));
        LogMessageBuffer::operator<<(pLVar5,local_d8);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
        Log::debug(pLVar2,pvVar4,(string *)&local_dc,psVar6);
        if (paVar11 != (allocator *)(local_dc + -0xc)) {
          if (*(int *)(iVar12 + DAT_0001a860) == 0) {
            iVar8 = *(int *)(local_dc + -4);
            *(int *)(local_dc + -4) = iVar8 + -1;
          }
          else {
            piVar10 = (int *)(local_dc + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar8 = *piVar10;
              bVar1 = (bool)hasExclusiveAccess(piVar10);
            } while (!bVar1);
            *piVar10 = iVar8 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar8 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_dc + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_104);
        LogMessageBuffer::LogMessageBuffer(aLStack_104);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_e0,(char *)(DAT_0001a814 + 0x19db8),aaStack_48);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a818 + 0x19dc8));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
        Log::debug(pLVar2,pvVar4,(string *)&local_e0,psVar6);
        if (paVar11 != (allocator *)(local_e0 + -0xc)) {
          if (*(int *)(iVar12 + DAT_0001a860) == 0) {
            iVar8 = *(int *)(local_e0 + -4);
            *(int *)(local_e0 + -4) = iVar8 + -1;
          }
          else {
            piVar10 = (int *)(local_e0 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar8 = *piVar10;
              bVar1 = (bool)hasExclusiveAccess(piVar10);
            } while (!bVar1);
            *piVar10 = iVar8 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar8 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_e0 + -0xc));
          }
        }
        LogMessageBuffer::~LogMessageBuffer(aLStack_104);
        iVar8 = eglCreateWindowSurface
                          (*(undefined4 *)(this + 0x30),*(undefined4 *)(this + 0x20),
                           *(undefined4 *)(this + 0x18),&local_110);
        *(int *)(this + 0x28) = iVar8;
        if (iVar8 == 0) {
          uVar9 = eglGetError();
          LogMessageBuffer::LogMessageBuffer(aLStack_104);
          pLVar2 = (Log *)Log::getInstance();
          pLVar3 = (Log *)Log::getInstance();
          pvVar4 = (void *)Log::getLogContext(pLVar3);
          std::string::string((string *)&local_e4,(char *)(DAT_0001a850 + 0x1a24c),aaStack_4c);
          pLVar5 = (LogMessageBuffer *)
                   LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a854 + 0x1a25c));
          LogMessageBuffer::operator<<(pLVar5,uVar9);
          psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
          Log::error(pLVar2,pvVar4,(string *)&local_e4,psVar6);
          if (paVar11 != (allocator *)(local_e4 + -0xc)) {
            if (*(int *)(iVar12 + DAT_0001a860) == 0) {
              iVar12 = *(int *)(local_e4 + -4);
              *(int *)(local_e4 + -4) = iVar12 + -1;
            }
            else {
              piVar10 = (int *)(local_e4 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar12 = *piVar10;
                bVar1 = (bool)hasExclusiveAccess(piVar10);
              } while (!bVar1);
              *piVar10 = iVar12 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar12 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_e4 + -0xc));
            }
          }
        }
        else {
          LogMessageBuffer::LogMessageBuffer(aLStack_104);
          pLVar2 = (Log *)Log::getInstance();
          pLVar3 = (Log *)Log::getInstance();
          pvVar4 = (void *)Log::getLogContext(pLVar3);
          std::string::string((string *)&local_e8,(char *)(DAT_0001a81c + 0x19e54),aaStack_50);
          pLVar5 = (LogMessageBuffer *)
                   LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a820 + 0x19e64));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
          psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
          Log::debug(pLVar2,pvVar4,(string *)&local_e8,psVar6);
          if (paVar11 != (allocator *)(local_e8 + -0xc)) {
            if (*(int *)(iVar12 + DAT_0001a860) == 0) {
              iVar8 = *(int *)(local_e8 + -4);
              *(int *)(local_e8 + -4) = iVar8 + -1;
            }
            else {
              piVar10 = (int *)(local_e8 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar8 = *piVar10;
                bVar1 = (bool)hasExclusiveAccess(piVar10);
              } while (!bVar1);
              *piVar10 = iVar8 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar8 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_e8 + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_104);
          local_11c = *(undefined4 *)(DAT_0001a824 + 0x1a058);
          uStack_118 = *(undefined4 *)(DAT_0001a824 + 0x1a05c);
          uStack_114 = *(undefined4 *)(DAT_0001a824 + 0x1a060);
          iVar8 = eglCreateContext(*(undefined4 *)(this + 0x30),*(undefined4 *)(this + 0x20),0,
                                   &local_11c);
          *(int *)(this + 0x24) = iVar8;
          if (iVar8 == 0) {
            LogMessageBuffer::LogMessageBuffer(aLStack_104);
            pLVar2 = (Log *)Log::getInstance();
            pLVar3 = (Log *)Log::getInstance();
            pvVar4 = (void *)Log::getLogContext(pLVar3);
            std::string::string((string *)&local_ec,(char *)(DAT_0001a858 + 0x1a310),aaStack_54);
            pLVar5 = (LogMessageBuffer *)
                     LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a85c + 0x1a320));
            LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
            psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
            Log::error(pLVar2,pvVar4,(string *)&local_ec,psVar6);
            if (paVar11 != (allocator *)(local_ec + -0xc)) {
              if (*(int *)(iVar12 + DAT_0001a860) == 0) {
                iVar12 = *(int *)(local_ec + -4);
                *(int *)(local_ec + -4) = iVar12 + -1;
              }
              else {
                piVar10 = (int *)(local_ec + -4);
                DataMemoryBarrier(0xf);
                do {
                  iVar12 = *piVar10;
                  bVar1 = (bool)hasExclusiveAccess(piVar10);
                } while (!bVar1);
                *piVar10 = iVar12 + -1;
                DataMemoryBarrier(0xf);
              }
              if (iVar12 < 1) {
                std::string::_Rep::_M_destroy((allocator *)(local_ec + -0xc));
              }
            }
          }
          else {
            LogMessageBuffer::LogMessageBuffer(aLStack_104);
            pLVar2 = (Log *)Log::getInstance();
            pLVar3 = (Log *)Log::getInstance();
            pvVar4 = (void *)Log::getLogContext(pLVar3);
            std::string::string((string *)&local_f0,(char *)(DAT_0001a828 + 0x19f08),aaStack_58);
            pLVar5 = (LogMessageBuffer *)
                     LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a82c + 0x19f18));
            LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
            psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
            Log::debug(pLVar2,pvVar4,(string *)&local_f0,psVar6);
            if (paVar11 != (allocator *)(local_f0 + -0xc)) {
              if (*(int *)(iVar12 + DAT_0001a860) == 0) {
                iVar8 = *(int *)(local_f0 + -4);
                *(int *)(local_f0 + -4) = iVar8 + -1;
              }
              else {
                piVar10 = (int *)(local_f0 + -4);
                DataMemoryBarrier(0xf);
                do {
                  iVar8 = *piVar10;
                  bVar1 = (bool)hasExclusiveAccess(piVar10);
                } while (!bVar1);
                *piVar10 = iVar8 + -1;
                DataMemoryBarrier(0xf);
              }
              if (iVar8 < 1) {
                std::string::_Rep::_M_destroy((allocator *)(local_f0 + -0xc));
              }
            }
            LogMessageBuffer::~LogMessageBuffer(aLStack_104);
            eglMakeCurrent(*(undefined4 *)(this + 0x30),*(undefined4 *)(this + 0x28),
                           *(undefined4 *)(this + 0x28),*(undefined4 *)(this + 0x24));
            LogMessageBuffer::LogMessageBuffer(aLStack_104);
            pLVar2 = (Log *)Log::getInstance();
            pLVar3 = (Log *)Log::getInstance();
            pvVar4 = (void *)Log::getLogContext(pLVar3);
            std::string::string((string *)&local_f4,(char *)(DAT_0001a830 + 0x19f98),aaStack_5c);
            pLVar5 = (LogMessageBuffer *)
                     LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a834 + 0x19fa8));
            LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
            psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
            Log::debug(pLVar2,pvVar4,(string *)&local_f4,psVar6);
            if (paVar11 != (allocator *)(local_f4 + -0xc)) {
              if (*(int *)(iVar12 + DAT_0001a860) == 0) {
                iVar8 = *(int *)(local_f4 + -4);
                *(int *)(local_f4 + -4) = iVar8 + -1;
              }
              else {
                piVar10 = (int *)(local_f4 + -4);
                DataMemoryBarrier(0xf);
                do {
                  iVar8 = *piVar10;
                  bVar1 = (bool)hasExclusiveAccess(piVar10);
                } while (!bVar1);
                *piVar10 = iVar8 + -1;
                DataMemoryBarrier(0xf);
              }
              if (iVar8 < 1) {
                std::string::_Rep::_M_destroy((allocator *)(local_f4 + -0xc));
              }
            }
            LogMessageBuffer::~LogMessageBuffer(aLStack_104);
            eglSwapInterval(*(undefined4 *)(this + 0x30),1);
            iVar8 = (**(code **)(*(int *)this + 0x48))
                              (this,*(undefined4 *)(this + 0xc),*(undefined4 *)(this + 0x10));
            if (iVar8 != 0) {
              LogMessageBuffer::LogMessageBuffer(aLStack_104);
              pLVar2 = (Log *)Log::getInstance();
              pLVar3 = (Log *)Log::getInstance();
              pvVar4 = (void *)Log::getLogContext(pLVar3);
              std::string::string((string *)&local_fc,(char *)(DAT_0001a848 + 0x1a1c0),aaStack_64);
              pLVar5 = (LogMessageBuffer *)
                       LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a84c + 0x1a1d0));
              LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
              psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
              Log::info(pLVar2,pvVar4,(string *)&local_fc,psVar6);
              if (paVar11 != (allocator *)(local_fc + -0xc)) {
                if (*(int *)(iVar12 + DAT_0001a860) == 0) {
                  iVar12 = *(int *)(local_fc + -4);
                  *(int *)(local_fc + -4) = iVar12 + -1;
                }
                else {
                  piVar10 = (int *)(local_fc + -4);
                  DataMemoryBarrier(0xf);
                  do {
                    iVar12 = *piVar10;
                    bVar1 = (bool)hasExclusiveAccess(piVar10);
                  } while (!bVar1);
                  *piVar10 = iVar12 + -1;
                  DataMemoryBarrier(0xf);
                }
                if (iVar12 < 1) {
                  std::string::_Rep::_M_destroy((allocator *)(local_fc + -0xc));
                }
              }
              LogMessageBuffer::~LogMessageBuffer(aLStack_104);
              return 1;
            }
            LogMessageBuffer::LogMessageBuffer(aLStack_104);
            pLVar2 = (Log *)Log::getInstance();
            pLVar3 = (Log *)Log::getInstance();
            pvVar4 = (void *)Log::getLogContext(pLVar3);
            std::string::string((string *)&local_f8,(char *)(DAT_0001a838 + 0x1a040),aaStack_60);
            pLVar5 = (LogMessageBuffer *)
                     LogMessageBuffer::operator<<(aLStack_104,(char *)(DAT_0001a83c + 0x1a050));
            LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
            psVar6 = (string *)LogMessageBuffer::str((ostream *)aLStack_104);
            Log::error(pLVar2,pvVar4,(string *)&local_f8,psVar6);
            if (paVar11 != (allocator *)(local_f8 + -0xc)) {
              if (*(int *)(iVar12 + DAT_0001a860) == 0) {
                iVar12 = *(int *)(local_f8 + -4);
                *(int *)(local_f8 + -4) = iVar12 + -1;
              }
              else {
                piVar10 = (int *)(local_f8 + -4);
                DataMemoryBarrier(0xf);
                do {
                  iVar12 = *piVar10;
                  bVar1 = (bool)hasExclusiveAccess(piVar10);
                } while (!bVar1);
                *piVar10 = iVar12 + -1;
                DataMemoryBarrier(0xf);
              }
              if (iVar12 < 1) {
                std::string::_Rep::_M_destroy((allocator *)(local_f8 + -0xc));
              }
            }
          }
        }
      }
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_104);
  return 0;
}

 (GhidraScript)  