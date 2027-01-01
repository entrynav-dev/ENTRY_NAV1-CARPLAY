
/* X11WindowSystem::start(int) */

X11WindowSystem __thiscall X11WindowSystem::start(X11WindowSystem *this,int param_1)

{
  bool bVar1;
  Log *this_00;
  Log *this_01;
  void *pvVar2;
  LogMessageBuffer *this_02;
  string *psVar3;
  int iVar4;
  int *piVar5;
  int iVar6;
  X11WindowSystem XVar7;
  LogMessageBuffer aLStack_2c [8];
  int local_24 [2];
  allocator aaStack_1c [4];
  
  iVar6 = DAT_000259d4;
  *(int *)(this + 0x68) = param_1;
  pthread_mutex_lock((pthread_mutex_t *)(this + 0x8c));
  iVar6 = iVar6 + 0x258a8;
  LogMessageBuffer::LogMessageBuffer(aLStack_2c);
  this_00 = (Log *)Log::getInstance();
  this_01 = (Log *)Log::getInstance();
  pvVar2 = (void *)Log::getLogContext(this_01);
  std::string::string((string *)local_24,(char *)(DAT_000259d8 + 0x258d0),aaStack_1c);
  this_02 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_2c,(char *)(DAT_000259dc + 0x258e0));
  LogMessageBuffer::operator_cast_to_ostream_(this_02);
  psVar3 = (string *)LogMessageBuffer::str((ostream *)aLStack_2c);
  Log::debug(this_00,pvVar2,(string *)local_24,psVar3);
  if ((allocator *)(local_24[0] + -0xc) != *(allocator **)(iVar6 + DAT_000259e0)) {
    if (*(int *)(iVar6 + DAT_000259e8) == 0) {
      iVar4 = *(int *)(local_24[0] + -4);
      *(int *)(local_24[0] + -4) = iVar4 + -1;
    }
    else {
      piVar5 = (int *)(local_24[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar5;
        bVar1 = (bool)hasExclusiveAccess(piVar5);
      } while (!bVar1);
      *piVar5 = iVar4 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_24[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_2c);
  XVar7 = (X11WindowSystem)(**(char **)(iVar6 + DAT_000259e4) == '\0');
  this[0x58] = XVar7;
  pthread_cond_signal((pthread_cond_t *)(this + 0xf0));
  pthread_mutex_unlock((pthread_mutex_t *)(this + 0x8c));
  return XVar7;
}

 (GhidraScript)  