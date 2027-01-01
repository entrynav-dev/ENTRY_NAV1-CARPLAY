
/* X11WindowSystem::CreatePixmapsForAllWindows() */

undefined4 __thiscall X11WindowSystem::CreatePixmapsForAllWindows(X11WindowSystem *this)

{
  bool bVar1;
  Log *this_00;
  Log *this_01;
  void *pvVar2;
  LogMessageBuffer *this_02;
  string *psVar3;
  int *piVar4;
  int iVar5;
  LogMessageBuffer aLStack_2c [8];
  int local_24 [2];
  allocator aaStack_1c [8];
  
  iVar5 = DAT_0001f3d0 + 0x1f2a0;
  LogMessageBuffer::LogMessageBuffer(aLStack_2c);
  this_00 = (Log *)Log::getInstance();
  this_01 = (Log *)Log::getInstance();
  pvVar2 = (void *)Log::getLogContext(this_01);
  std::string::string((string *)local_24,(char *)(DAT_0001f3d4 + 0x1f2c8),aaStack_1c);
  this_02 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_2c,(char *)(DAT_0001f3d8 + 0x1f2d8));
  LogMessageBuffer::operator_cast_to_ostream_(this_02);
  psVar3 = (string *)LogMessageBuffer::str((ostream *)aLStack_2c);
  Log::debug(this_00,pvVar2,(string *)local_24,psVar3);
  if ((allocator *)(local_24[0] + -0xc) != *(allocator **)(iVar5 + DAT_0001f3dc)) {
    if (*(int *)(iVar5 + DAT_0001f3e0) == 0) {
      iVar5 = *(int *)(local_24[0] + -4);
      *(int *)(local_24[0] + -4) = iVar5 + -1;
    }
    else {
      piVar4 = (int *)(local_24[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar5 = *piVar4;
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = iVar5 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar5 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_24[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_2c);
  iVar5 = *(int *)(this + 0x6c);
  XCompositeRedirectSubwindows
            (iVar5,*(undefined4 *)(*(int *)(iVar5 + 0x8c) + *(int *)(iVar5 + 0x84) * 0x50 + 8),1);
  XSync(*(undefined4 *)(this + 0x6c),0);
  return 1;
}

 (GhidraScript)  