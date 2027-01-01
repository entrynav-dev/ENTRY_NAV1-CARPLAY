
/* X11WindowSystem::getSurfaceForWindow(unsigned long) */

int __thiscall X11WindowSystem::getSurfaceForWindow(X11WindowSystem *this,ulong param_1)

{
  bool bVar1;
  Log *this_00;
  Log *this_01;
  void *pvVar2;
  LogMessageBuffer *this_02;
  string *psVar3;
  int iVar4;
  ulong uVar5;
  int *piVar6;
  int iVar7;
  _Rb_tree<unsigned_int,std::pair<unsigned_int_const,Surface*>,std::_Select1st<std::pair<unsigned_int_const,Surface*>>,std::less<unsigned_int>,std::allocator<std::pair<unsigned_int_const,Surface*>>>
  a_Stack_44 [4];
  _Rb_tree_node_base a_Stack_40 [4];
  _Rb_tree_node *local_3c;
  _Rb_tree_node_base *local_38;
  LogMessageBuffer aLStack_2c [8];
  int local_24 [2];
  allocator aaStack_1c [8];
  
  iVar4 = DAT_00020c7c;
  (**(code **)(**(int **)(this + 8) + 0x58))(a_Stack_44,*(int **)(this + 8));
  for (; local_38 != a_Stack_40; local_38 = (_Rb_tree_node_base *)std::_Rb_tree_increment(local_38))
  {
    iVar7 = *(int *)(local_38 + 0x14);
    if (iVar7 != 0) {
      uVar5 = *(ulong *)(iVar7 + 0x7c);
      if (*(char *)(iVar7 + 0x88) == '\0') {
        uVar5 = 0xffffffff;
      }
      if (param_1 == uVar5) goto LAB_00020bdc;
    }
  }
  LogMessageBuffer::LogMessageBuffer(aLStack_2c);
  this_00 = (Log *)Log::getInstance();
  this_01 = (Log *)Log::getInstance();
  pvVar2 = (void *)Log::getLogContext(this_01);
  std::string::string((string *)local_24,(char *)(DAT_00020c80 + 0x20b80),aaStack_1c);
  this_02 = (LogMessageBuffer *)
            LogMessageBuffer::operator<<(aLStack_2c,(char *)(DAT_00020c84 + 0x20b90));
  LogMessageBuffer::operator<<(this_02,param_1);
  psVar3 = (string *)LogMessageBuffer::str((ostream *)aLStack_2c);
  Log::debug(this_00,pvVar2,(string *)local_24,psVar3);
  if ((allocator *)(local_24[0] + -0xc) != *(allocator **)(iVar4 + 0x20b1c + DAT_00020c88)) {
    if (*(int *)(iVar4 + 0x20b1c + DAT_00020c8c) == 0) {
      iVar4 = *(int *)(local_24[0] + -4);
      *(int *)(local_24[0] + -4) = iVar4 + -1;
    }
    else {
      piVar6 = (int *)(local_24[0] + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar6;
        bVar1 = (bool)hasExclusiveAccess(piVar6);
      } while (!bVar1);
      *piVar6 = iVar4 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_24[0] + -0xc));
    }
  }
  LogMessageBuffer::~LogMessageBuffer(aLStack_2c);
  iVar7 = 0;
LAB_00020bdc:
  std::
  _Rb_tree<unsigned_int,std::pair<unsigned_int_const,Surface*>,std::_Select1st<std::pair<unsigned_int_const,Surface*>>,std::less<unsigned_int>,std::allocator<std::pair<unsigned_int_const,Surface*>>>
  ::_M_erase(a_Stack_44,local_3c);
  return iVar7;
}

 (GhidraScript)  