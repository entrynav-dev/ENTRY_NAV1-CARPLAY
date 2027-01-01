
/* X11WindowSystem::EventLoop() */

undefined4 __thiscall X11WindowSystem::EventLoop(X11WindowSystem *this)

{
  bool bVar1;
  short sVar2;
  short sVar3;
  short sVar4;
  short sVar5;
  byte bVar6;
  Log *pLVar7;
  Log *pLVar8;
  void *pvVar9;
  LogMessageBuffer *pLVar10;
  string *psVar11;
  int iVar12;
  Surface *pSVar13;
  ostream *poVar14;
  undefined4 uVar15;
  _List_node_base *p_Var16;
  int *piVar17;
  uint uVar18;
  uint uVar19;
  char *pcVar20;
  char *pcVar21;
  char *pcVar22;
  undefined4 *puVar23;
  uint uVar24;
  int *piVar25;
  int iVar26;
  pthread_mutex_t *__mutex;
  uint uVar27;
  allocator *paVar28;
  int iVar29;
  uint uVar30;
  X11WindowSystem XVar31;
  undefined4 uStack_270;
  fd_set local_26c;
  int local_1ec [4];
  ulong local_1dc;
  ulong local_1d8;
  short local_1c8;
  short local_1c6;
  short local_1c0;
  short local_1be;
  ushort local_1bc;
  ushort local_1ba;
  LogMessageBuffer aLStack_18c [8];
  short sStack_184;
  short sStack_182;
  timeval local_17c;
  int local_174;
  int local_170;
  int local_16c;
  int local_168;
  int local_164;
  int local_160;
  int local_15c;
  int local_158;
  undefined1 auStack_154 [4];
  string asStack_150 [4];
  int local_14c;
  int local_148;
  int local_144;
  int local_140;
  int local_13c;
  int local_138;
  int local_134;
  int local_130;
  int local_12c;
  int local_128;
  int local_124;
  int local_120;
  string asStack_11c [4];
  string asStack_118 [4];
  string asStack_114 [4];
  string asStack_110 [4];
  int local_10c;
  int local_108;
  int local_104;
  int local_100 [25];
  allocator aaStack_9c [4];
  allocator aaStack_98 [4];
  allocator aaStack_94 [4];
  allocator aaStack_90 [4];
  allocator aaStack_8c [4];
  allocator aaStack_88 [4];
  allocator aaStack_84 [4];
  allocator aaStack_80 [4];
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
  
  iVar29 = DAT_00026af4 + 0x25fd4;
  LogMessageBuffer::LogMessageBuffer(aLStack_18c);
  pLVar7 = (Log *)Log::getInstance();
  pLVar8 = (Log *)Log::getInstance();
  pvVar9 = (void *)Log::getLogContext(pLVar8);
  std::string::string((string *)local_100,(char *)(DAT_00026af8 + 0x25ffc),aaStack_2c);
  pLVar10 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026afc + 0x2600c));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
  psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
  Log::info(pLVar7,pvVar9,(string *)local_100,psVar11);
  paVar28 = *(allocator **)(iVar29 + DAT_00026b00);
  if ((allocator *)(local_100[0] + -0xc) != paVar28) {
    if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
      iVar12 = *(int *)(local_100[0] + -4);
      *(int *)(local_100[0] + -4) = iVar12 + -1;
    }
    else {
      piVar17 = (int *)(local_100[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_100[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
  __mutex = (pthread_mutex_t *)(this + 0x8c);
  pthread_mutex_lock((pthread_mutex_t *)(this + 0xa4));
  pthread_mutex_lock(__mutex);
  XSetErrorHandler(*(undefined4 *)(iVar29 + DAT_00026b04));
  LogMessageBuffer::LogMessageBuffer(aLStack_18c);
  pLVar7 = (Log *)Log::getInstance();
  pLVar8 = (Log *)Log::getInstance();
  pvVar9 = (void *)Log::getLogContext(pLVar8);
  std::string::string((string *)&local_104,(char *)(DAT_00026b08 + 0x260a4),aaStack_30);
  pLVar10 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b0c + 0x260b4));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
  psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
  Log::debug(pLVar7,pvVar9,(string *)&local_104,psVar11);
  if (paVar28 != (allocator *)(local_104 + -0xc)) {
    if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
      iVar12 = *(int *)(local_104 + -4);
      *(int *)(local_104 + -4) = iVar12 + -1;
    }
    else {
      piVar17 = (int *)(local_104 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_104 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
  bVar6 = OpenDisplayConnection(this);
  XVar31 = (X11WindowSystem)0x0;
  if ((bVar6 & 1) != 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_108,(char *)(DAT_00026b10 + 0x26130),aaStack_34);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b14 + 0x26140));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_108,psVar11);
    if (paVar28 != (allocator *)(local_108 + -0xc)) {
      if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
        iVar12 = *(int *)(local_108 + -4);
        *(int *)(local_108 + -4) = iVar12 + -1;
      }
      else {
        piVar17 = (int *)(local_108 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_108 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    bVar6 = checkForCompositeExtension(this);
    XVar31 = (X11WindowSystem)0x0;
    if ((bVar6 & 1) != 0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_18c);
      pLVar7 = (Log *)Log::getInstance();
      pLVar8 = (Log *)Log::getInstance();
      pvVar9 = (void *)Log::getLogContext(pLVar8);
      std::string::string((string *)&local_10c,(char *)(DAT_00026bfc + 0x27420),aaStack_38);
      pLVar10 = (LogMessageBuffer *)
                LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c00 + 0x27430));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
      psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
      Log::debug(pLVar7,pvVar9,(string *)&local_10c,psVar11);
      if (paVar28 != (allocator *)(local_10c + -0xc)) {
        if (*(int *)(iVar29 + DAT_0002841c) == 0) {
          iVar12 = *(int *)(local_10c + -4);
          *(int *)(local_10c + -4) = iVar12 + -1;
        }
        else {
          piVar17 = (int *)(local_10c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar17;
            bVar1 = (bool)hasExclusiveAccess(piVar17);
          } while (!bVar1);
          *piVar17 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_10c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
      bVar6 = checkForDamageExtension(this);
      XVar31 = (X11WindowSystem)0x0;
      if ((bVar6 & 1) != 0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_18c);
        pLVar7 = (Log *)Log::getInstance();
        pLVar8 = (Log *)Log::getInstance();
        pvVar9 = (void *)Log::getLogContext(pLVar8);
        std::string::string(asStack_110,(char *)(DAT_00026c04 + 0x274ac),aaStack_3c);
        pLVar10 = (LogMessageBuffer *)
                  LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c08 + 0x274bc));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
        psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
        Log::debug(pLVar7,pvVar9,asStack_110,psVar11);
        std::string::~string(asStack_110);
        LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
        bVar6 = (**(code **)(*(int *)this + 0x28))(this);
        XVar31 = (X11WindowSystem)0x0;
        if ((bVar6 & 1) != 0) {
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string(asStack_114,(char *)(DAT_00026c0c + 0x27538),aaStack_40);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c10 + 0x27548));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::info(pLVar7,pvVar9,asStack_114,psVar11);
          std::string::~string(asStack_114);
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string(asStack_118,(char *)(DAT_00026c14 + 0x275ac),aaStack_44);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c18 + 0x275bc));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,asStack_118,psVar11);
          std::string::~string(asStack_118);
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          bVar6 = (**(code **)**(undefined4 **)(this + 0x120))
                            (*(undefined4 **)(this + 0x120),*(undefined4 *)(this + 0x6c),
                             *(undefined4 *)(this + 0x80));
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string(asStack_11c,(char *)(DAT_00026c1c + 0x2763c),aaStack_48);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c20 + 0x2764c));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,asStack_11c,psVar11);
          XVar31 = (X11WindowSystem)(bVar6 & 1);
          std::string::~string(asStack_11c);
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
        }
      }
    }
  }
  this[0x59] = XVar31;
  pthread_cond_signal((pthread_cond_t *)(this + 0xc0));
  pthread_mutex_unlock((pthread_mutex_t *)(this + 0xa4));
  LogMessageBuffer::LogMessageBuffer(aLStack_18c);
  pLVar7 = (Log *)Log::getInstance();
  pLVar8 = (Log *)Log::getInstance();
  pvVar9 = (void *)Log::getLogContext(pLVar8);
  std::string::string((string *)&local_120,(char *)(DAT_00026b18 + 0x261d0),aaStack_4c);
  pLVar10 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b1c + 0x261e0));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
  psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
  Log::debug(pLVar7,pvVar9,(string *)&local_120,psVar11);
  if (paVar28 != (allocator *)(local_120 + -0xc)) {
    if (*(int *)(iVar29 + DAT_0002841c) == 0) {
      iVar12 = *(int *)(local_120 + -4);
      *(int *)(local_120 + -4) = iVar12 + -1;
    }
    else {
      piVar17 = (int *)(local_120 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_120 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
  pthread_cond_wait((pthread_cond_t *)(this + 0xf0),__mutex);
  pthread_mutex_unlock(__mutex);
  LogMessageBuffer::LogMessageBuffer(aLStack_18c);
  pLVar7 = (Log *)Log::getInstance();
  pLVar8 = (Log *)Log::getInstance();
  pvVar9 = (void *)Log::getLogContext(pLVar8);
  std::string::string((string *)&local_124,(char *)(DAT_00026b20 + 0x26260),aaStack_50);
  pLVar10 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b24 + 0x26270));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
  psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
  Log::debug(pLVar7,pvVar9,(string *)&local_124,psVar11);
  if (paVar28 != (allocator *)(local_124 + -0xc)) {
    if (*(int *)(iVar29 + DAT_0002841c) == 0) {
      iVar12 = *(int *)(local_124 + -4);
      *(int *)(local_124 + -4) = iVar12 + -1;
    }
    else {
      piVar17 = (int *)(local_124 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_124 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
  gettimeofday((timeval *)(DAT_00026b28 + 0x263cc),(__timezone_ptr_t)0x0);
  piVar17 = (int *)0x0;
  if (this[0x2c] != (X11WindowSystem)0x0) {
    piVar17 = (int *)(**(code **)(**(int **)(this + 8) + 8))(*(int **)(this + 8),0,0);
    (**(code **)(*piVar17 + 8))(0);
    iVar12 = *(int *)(this + 0x30);
    iVar26 = *(int *)(this + 0x34);
    if ((((piVar17[0x17] != 0) || (piVar17[0x18] != 0)) || (iVar12 != piVar17[0x19])) ||
       (iVar26 != piVar17[0x1a])) {
      piVar17[0x19] = iVar12;
      piVar17[0x17] = 0;
      piVar17[0x18] = 0;
      piVar17[0x1a] = iVar26;
      *(undefined1 *)(piVar17 + 2) = 1;
    }
    if (((piVar17[0x13] != 0) || (piVar17[0x14] != 0)) ||
       ((iVar12 != piVar17[0x15] || (iVar26 != piVar17[0x16])))) {
      piVar17[0x16] = iVar26;
      piVar17[0x13] = 0;
      piVar17[0x14] = 0;
      piVar17[0x15] = iVar12;
      *(undefined1 *)(piVar17 + 2) = 1;
    }
    (**(code **)(**(int **)(this + 8) + 0x4c))();
    p_Var16 = operator_new(0xc);
    if (p_Var16 != (_List_node_base *)0xfffffff8) {
      *(int **)(p_Var16 + 8) = piVar17;
    }
    std::_List_node_base::_M_hook(p_Var16);
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_18c);
  pLVar7 = (Log *)Log::getInstance();
  pLVar8 = (Log *)Log::getInstance();
  pvVar9 = (void *)Log::getLogContext(pLVar8);
  std::string::string((string *)&local_128,(char *)(DAT_00026b2c + 0x262fc),aaStack_54);
  pLVar10 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b30 + 0x2630c));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
  psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
  Log::info(pLVar7,pvVar9,(string *)&local_128,psVar11);
  if (paVar28 != (allocator *)(local_128 + -0xc)) {
    if (*(int *)(iVar29 + DAT_0002841c) == 0) {
      iVar12 = *(int *)(local_128 + -4);
      *(int *)(local_128 + -4) = iVar12 + -1;
    }
    else {
      piVar25 = (int *)(local_128 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar12 = *piVar25;
        bVar1 = (bool)hasExclusiveAccess(piVar25);
      } while (!bVar1);
      *piVar25 = iVar12 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar12 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_128 + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
  (**(code **)(**(int **)(this + 0x120) + 0x30))();
  (**(code **)(**(int **)(this + 0x120) + 0x34))();
  XFlush(*(undefined4 *)(this + 0x6c));
  uVar18 = *(uint *)(*(int *)(this + 0x6c) + 8);
  uVar30 = uVar18 + 0x1f;
  if (-1 < (int)uVar18) {
    uVar30 = uVar18;
  }
  uVar19 = uVar18 & 0x8000001f;
  if ((int)uVar19 < 0) {
    uVar19 = ~(~((uVar19 - 1) * 0x8000000) >> 0x1b) + 1;
  }
  pcVar20 = (char *)(DAT_00026b34 + 0x263b4);
  pcVar21 = (char *)(DAT_00026b38 + 0x263c0);
  pcVar22 = (char *)(DAT_00026b3c + 0x263cc);
LAB_000263cc:
  XVar31 = this[0x58];
joined_r0x000263d4:
  if (XVar31 == (X11WindowSystem)0x0) {
    cleanup(this);
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_174,(char *)(DAT_00026b48 + 0x265d4),aaStack_9c);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b4c + 0x265e4));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_174,psVar11);
    if (paVar28 != (allocator *)(local_174 + -0xc)) {
      if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
        iVar29 = *(int *)(local_174 + -4);
        *(int *)(local_174 + -4) = iVar29 + -1;
      }
      else {
        piVar17 = (int *)(local_174 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar29 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar29 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar29 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_174 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    return 0;
  }
  puVar23 = &uStack_270;
  *(int *)(this + 100) = *(int *)(this + 100) + 1;
  do {
    puVar23 = puVar23 + 1;
    *puVar23 = 0;
  } while (puVar23 != local_26c.fds_bits + 0x1f);
  iVar12 = *(int *)(this + 0x68);
  local_26c.fds_bits[(int)uVar30 >> 5] = 1 << (uVar19 & 0xff) | local_26c.fds_bits[(int)uVar30 >> 5]
  ;
  if ((0 < iVar12) && (iVar12 = XPending(*(undefined4 *)(this + 0x6c)), iVar12 == 0)) {
    local_17c.tv_sec = *(int *)(this + 0x68) / 1000;
    local_17c.tv_usec = (*(int *)(this + 0x68) % 1000) * 1000;
    iVar12 = select(uVar18 + 1,&local_26c,(fd_set *)0x0,(fd_set *)0x0,&local_17c);
    if (iVar12 == 0) {
      LogMessageBuffer::LogMessageBuffer(aLStack_18c);
      pLVar7 = (Log *)Log::getInstance();
      pLVar8 = (Log *)Log::getInstance();
      pvVar9 = (void *)Log::getLogContext(pLVar8);
      std::string::string((string *)&local_12c,(char *)(DAT_00026be0 + 0x27218),aaStack_58);
      pLVar10 = (LogMessageBuffer *)
                LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026be4 + 0x27228));
      poVar14 = (ostream *)LogMessageBuffer::operator<<(pLVar10,*(int *)(this + 0x68));
      std::__ostream_insert<char,std::char_traits<char>>
                (poVar14,(char *)(DAT_00026be8 + 0x27244),0x26);
      psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
      Log::info(pLVar7,pvVar9,(string *)&local_12c,psVar11);
      if (paVar28 != (allocator *)(local_12c + -0xc)) {
        if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
          iVar12 = *(int *)(local_12c + -4);
          *(int *)(local_12c + -4) = iVar12 + -1;
        }
        else {
          piVar25 = (int *)(local_12c + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar25;
            bVar1 = (bool)hasExclusiveAccess(piVar25);
          } while (!bVar1);
          *piVar25 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_12c + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
      goto LAB_000263cc;
    }
  }
  XNextEvent(*(undefined4 *)(this + 0x6c),local_1ec);
  (**(code **)(**(int **)(this + 8) + 0x44))();
  switch(local_1ec[0]) {
  case 2:
    ManageXInputEvent(this,1,0,local_1ec);
    bVar6 = 0;
    break;
  case 3:
    ManageXInputEvent(this,1,2,local_1ec);
    bVar6 = 0;
    break;
  case 4:
    ManageXInputEvent(this,2,0,local_1ec);
    bVar6 = 0;
    break;
  case 5:
    ManageXInputEvent(this,2,2,local_1ec);
    bVar6 = 0;
    break;
  case 6:
    ManageXInputEvent(this,2,1,local_1ec);
    bVar6 = 0;
    break;
  case 7:
  default:
switchD_0002645c_default:
    if (local_1ec[0] == *(int *)(this + 0x48)) {
      XDamageSubtract(*(undefined4 *)(this + 0x6c),local_1d8,0,*(undefined4 *)(this + 0x70));
      iVar12 = getSurfaceForWindow(this,local_1dc);
      sVar5 = local_1be;
      sVar4 = local_1c0;
      sVar3 = local_1c6;
      sVar2 = local_1c8;
      if (iVar12 == 0) {
        LogMessageBuffer::LogMessageBuffer(aLStack_18c);
        pLVar7 = (Log *)Log::getInstance();
        pLVar8 = (Log *)Log::getInstance();
        pvVar9 = (void *)Log::getLogContext(pLVar8);
        std::string::string(asStack_150,(char *)(DAT_00028420 + 0x2806c),aaStack_7c);
        pLVar10 = (LogMessageBuffer *)
                  LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00028424 + 0x2807c));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
        psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
        Log::warning(pLVar7,pvVar9,asStack_150,psVar11);
        bVar6 = 0;
        std::string::~string(asStack_150);
        LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
      }
      else {
        if (*(int *)(iVar12 + 0x6c) != 0) {
          *(undefined1 *)(*(int *)(iVar12 + 0x6c) + 0x14) = 1;
          uVar24 = (uint)local_1ba;
          uVar27 = (uint)local_1bc;
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string((string *)&local_158,(char *)(DAT_00026b80 + 0x26ce4),aaStack_80);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b84 + 0x26cf4));
          poVar14 = (ostream *)LogMessageBuffer::operator<<(pLVar10,sVar4);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026b88 + 0x26d1c),2);
          poVar14 = (ostream *)std::ostream::operator<<(poVar14,sVar5);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026b8c + 0x26d44),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026b90 + 0x26d64),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026b94 + 0x26d84),2);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,(string *)&local_158,psVar11);
          if (paVar28 != (allocator *)(local_158 + -0xc)) {
            if (*(int *)(iVar29 + DAT_0002841c) == 0) {
              iVar26 = *(int *)(local_158 + -4);
              *(int *)(local_158 + -4) = iVar26 + -1;
            }
            else {
              piVar25 = (int *)(local_158 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar26 = *piVar25;
                bVar1 = (bool)hasExclusiveAccess(piVar25);
              } while (!bVar1);
              *piVar25 = iVar26 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar26 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_158 + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string((string *)&local_15c,(char *)(DAT_00026b98 + 0x26dec),aaStack_84);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b9c + 0x26dfc));
          poVar14 = (ostream *)LogMessageBuffer::operator<<(pLVar10,sVar2);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026ba0 + 0x26e1c),2);
          poVar14 = (ostream *)std::ostream::operator<<(poVar14,sVar3);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026ba4 + 0x26e40),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026ba8 + 0x26e60),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026bac + 0x26e80),2);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,(string *)&local_15c,psVar11);
          if (paVar28 != (allocator *)(local_15c + -0xc)) {
            if (*(int *)(iVar29 + DAT_0002841c) == 0) {
              iVar26 = *(int *)(local_15c + -4);
              *(int *)(local_15c + -4) = iVar26 + -1;
            }
            else {
              piVar25 = (int *)(local_15c + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar26 = *piVar25;
                bVar1 = (bool)hasExclusiveAccess(piVar25);
              } while (!bVar1);
              *piVar25 = iVar26 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar26 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_15c + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          uVar15 = XFixesFetchRegionAndBounds
                             (*(undefined4 *)(this + 0x6c),*(undefined4 *)(this + 0x70),auStack_154,
                              &sStack_184);
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string((string *)&local_160,(char *)(DAT_00026bb0 + 0x26f00),aaStack_88);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026bb4 + 0x26f10));
          poVar14 = (ostream *)LogMessageBuffer::operator<<(pLVar10,sStack_184);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026bb8 + 0x26f38),2);
          poVar14 = (ostream *)std::ostream::operator<<(poVar14,sStack_182);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026bbc + 0x26f64),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026bc0 + 0x26f90),2);
          poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
          std::__ostream_insert<char,std::char_traits<char>>
                    (poVar14,(char *)(DAT_00026bc4 + 0x26fbc),3);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,(string *)&local_160,psVar11);
          if (paVar28 != (allocator *)(local_160 + -0xc)) {
            if (*(int *)(iVar29 + DAT_0002841c) == 0) {
              iVar26 = *(int *)(local_160 + -4);
              *(int *)(local_160 + -4) = iVar26 + -1;
            }
            else {
              piVar25 = (int *)(local_160 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar26 = *piVar25;
                bVar1 = (bool)hasExclusiveAccess(piVar25);
              } while (!bVar1);
              *piVar25 = iVar26 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar26 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_160 + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          if ((*(uint *)(iVar12 + 0x34) != uVar27) || (*(uint *)(iVar12 + 0x38) != uVar24)) {
            LogMessageBuffer::LogMessageBuffer(aLStack_18c);
            pLVar7 = (Log *)Log::getInstance();
            pLVar8 = (Log *)Log::getInstance();
            pvVar9 = (void *)Log::getLogContext(pLVar8);
            std::string::string((string *)&local_164,(char *)(DAT_00026bc8 + 0x27040),aaStack_8c);
            pLVar10 = (LogMessageBuffer *)
                      LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026bcc + 0x27050));
            poVar14 = (ostream *)LogMessageBuffer::operator<<(pLVar10,sVar4);
            std::__ostream_insert<char,std::char_traits<char>>
                      (poVar14,(char *)(DAT_00026bd0 + 0x2706c),2);
            poVar14 = (ostream *)std::ostream::operator<<(poVar14,sVar5);
            std::__ostream_insert<char,std::char_traits<char>>
                      (poVar14,(char *)(DAT_00026bd4 + 0x2708c),2);
            poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
            std::__ostream_insert<char,std::char_traits<char>>
                      (poVar14,(char *)(DAT_00026bd8 + 0x270ac),2);
            poVar14 = std::ostream::_M_insert<unsigned_long>((ulong)poVar14);
            std::__ostream_insert<char,std::char_traits<char>>
                      (poVar14,(char *)(DAT_00026bdc + 0x270cc),2);
            psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
            Log::debug(pLVar7,pvVar9,(string *)&local_164,psVar11);
            if (paVar28 != (allocator *)(local_164 + -0xc)) {
              if (*(int *)(iVar29 + DAT_0002841c) == 0) {
                iVar26 = *(int *)(local_164 + -4);
                *(int *)(local_164 + -4) = iVar26 + -1;
              }
              else {
                piVar25 = (int *)(local_164 + -4);
                DataMemoryBarrier(0xf);
                do {
                  iVar26 = *piVar25;
                  bVar1 = (bool)hasExclusiveAccess(piVar25);
                } while (!bVar1);
                *piVar25 = iVar26 + -1;
                DataMemoryBarrier(0xf);
              }
              if (iVar26 < 1) {
                std::string::_Rep::_M_destroy((allocator *)(local_164 + -0xc));
              }
            }
            LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
            *(undefined1 *)(iVar12 + 0x3c) = 1;
          }
          XFree(uVar15);
        }
        if (*(char *)(iVar12 + 0x3c) == '\0') {
          bVar6 = 1;
          *(undefined1 *)(iVar12 + 9) = 1;
          *(undefined1 *)(iVar12 + 0x3d) = 0;
          *(int *)(iVar12 + 0x74) = *(int *)(iVar12 + 0x74) + 1;
        }
        else {
          LogMessageBuffer::LogMessageBuffer(aLStack_18c);
          pLVar7 = (Log *)Log::getInstance();
          pLVar8 = (Log *)Log::getInstance();
          pvVar9 = (void *)Log::getLogContext(pLVar8);
          std::string::string((string *)&local_168,(char *)(DAT_00026c24 + 0x276b8),aaStack_90);
          pLVar10 = (LogMessageBuffer *)
                    LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026c28 + 0x276c8));
          LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
          psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
          Log::debug(pLVar7,pvVar9,(string *)&local_168,psVar11);
          if (paVar28 != (allocator *)(local_168 + -0xc)) {
            if (*(int *)(iVar29 + DAT_0002841c) == 0) {
              iVar26 = *(int *)(local_168 + -4);
              *(int *)(local_168 + -4) = iVar26 + -1;
            }
            else {
              piVar25 = (int *)(local_168 + -4);
              DataMemoryBarrier(0xf);
              do {
                iVar26 = *piVar25;
                bVar1 = (bool)hasExclusiveAccess(piVar25);
              } while (!bVar1);
              *piVar25 = iVar26 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar26 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_168 + -0xc));
            }
          }
          LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
          *(undefined1 *)(iVar12 + 0x3d) = 1;
          bVar6 = 0;
          *(undefined1 *)(iVar12 + 0x3c) = 0;
        }
      }
    }
    else {
LAB_000269e4:
      bVar6 = 0;
    }
    break;
  case 8:
    goto switchD_0002645c_default;
  case 9:
    goto switchD_0002645c_default;
  case 10:
    goto switchD_0002645c_default;
  case 0xb:
    goto switchD_0002645c_default;
  case 0xc:
    if (local_1dc != *(ulong *)(this + 0x80)) {
      LogMessageBuffer::LogMessageBuffer(aLStack_18c);
      pLVar7 = (Log *)Log::getInstance();
      pLVar8 = (Log *)Log::getInstance();
      pvVar9 = (void *)Log::getLogContext(pLVar8);
      std::string::string((string *)&local_140,(char *)(DAT_00026b78 + 0x26a2c),aaStack_6c);
      pLVar10 = (LogMessageBuffer *)
                LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b7c + 0x26a3c));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
      psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
      Log::debug(pLVar7,pvVar9,(string *)&local_140,psVar11);
      if (paVar28 != (allocator *)(local_140 + -0xc)) {
        if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
          iVar12 = *(int *)(local_140 + -4);
          *(int *)(local_140 + -4) = iVar12 + -1;
        }
        else {
          piVar25 = (int *)(local_140 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar12 = *piVar25;
            bVar1 = (bool)hasExclusiveAccess(piVar25);
          } while (!bVar1);
          *piVar25 = iVar12 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar12 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_140 + -0xc));
        }
      }
      goto LAB_0002669c;
    }
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_13c,(char *)(DAT_00026bf4 + 0x2735c),aaStack_68);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026bf8 + 0x2736c));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_13c,psVar11);
    if (paVar28 != (allocator *)(local_13c + -0xc)) {
      if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
        iVar12 = *(int *)(local_13c + -4);
        *(int *)(local_13c + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_13c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_13c + -0xc));
      }
    }
    bVar6 = 1;
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    break;
  case 0xd:
    goto switchD_0002645c_default;
  case 0xe:
    goto switchD_0002645c_default;
  case 0xf:
    goto switchD_0002645c_default;
  case 0x10:
    bVar6 = 0;
    if (this[0x2c] == (X11WindowSystem)0x0) break;
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_130,(char *)(DAT_00026b6c + 0x26944),aaStack_5c);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b70 + 0x26954));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_130,psVar11);
    if (paVar28 != (allocator *)(local_130 + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_130 + -4);
        *(int *)(local_130 + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_130 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_130 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    pSVar13 = (Surface *)(**(code **)(**(int **)(this + 8) + 0xc))(*(int **)(this + 8),0,0);
    (**(code **)(*(int *)pSVar13 + 8))(0);
    NewWindow(this,pSVar13,local_1d8);
    if (*(int *)(pSVar13 + 0x84) == **(int **)(iVar29 + DAT_00026b74)) {
      p_Var16 = operator_new(0xc);
      if (p_Var16 != (_List_node_base *)0xfffffff8) {
        *(Surface **)(p_Var16 + 8) = pSVar13;
      }
      bVar6 = 0;
      std::_List_node_base::_M_hook(p_Var16);
      uVar15 = (**(code **)(*piVar17 + 0x18))(piVar17);
      *(undefined4 *)(pSVar13 + 0x84) = uVar15;
      *(undefined1 *)(piVar17 + 2) = 1;
      break;
    }
    goto LAB_000269e4;
  case 0x11:
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_138,(char *)(DAT_00026b64 + 0x268a8),aaStack_64);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b68 + 0x268b8));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_138,psVar11);
    if (paVar28 != (allocator *)(local_138 + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_138 + -4);
        *(int *)(local_138 + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_138 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_138 + -0xc));
      }
    }
    bVar6 = 1;
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    DestroyWindow(this,local_1d8);
    break;
  case 0x12:
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_148,(char *)(DAT_00026b5c + 0x26818),aaStack_74);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b60 + 0x26828));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_148,psVar11);
    if (paVar28 != (allocator *)(local_148 + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_148 + -4);
        *(int *)(local_148 + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_148 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_148 + -0xc));
      }
    }
    bVar6 = 1;
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    UnMapWindow(this,local_1d8);
    break;
  case 0x13:
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_144,(char *)(DAT_00026b54 + 0x26788),aaStack_70);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b58 + 0x26798));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_144,psVar11);
    if (paVar28 != (allocator *)(local_144 + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_144 + -4);
        *(int *)(local_144 + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_144 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_144 + -0xc));
      }
    }
    bVar6 = 1;
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    MapWindow(this,local_1d8);
    break;
  case 0x14:
    goto switchD_0002645c_default;
  case 0x15:
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_14c,pcVar22,aaStack_78);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b50 + 0x26668));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_14c,psVar11);
    if (paVar28 != (allocator *)(local_14c + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_14c + -4);
        *(int *)(local_14c + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_14c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_14c + -0xc));
      }
    }
