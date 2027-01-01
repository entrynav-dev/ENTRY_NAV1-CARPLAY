
/* X11WindowSystem::RedrawAllLayers(bool, bool) */

undefined4 __thiscall
X11WindowSystem::RedrawAllLayers(X11WindowSystem *this,bool param_1,bool param_2)

{
  X11WindowSystem XVar1;
  int *piVar2;
  _List_node_base *p_Var3;
  int iVar4;
  undefined4 *****pppppuVar5;
  code *pcVar6;
  int *piVar7;
  undefined4 ******ppppppuVar8;
  undefined4 ******ppppppuVar9;
  undefined4 uVar10;
  undefined4 ******local_48;
  undefined4 ******local_44;
  undefined4 ******local_40;
  undefined4 ******local_3c;
  undefined4 ******local_38;
  undefined4 ******local_34;
  undefined4 ******local_30;
  undefined4 ******local_2c;
  
  piVar2 = (int *)(**(code **)(**(int **)(this + 8) + 0x4c))();
  local_30 = &local_30;
  piVar7 = (int *)*piVar2;
  local_2c = &local_30;
  for (; piVar7 != piVar2; piVar7 = (int *)*piVar7) {
    p_Var3 = operator_new(0xc);
    if (p_Var3 != (_List_node_base *)0xfffffff8) {
      *(int *)(p_Var3 + 8) = piVar7[2];
    }
    std::_List_node_base::_M_hook(p_Var3);
  }
  local_38 = &local_38;
  local_34 = &local_38;
  ppppppuVar8 = local_30;
  while ((undefined4 *******)ppppppuVar8 != &local_30) {
    pppppuVar5 = ppppppuVar8[2];
    if (pppppuVar5[0x1d] == (undefined4 ****)0x1) {
      if (this[0x11] == (X11WindowSystem)0x0) {
        iVar4 = (**(code **)(**(int **)(this + 0x120) + 0x14))();
        if (iVar4 != 0) {
          pppppuVar5 = ppppppuVar8[2];
          goto LAB_000255c0;
        }
      }
      else {
LAB_000255c0:
        (**(code **)(*(int *)this + 0x30))(this,pppppuVar5);
      }
      ppppppuVar8 = (undefined4 ******)*ppppppuVar8;
    }
    else {
      p_Var3 = operator_new(0xc);
      if (p_Var3 != (_List_node_base *)0xfffffff8) {
        *(undefined4 ******)(p_Var3 + 8) = ppppppuVar8[2];
      }
      std::_List_node_base::_M_hook(p_Var3);
      ppppppuVar8 = (undefined4 ******)*ppppppuVar8;
    }
  }
  if (this[0x11] == (X11WindowSystem)0x0) {
    piVar7 = *(int **)(this + 0x120);
    pcVar6 = *(code **)(*piVar7 + 0x18);
    local_40 = &local_40;
    local_3c = &local_40;
    for (ppppppuVar8 = local_38; (undefined4 *******)ppppppuVar8 != &local_38;
        ppppppuVar8 = (undefined4 ******)*ppppppuVar8) {
      p_Var3 = operator_new(0xc);
      if (p_Var3 != (_List_node_base *)0xfffffff8) {
        *(undefined4 ******)(p_Var3 + 8) = ppppppuVar8[2];
      }
      std::_List_node_base::_M_hook(p_Var3);
    }
    iVar4 = (*pcVar6)(piVar7,&local_40);
    ppppppuVar8 = local_40;
    if ((undefined4 *******)local_40 != &local_40) {
      while( true ) {
        ppppppuVar9 = (undefined4 ******)*ppppppuVar8;
        operator_delete(ppppppuVar8);
        if ((undefined4 *******)ppppppuVar9 == &local_40) break;
        ppppppuVar8 = ppppppuVar9;
      }
    }
    if (iVar4 == 0) {
      uVar10 = 0;
      goto LAB_0002567c;
    }
  }
  piVar7 = *(int **)(this + 0x120);
  pcVar6 = *(code **)(*piVar7 + 0x20);
  local_48 = &local_48;
  local_44 = &local_48;
  for (ppppppuVar8 = local_38; (undefined4 *******)ppppppuVar8 != &local_38;
      ppppppuVar8 = (undefined4 ******)*ppppppuVar8) {
    p_Var3 = operator_new(0xc);
    if (p_Var3 != (_List_node_base *)0xfffffff8) {
      *(undefined4 ******)(p_Var3 + 8) = ppppppuVar8[2];
    }
    std::_List_node_base::_M_hook(p_Var3);
  }
  (*pcVar6)(piVar7,&local_48,param_1);
  ppppppuVar8 = local_48;
  if ((undefined4 *******)local_48 == &local_48) {
    if (param_2) goto LAB_000257d8;
LAB_0002565c:
    XVar1 = this[0x2c];
  }
  else {
    while( true ) {
      ppppppuVar9 = (undefined4 ******)*ppppppuVar8;
      operator_delete(ppppppuVar8);
      if ((undefined4 *******)ppppppuVar9 == &local_48) break;
      ppppppuVar8 = ppppppuVar9;
    }
    if (!param_2) goto LAB_0002565c;
LAB_000257d8:
    (**(code **)(**(int **)(this + 0x120) + 0x34))();
    XVar1 = this[0x2c];
  }
  if (XVar1 != (X11WindowSystem)0x0) {
    printDebug(this);
  }
  (**(code **)(*(int *)this + 0x34))(this);
  uVar10 = 1;
LAB_0002567c:
  ppppppuVar8 = local_38;
  if ((undefined4 *******)local_38 != &local_38) {
    while( true ) {
      ppppppuVar9 = (undefined4 ******)*ppppppuVar8;
      operator_delete(ppppppuVar8);
      if ((undefined4 *******)ppppppuVar9 == &local_38) break;
      ppppppuVar8 = ppppppuVar9;
    }
  }
  ppppppuVar8 = local_30;
  if ((undefined4 *******)local_30 != &local_30) {
    while( true ) {
      ppppppuVar9 = (undefined4 ******)*ppppppuVar8;
      operator_delete(ppppppuVar8);
      if ((undefined4 *******)ppppppuVar9 == &local_30) break;
      ppppppuVar8 = ppppppuVar9;
    }
  }
  return uVar10;
}

 (GhidraScript)  