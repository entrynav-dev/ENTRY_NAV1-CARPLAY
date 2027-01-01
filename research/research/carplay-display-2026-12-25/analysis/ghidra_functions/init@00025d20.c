
/* X11WindowSystem::init(BaseGraphicSystem<_XDisplay*, unsigned long>*) */

X11WindowSystem __thiscall X11WindowSystem::init(X11WindowSystem *this,BaseGraphicSystem *param_1)

{
  bool bVar1;
  X11WindowSystem XVar2;
  Log *pLVar3;
  Log *pLVar4;
  void *pvVar5;
  LogMessageBuffer *pLVar6;
  string *psVar7;
  int iVar8;
  int *piVar9;
  int iVar10;
  allocator *paVar11;
  pthread_mutex_t *__mutex;
  LogMessageBuffer aLStack_38 [8];
  int local_30;
  int local_2c [3];
  allocator aaStack_20 [4];
  allocator aaStack_1c [4];
  
  iVar10 = DAT_00025f98;
  XInitThreads();
  *(BaseGraphicSystem **)(this + 0x120) = param_1;
  iVar10 = iVar10 + 0x25d48;
  LogMessageBuffer::LogMessageBuffer(aLStack_38);
  pLVar3 = (Log *)Log::getInstance();
  pLVar4 = (Log *)Log::getInstance();
  pvVar5 = (void *)Log::getLogContext(pLVar4);
  std::string::string((string *)local_2c,(char *)(DAT_00025f9c + 0x25d70),aaStack_1c);
  pLVar6 = (LogMessageBuffer *)
           LogMessageBuffer::operator<<(aLStack_38,(char *)(DAT_00025fa0 + 0x25d80));
  LogMessageBuffer::operator_cast_to_ostream_(pLVar6);
  psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_38);
  Log::info(pLVar3,pvVar5,(string *)local_2c,psVar7);
  paVar11 = *(allocator **)(iVar10 + DAT_00025fa4);
  if ((allocator *)(local_2c[0] + -0xc) != paVar11) {
    if (*(int *)(iVar10 + DAT_00025fb4) == 0) {
      iVar8 = *(int *)(local_2c[0] + -4);
      *(int *)(local_2c[0] + -4) = iVar8 + -1;
    }
    else {
      piVar9 = (int *)(local_2c[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar8 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_2c[0] + -0xc));
    }
  }
  __mutex = (pthread_mutex_t *)(this + 0xa4);
  LogMessageBuffer::~LogMessageBuffer(aLStack_38);
  pthread_mutex_lock(__mutex);
  iVar8 = pthread_create((pthread_t *)(this + 0x74),(pthread_attr_t *)0x0,
                         *(__start_routine **)(iVar10 + DAT_00025fa8),this);
  if (iVar8 == 0) {
    *(undefined4 *)(this + 4) = *(undefined4 *)(this + 0x74);
    pthread_cond_wait((pthread_cond_t *)(this + 0xc0),__mutex);
    pthread_mutex_unlock(__mutex);
    LogMessageBuffer::LogMessageBuffer(aLStack_38);
    pLVar3 = (Log *)Log::getInstance();
    pLVar4 = (Log *)Log::getInstance();
    pvVar5 = (void *)Log::getLogContext(pLVar4);
    std::string::string((string *)&local_30,(char *)(DAT_00025fac + 0x25e3c),aaStack_20);
    pLVar6 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(aLStack_38,(char *)(DAT_00025fb0 + 0x25e4c));
    LogMessageBuffer::operator<<(pLVar6,(bool)this[0x59]);
    psVar7 = (string *)LogMessageBuffer::str((ostream *)aLStack_38);
    Log::info(pLVar3,pvVar5,(string *)&local_30,psVar7);
    if (paVar11 != (allocator *)(local_30 + -0xc)) {
      if (*(int *)(iVar10 + DAT_00025fb4) == 0) {
        iVar10 = *(int *)(local_30 + -4);
        *(int *)(local_30 + -4) = iVar10 + -1;
      }
      else {
        piVar9 = (int *)(local_30 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar9;
          bVar1 = (bool)hasExclusiveAccess(piVar9);
        } while (!bVar1);
        *piVar9 = iVar10 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_30 + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(aLStack_38);
    XVar2 = this[0x59];
  }
  else {
    pthread_mutex_unlock(__mutex);
    XVar2 = (X11WindowSystem)0x0;
  }
  return XVar2;
}

 (GhidraScript)  