LAB_0002669c:
    bVar6 = 0;
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    (**(code **)(**(int **)(this + 8) + 0x48))();
    iVar12 = *(int *)(this + 0x5c);
    goto joined_r0x000266c0;
  case 0x16:
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_134,(char *)(DAT_00026b40 + 0x264e8),aaStack_60);
    pLVar10 = (LogMessageBuffer *)
              LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026b44 + 0x264f8));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_134,psVar11);
    if (paVar28 != (allocator *)(local_134 + -0xc)) {
      if (*(int *)(iVar29 + DAT_0002841c) == 0) {
        iVar12 = *(int *)(local_134 + -4);
        *(int *)(local_134 + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_134 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_134 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    configureSurfaceWindow(this,local_1d8);
    iVar12 = getSurfaceForWindow(this,local_1d8);
    if (iVar12 == 0) {
      bVar6 = 0;
    }
    else {
      bVar6 = *(byte *)(iVar12 + 0x3c) ^ 1;
    }
  }
  (**(code **)(**(int **)(this + 8) + 0x48))();
  iVar12 = *(int *)(this + 0x5c);
joined_r0x000266c0:
  if (iVar12 == 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_18c);
    pLVar7 = (Log *)Log::getInstance();
    pLVar8 = (Log *)Log::getInstance();
    pvVar9 = (void *)Log::getLogContext(pLVar8);
    std::string::string((string *)&local_16c,pcVar20,aaStack_94);
    pLVar10 = (LogMessageBuffer *)LogMessageBuffer::operator<<(aLStack_18c,pcVar21);
    LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
    psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
    Log::debug(pLVar7,pvVar9,(string *)&local_16c,psVar11);
    if (paVar28 != (allocator *)(local_16c + -0xc)) {
      if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
        iVar12 = *(int *)(local_16c + -4);
        *(int *)(local_16c + -4) = iVar12 + -1;
      }
      else {
        piVar25 = (int *)(local_16c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar25;
          bVar1 = (bool)hasExclusiveAccess(piVar25);
        } while (!bVar1);
        *piVar25 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_16c + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
    *(undefined4 *)(this + 0x5c) = 2;
    if (*(int *)(this + 0x14) != 3) {
      Screenshot(this);
      goto LAB_00026580;
    }
    checkForNewSurfaceNativeContent(this);
    Redraw(this);
  }
  else {
    if (iVar12 == 1) {
      LogMessageBuffer::LogMessageBuffer(aLStack_18c);
      pLVar7 = (Log *)Log::getInstance();
      pLVar8 = (Log *)Log::getInstance();
      pvVar9 = (void *)Log::getLogContext(pLVar8);
      std::string::string((string *)&local_170,(char *)(DAT_00026bec + 0x272b0),aaStack_98);
      pLVar10 = (LogMessageBuffer *)
                LogMessageBuffer::operator<<(aLStack_18c,(char *)(DAT_00026bf0 + 0x272c0));
      LogMessageBuffer::operator_cast_to_ostream_(pLVar10);
      psVar11 = (string *)LogMessageBuffer::str((ostream *)aLStack_18c);
      Log::debug(pLVar7,pvVar9,(string *)&local_170,psVar11);
      if (paVar28 != (allocator *)(local_170 + -0xc)) {
        if (*(int *)(iVar29 + DAT_00026c2c) == 0) {
          iVar29 = *(int *)(local_170 + -4);
          *(int *)(local_170 + -4) = iVar29 + -1;
        }
        else {
          piVar17 = (int *)(local_170 + -4);
          DataMemoryBarrier(0xf);
          do {
            iVar29 = *piVar17;
            bVar1 = (bool)hasExclusiveAccess(piVar17);
          } while (!bVar1);
          *piVar17 = iVar29 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar29 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_170 + -0xc));
        }
      }
      LogMessageBuffer::~LogMessageBuffer(aLStack_18c);
      (**(code **)(**(int **)(this + 0x120) + 0x2c))();
      *(undefined4 *)(this + 0x5c) = 2;
      do {
                    /* WARNING: Do nothing block with infinite loop */
      } while( true );
    }
LAB_00026580:
    if (bVar6 == 0) goto LAB_000263cc;
    Redraw(this);
  }
  XVar31 = this[0x58];
  goto joined_r0x000263d4;
}

 (GhidraScript)  