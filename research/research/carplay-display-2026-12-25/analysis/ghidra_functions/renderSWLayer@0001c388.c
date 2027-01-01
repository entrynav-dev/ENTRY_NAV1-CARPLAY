
/* GLESGraphicsystem::renderSWLayer(Layer*, bool) */

void __thiscall
GLESGraphicsystem::renderSWLayer(GLESGraphicsystem *this,Layer *param_1,bool param_2)

{
  bool bVar1;
  Log *pLVar2;
  Log *pLVar3;
  void *pvVar4;
  LogMessageBuffer *pLVar5;
  string *psVar6;
  _List_node_base *p_Var7;
  int *piVar8;
  undefined4 *puVar9;
  undefined1 *puVar10;
  int iVar11;
  int iVar12;
  char cVar13;
  undefined4 *local_48;
  undefined1 *local_44;
  LogMessageBuffer local_40 [8];
  int local_38;
  int local_34 [3];
  allocator aaStack_28 [4];
  allocator aaStack_24 [4];
  
  (**(code **)(*(int *)this + 0xc))();
  iVar11 = DAT_0001c750 + 0x1c3bc;
  if ((*(int *)(param_1 + 0x74) != 2) && (*(int *)(param_1 + 0x74) != 3)) {
    LogMessageBuffer::LogMessageBuffer(local_40);
    pLVar2 = (Log *)Log::getInstance();
    pLVar3 = (Log *)Log::getInstance();
    pvVar4 = (void *)Log::getLogContext(pLVar3);
    std::string::string((string *)local_34,(char *)(DAT_0001c754 + 0x1c3f8),aaStack_24);
    pLVar5 = (LogMessageBuffer *)
             LogMessageBuffer::operator<<(local_40,(char *)(DAT_0001c758 + 0x1c408));
    LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
    psVar6 = (string *)LogMessageBuffer::str((ostream *)local_40);
    Log::warning(pLVar2,pvVar4,(string *)local_34,psVar6);
    if ((allocator *)(local_34[0] + -0xc) != *(allocator **)(iVar11 + DAT_0001c75c)) {
      if (*(int *)(iVar11 + DAT_0001c768) == 0) {
        iVar12 = *(int *)(local_34[0] + -4);
        *(int *)(local_34[0] + -4) = iVar12 + -1;
      }
      else {
        piVar8 = (int *)(local_34[0] + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar12 = *piVar8;
          bVar1 = (bool)hasExclusiveAccess(piVar8);
        } while (!bVar1);
        *piVar8 = iVar12 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar12 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_34[0] + -0xc));
      }
    }
    LogMessageBuffer::~LogMessageBuffer(local_40);
  }
  if (param_2) {
    (**(code **)(*(int *)this + 0x30))(this);
  }
  if ((param_1[0x18] != (Layer)0x0) && (0.0 < *(double *)(param_1 + 0x10))) {
    iVar12 = *(int *)(this + 0x50);
    cVar13 = *(char *)(iVar12 + 0x1a);
    if (cVar13 != '\0') {
      iVar12 = (**(code **)(*(int *)this + 0x5c))(this);
      if (iVar12 == 0) {
        LogMessageBuffer::LogMessageBuffer(local_40);
        pLVar2 = (Log *)Log::getInstance();
        pLVar3 = (Log *)Log::getInstance();
        pvVar4 = (void *)Log::getLogContext(pLVar3);
        std::string::string((string *)&local_38,(char *)(DAT_0001c760 + 0x1c5e8),aaStack_28);
        pLVar5 = (LogMessageBuffer *)
                 LogMessageBuffer::operator<<(local_40,(char *)(DAT_0001c764 + 0x1c5f8));
        LogMessageBuffer::operator_cast_to_ostream_(pLVar5);
        psVar6 = (string *)LogMessageBuffer::str((ostream *)local_40);
        Log::warning(pLVar2,pvVar4,(string *)&local_38,psVar6);
        if ((allocator *)(local_38 + -0xc) != *(allocator **)(iVar11 + DAT_0001c75c)) {
          if (*(int *)(iVar11 + DAT_0001c768) == 0) {
            iVar11 = *(int *)(local_38 + -4);
            *(int *)(local_38 + -4) = iVar11 + -1;
          }
          else {
            piVar8 = (int *)(local_38 + -4);
            DataMemoryBarrier(0xf);
            do {
              iVar11 = *piVar8;
              bVar1 = (bool)hasExclusiveAccess(piVar8);
            } while (!bVar1);
            *piVar8 = iVar11 + -1;
            DataMemoryBarrier(0xf);
          }
          if (iVar11 < 1) {
            std::string::_Rep::_M_destroy((allocator *)(local_38 + -0xc));
          }
        }
        cVar13 = '\0';
        LogMessageBuffer::~LogMessageBuffer(local_40);
      }
      iVar12 = *(int *)(this + 0x50);
    }
    piVar8 = *(int **)(iVar12 + 0x6c);
    local_48 = &local_48;
    local_44 = (undefined1 *)&local_48;
    puVar9 = local_48;
    for (; local_48 = puVar9, piVar8 != (int *)(iVar12 + 0x6c); piVar8 = (int *)*piVar8) {
      p_Var7 = operator_new(0xc);
      if (p_Var7 != (_List_node_base *)0xfffffff8) {
        *(int *)(p_Var7 + 8) = piVar8[2];
      }
      std::_List_node_base::_M_hook(p_Var7);
      puVar9 = local_48;
    }
    if ((undefined4 **)puVar9 != &local_48) {
      do {
        iVar11 = puVar9[2];
        if (((*(char *)(iVar11 + 0x88) != '\0') && (*(char *)(iVar11 + 0x18) != '\0')) &&
           (0.0 < *(double *)(iVar11 + 0x10))) {
          (**(code **)(*(int *)this + 0x44))(this);
        }
        puVar9 = (undefined4 *)*puVar9;
      } while ((undefined4 **)puVar9 != &local_48);
    }
    if (cVar13 != '\0') {
      (**(code **)(*(int *)this + 0x28))(this);
      (**(code **)(*(int *)this + 0x68))(this);
      (**(code **)(*(int *)this + 0x6c))(this);
    }
    puVar9 = local_48;
    if ((undefined4 **)local_48 != &local_48) {
      while( true ) {
        puVar10 = (undefined1 *)*puVar9;
        operator_delete(puVar9);
        if ((undefined4 **)puVar10 == &local_48) break;
        puVar9 = (undefined4 *)puVar10;
      }
    }
  }
  (**(code **)(*(int *)this + 0x10))(this);
  return;
}

 (GhidraScript)  