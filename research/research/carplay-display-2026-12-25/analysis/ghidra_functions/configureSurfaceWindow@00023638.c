
/* X11WindowSystem::configureSurfaceWindow(unsigned long) */

void __thiscall X11WindowSystem::configureSurfaceWindow(X11WindowSystem *this,ulong param_1)

{
  bool bVar1;
  byte bVar2;
  int iVar3;
  Log *pLVar4;
  Log *pLVar5;
  void *pvVar6;
  LogMessageBuffer *pLVar7;
  string *psVar8;
  int *piVar9;
  uint uVar10;
  int iVar11;
  ostream *poVar12;
  uint uVar13;
  int *piVar14;
  int iVar15;
  allocator *paVar16;
  uint uVar17;
  uint uVar18;
  uint in_fpscr;
  float fVar19;
  float fVar20;
  float fVar21;
  float fVar22;
  float fVar23;
  float fVar24;
  float fVar25;
  float fVar26;
  float fVar27;
  float fVar28;
  float fVar29;
  float fVar30;
  float fVar31;
  float fVar32;
  float fVar33;
  float fVar34;
  float fVar35;
  float fVar36;
  float fVar37;
  undefined1 auStack_108 [8];
  int local_100;
  int local_fc;
  LogMessageBuffer aLStack_ac [8];
  int local_a4;
  int local_a0;
  int local_9c;
  int local_98;
  int local_94;
  int local_90;
  int local_8c;
  int local_88;
  int local_84 [10];
  allocator aaStack_5c [4];
  allocator aaStack_58 [4];
  allocator aaStack_54 [4];
  allocator aaStack_50 [4];
  allocator aaStack_4c [4];
  allocator aaStack_48 [4];
  allocator aaStack_44 [4];
  allocator aaStack_40 [4];
  allocator aaStack_3c [8];
  
  iVar15 = DAT_00023d64;
  iVar3 = isWindowValid(this,param_1);
  iVar15 = iVar15 + 0x23660;
  if (iVar3 == 0) {
    return;
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_ac);
  pLVar4 = (Log *)Log::getInstance();
  pLVar5 = (Log *)Log::getInstance();
  pvVar6 = (void *)Log::getLogContext(pLVar5);
  std::string::string((string *)local_84,(char *)(DAT_00023d68 + 0x2369c),aaStack_3c);
  pLVar7 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023d6c + 0x236ac));
  LogMessageBuffer::operator<<(pLVar7,param_1);
  psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
  Log::info(pLVar4,pvVar6,(string *)local_84,psVar8);
  paVar16 = *(allocator **)(iVar15 + DAT_00023d70);
  if ((allocator *)(local_84[0] + -0xc) != paVar16) {
    if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
      iVar3 = *(int *)(local_84[0] + -4);
      *(int *)(local_84[0] + -4) = iVar3 + -1;
    }
    else {
      piVar9 = (int *)(local_84[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar3 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar3 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar3 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_84[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
  XGetWindowAttributes(*(undefined4 *)(this + 0x6c),param_1,auStack_108);
  piVar9 = (int *)getSurfaceForWindow(this,param_1);
  if (piVar9 == (int *)0x0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_88,(char *)(DAT_00023db8 + 0x23dfc),aaStack_40);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023dbc + 0x23e0c));
    LogMessageBuffer::operator<<(pLVar7,param_1);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::warning(pLVar4,pvVar6,(string *)&local_88,psVar8);
    if (paVar16 != (allocator *)(local_88 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar15 = *(int *)(local_88 + -4);
        *(int *)(local_88 + -4) = iVar15 + -1;
      }
      else {
        piVar9 = (int *)(local_88 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar15 = *piVar9;
          bVar1 = (bool)hasExclusiveAccess(piVar9);
        } while (!bVar1);
        *piVar9 = iVar15 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar15 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_88 + -0xc));
      }
    }
    goto LAB_00023d38;
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_ac);
  pLVar4 = (Log *)Log::getInstance();
  pLVar5 = (Log *)Log::getInstance();
  pvVar6 = (void *)Log::getLogContext(pLVar5);
  std::string::string((string *)&local_8c,(char *)(DAT_00023d74 + 0x23750),aaStack_44);
  pLVar7 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023d78 + 0x23760));
  uVar10 = (**(code **)(*piVar9 + 0x18))(piVar9);
  LogMessageBuffer::operator<<(pLVar7,uVar10);
  psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
  Log::info(pLVar4,pvVar6,(string *)&local_8c,psVar8);
  if (paVar16 != (allocator *)(local_8c + -0xc)) {
    if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
      iVar3 = *(int *)(local_8c + -4);
      *(int *)(local_8c + -4) = iVar3 + -1;
    }
    else {
      piVar14 = (int *)(local_8c + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar3 = *piVar14;
        bVar1 = (bool)hasExclusiveAccess(piVar14);
      } while (!bVar1);
      *piVar14 = iVar3 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar3 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_8c + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
  if ((piVar9[0xe] != local_fc) || (piVar9[0xd] != local_100)) {
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_90,(char *)(DAT_00023d7c + 0x237f0),aaStack_48);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023d80 + 0x23800));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar7);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::info(pLVar4,pvVar6,(string *)&local_90,psVar8);
    if (paVar16 != (allocator *)(local_90 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar3 = *(int *)(local_90 + -4);
        *(int *)(local_90 + -4) = iVar3 + -1;
      }
      else {
        piVar14 = (int *)(local_90 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar14;
          bVar1 = (bool)hasExclusiveAccess(piVar14);
        } while (!bVar1);
        *piVar14 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_90 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
    iVar3 = piVar9[0x21];
    piVar9[0xe] = local_fc;
    piVar9[0xd] = local_100;
    if ((local_100 != piVar9[0x19]) || (local_fc != piVar9[0x1a])) {
      piVar9[0x19] = local_100;
      piVar9[0x1a] = local_fc;
      *(undefined1 *)(piVar9 + 2) = 1;
    }
    if ((local_100 != piVar9[0x15]) || (local_fc != piVar9[0x16])) {
      piVar9[0x15] = local_100;
      piVar9[0x16] = local_fc;
      *(undefined1 *)(piVar9 + 2) = 1;
    }
    if (iVar3 != **(int **)(iVar15 + DAT_00023d84)) {
      iVar11 = (**(code **)(**(int **)(this + 8) + 0x20))(*(int **)(this + 8),iVar3);
      iVar3 = (**(code **)(**(int **)(this + 8) + 0x20))(*(int **)(this + 8),iVar3);
      uVar10 = *(uint *)(iVar11 + 0x4c);
      uVar13 = piVar9[0x17];
      if (uVar13 < *(int *)(iVar11 + 0x54) + uVar10) {
        uVar18 = *(uint *)(iVar11 + 0x50);
        uVar17 = piVar9[0x18];
        if (((uVar17 < *(int *)(iVar11 + 0x58) + uVar18) && (uVar10 < piVar9[0x19] + uVar13)) &&
           (uVar18 < piVar9[0x1a] + uVar17)) {
          fVar31 = (float)VectorUnsignedToFloat(uVar10,(byte)(in_fpscr >> 0x16) & 3);
          fVar27 = (float)VectorUnsignedToFloat(uVar13,(byte)(in_fpscr >> 0x16) & 3);
          fVar30 = (float)VectorUnsignedToFloat(piVar9[0x15],(byte)(in_fpscr >> 0x16) & 3);
          fVar33 = (float)VectorUnsignedToFloat(piVar9[0x19],(byte)(in_fpscr >> 0x16) & 3);
          fVar29 = (float)VectorUnsignedToFloat
                                    (*(int *)(iVar11 + 0x54),(byte)(in_fpscr >> 0x16) & 3);
          fVar20 = (float)VectorUnsignedToFloat
                                    (*(undefined4 *)(iVar3 + 0x5c),(byte)(in_fpscr >> 0x16) & 3);
          fVar21 = fVar31 - fVar27;
          fVar35 = (float)VectorUnsignedToFloat
                                    (*(undefined4 *)(iVar3 + 100),(byte)(in_fpscr >> 0x16) & 3);
          fVar34 = (float)VectorUnsignedToFloat(piVar9[0x1a],(byte)(in_fpscr >> 0x16) & 3);
          fVar32 = (float)VectorUnsignedToFloat(piVar9[0x16],(byte)(in_fpscr >> 0x16) & 3);
          uVar10 = in_fpscr & 0xfffffff | (uint)(fVar21 < 0.0) << 0x1f |
                   (uint)(fVar21 == 0.0) << 0x1e;
          fVar28 = (float)VectorUnsignedToFloat(uVar18,(byte)(uVar10 >> 0x16) & 3);
          fVar19 = (float)VectorUnsignedToFloat
                                    (*(undefined4 *)(iVar3 + 0x60),(byte)(uVar10 >> 0x16) & 3);
          fVar26 = (float)VectorUnsignedToFloat(*(int *)(iVar11 + 0x58),(byte)(uVar10 >> 0x16) & 3);
          fVar25 = (float)VectorUnsignedToFloat(piVar9[0x13],(byte)(uVar10 >> 0x16) & 3);
          fVar24 = (float)VectorUnsignedToFloat(piVar9[0x14],(byte)(uVar10 >> 0x16) & 3);
          bVar2 = (byte)(uVar10 >> 0x18);
          fVar36 = (float)VectorUnsignedToFloat
                                    (*(undefined4 *)(iVar3 + 0x68),(byte)(uVar10 >> 0x16) & 3);
          fVar23 = (float)VectorUnsignedToFloat(uVar17,(byte)(uVar10 >> 0x16) & 3);
          *(undefined1 *)(piVar9 + 0x2a) = 0;
          fVar37 = fVar30 / fVar33;
          fVar22 = fVar32 / fVar34;
          if ((bool)(bVar2 >> 6 & 1) || (bool)(bVar2 >> 7) != NAN(fVar21)) {
            fVar27 = fVar27 - fVar31;
          }
          else {
            fVar27 = fVar37 * fVar21;
            fVar33 = fVar33 - fVar21;
            fVar25 = fVar25 + fVar27;
            fVar30 = fVar30 - fVar27;
            fVar27 = DAT_00023d60;
          }
          piVar9[0x2f] = (int)fVar25;
          fVar21 = (fVar33 + fVar27) - fVar29;
          if (0.0 < fVar21) {
            fVar33 = fVar33 - fVar21;
            fVar30 = fVar30 - fVar37 * fVar21;
          }
          fVar21 = fVar28 - fVar23;
          if (0.0 < fVar21) {
            fVar34 = fVar34 - fVar21;
            fVar23 = fVar22 * fVar21;
            fVar25 = DAT_00023d60;
          }
          else {
            fVar25 = fVar23 - fVar28;
          }
          piVar9[0x31] = (int)fVar30;
          if (0.0 < fVar21) {
            fVar32 = fVar32 - fVar23;
            fVar24 = fVar24 + fVar23;
          }
          fVar21 = (fVar34 + fVar25) - fVar26;
          piVar9[0x30] = (int)fVar24;
          if (0.0 < fVar21) {
            fVar34 = fVar34 - fVar21;
            fVar32 = fVar32 - fVar22 * fVar21;
          }
          piVar9[0x2d] = (int)((fVar35 / fVar29) * fVar33);
          piVar9[0x2b] = (int)(fVar20 + (fVar35 / fVar29) * fVar27);
          piVar9[0x32] = (int)fVar32;
          piVar9[0x2e] = (int)((fVar36 / fVar26) * fVar34);
          piVar9[0x2c] = (int)(fVar19 + (fVar36 / fVar26) * fVar25);
          goto LAB_00023a74;
        }
      }
      *(undefined1 *)(piVar9 + 0x2a) = 1;
    }
LAB_00023a74:
    *(undefined1 *)((int)piVar9 + 9) = 0;
    *(undefined1 *)(piVar9 + 0xf) = 1;
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_94,(char *)(DAT_00023d88 + 0x23ab4),aaStack_4c);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023d8c + 0x23ac4));
    poVar12 = (ostream *)LogMessageBuffer::operator<<(pLVar7,piVar9[0xd]);
    std::__ostream_insert<char,std::char_traits<char>>(poVar12,(char *)(DAT_00023d90 + 0x23ae0),2);
    std::ostream::operator<<(poVar12,piVar9[0xe]);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::info(pLVar4,pvVar6,(string *)&local_94,psVar8);
    if (paVar16 != (allocator *)(local_94 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar3 = *(int *)(local_94 + -4);
        *(int *)(local_94 + -4) = iVar3 + -1;
      }
      else {
        piVar14 = (int *)(local_94 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar14;
          bVar1 = (bool)hasExclusiveAccess(piVar14);
        } while (!bVar1);
        *piVar14 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_94 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_98,(char *)(DAT_00023d94 + 0x23b54),aaStack_50);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023d98 + 0x23b64));
    poVar12 = (ostream *)LogMessageBuffer::operator<<(pLVar7,piVar9[0x15]);
    std::__ostream_insert<char,std::char_traits<char>>(poVar12,(char *)(DAT_00023d9c + 0x23b80),2);
    std::ostream::_M_insert<unsigned_long>((ulong)poVar12);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::info(pLVar4,pvVar6,(string *)&local_98,psVar8);
    if (paVar16 != (allocator *)(local_98 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar3 = *(int *)(local_98 + -4);
        *(int *)(local_98 + -4) = iVar3 + -1;
      }
      else {
        piVar14 = (int *)(local_98 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar14;
          bVar1 = (bool)hasExclusiveAccess(piVar14);
        } while (!bVar1);
        *piVar14 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_98 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_9c,(char *)(DAT_00023da0 + 0x23bf4),aaStack_54);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023da4 + 0x23c04));
    poVar12 = (ostream *)LogMessageBuffer::operator<<(pLVar7,piVar9[0x19]);
    std::__ostream_insert<char,std::char_traits<char>>(poVar12,(char *)(DAT_00023da8 + 0x23c20),2);
    std::ostream::_M_insert<unsigned_long>((ulong)poVar12);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::info(pLVar4,pvVar6,(string *)&local_9c,psVar8);
    if (paVar16 != (allocator *)(local_9c + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar3 = *(int *)(local_9c + -4);
        *(int *)(local_9c + -4) = iVar3 + -1;
      }
      else {
        piVar14 = (int *)(local_9c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar3 = *piVar14;
          bVar1 = (bool)hasExclusiveAccess(piVar14);
        } while (!bVar1);
        *piVar14 = iVar3 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar3 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_9c + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
  }
  if (piVar9[0x1b] == 0) {
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_a0,(char *)(DAT_00023dc0 + 0x23ec0),aaStack_58);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023dc4 + 0x23ed0));
    LogMessageBuffer::operator<<(pLVar7,param_1);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::warning(pLVar4,pvVar6,(string *)&local_a0,psVar8);
    if (paVar16 != (allocator *)(local_a0 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar15 = *(int *)(local_a0 + -4);
        *(int *)(local_a0 + -4) = iVar15 + -1;
      }
      else {
        piVar9 = (int *)(local_a0 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar15 = *piVar9;
          bVar1 = (bool)hasExclusiveAccess(piVar9);
        } while (!bVar1);
        *piVar9 = iVar15 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar15 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_a0 + -0xc));
      }
    }
  }
  else {
    UnMapWindow(this,param_1);
    MapWindow(this,param_1);
    LogMessageBuffer::LogMessageBuffer(aLStack_ac);
    pLVar4 = (Log *)Log::getInstance();
    pLVar5 = (Log *)Log::getInstance();
    pvVar6 = (void *)Log::getLogContext(pLVar5);
    std::string::string((string *)&local_a4,(char *)(DAT_00023dac + 0x23cb8),aaStack_5c);
    pLVar7 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_ac,(char *)(DAT_00023db0 + 0x23cc8));
    uVar10 = (**(code **)(*piVar9 + 0x18))(piVar9);
    poVar12 = (ostream *)LogMessageBuffer::operator<<(pLVar7,uVar10);
    std::__ostream_insert<char,std::char_traits<char>>(poVar12,(char *)(DAT_00023db4 + 0x23cfc),0xc)
    ;
    std::ostream::_M_insert<unsigned_long>((ulong)poVar12);
    psVar8 = (string *)LogMessageBuffer::str((ostream *)aLStack_ac);
    Log::info(pLVar4,pvVar6,(string *)&local_a4,psVar8);
    if (paVar16 != (allocator *)(local_a4 + -0xc)) {
      if (*(int *)(iVar15 + DAT_00023dc8) == 0) {
        iVar15 = *(int *)(local_a4 + -4);
        *(int *)(local_a4 + -4) = iVar15 + -1;
      }
      else {
        piVar9 = (int *)(local_a4 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar15 = *piVar9;
          bVar1 = (bool)hasExclusiveAccess(piVar9);
        } while (!bVar1);
        *piVar9 = iVar15 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar15 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_a4 + -0xc));
      }
    }
  }
LAB_00023d38:
  LogMessageBuffer::~LogMessageBuffer(aLStack_ac);
  return;
}

 (GhidraScript)  
WARN  Decompiling 0002431c, pcode error at 00024fb0: Unable to resolve constructor at 00024fb0 (DecompileCallback)  