
/* X11WindowSystem::checkForNewSurfaceNativeContent() */

void __thiscall X11WindowSystem::checkForNewSurfaceNativeContent(X11WindowSystem *this)

{
  int *piVar1;
  _List_node_base *p_Var2;
  int *piVar3;
  undefined4 ****ppppuVar4;
  undefined4 *puVar5;
  undefined1 *puVar6;
  undefined4 *****pppppuVar7;
  undefined4 ****ppppuVar8;
  undefined4 *****pppppuVar9;
  undefined4 *local_30;
  undefined1 *local_2c;
  undefined4 *****local_28;
  undefined4 *****local_24;
  
  (**(code **)(**(int **)(this + 8) + 0x44))();
  piVar1 = (int *)(**(code **)(**(int **)(this + 8) + 0x4c))();
  local_28 = &local_28;
  piVar3 = (int *)*piVar1;
  local_24 = &local_28;
  for (; piVar3 != piVar1; piVar3 = (int *)*piVar3) {
    p_Var2 = operator_new(0xc);
    if (p_Var2 != (_List_node_base *)0xfffffff8) {
      *(int *)(p_Var2 + 8) = piVar3[2];
    }
    std::_List_node_base::_M_hook(p_Var2);
  }
  for (pppppuVar9 = local_28; (undefined4 ******)pppppuVar9 != &local_28;
      pppppuVar9 = (undefined4 *****)*pppppuVar9) {
    ppppuVar8 = pppppuVar9[2];
    local_30 = &local_30;
    local_2c = (undefined1 *)&local_30;
    puVar5 = local_30;
    for (ppppuVar4 = (undefined4 ****)ppppuVar8[0x1b]; local_30 = puVar5,
        ppppuVar4 != ppppuVar8 + 0x1b; ppppuVar4 = (undefined4 ****)*ppppuVar4) {
      p_Var2 = operator_new(0xc);
      if (p_Var2 != (_List_node_base *)0xfffffff8) {
        *(undefined4 ****)(p_Var2 + 8) = ppppuVar4[2];
      }
      std::_List_node_base::_M_hook(p_Var2);
      puVar5 = local_30;
    }
    if ((undefined4 **)puVar5 != &local_30) {
      do {
        if (*(char *)(puVar5[2] + 0x88) == '\0') {
          (**(code **)(*(int *)this + 0x24))(this);
          puVar5 = (undefined4 *)*puVar5;
        }
        else {
          (**(code **)(*(int *)this + 0x10))(this);
          puVar5 = (undefined4 *)*puVar5;
        }
      } while ((undefined4 **)puVar5 != &local_30);
    }
    puVar5 = local_30;
    if ((undefined4 **)local_30 != &local_30) {
      while( true ) {
        puVar6 = (undefined1 *)*puVar5;
        operator_delete(puVar5);
        if ((undefined4 **)puVar6 == &local_30) break;
        puVar5 = (undefined4 *)puVar6;
      }
    }
  }
  (**(code **)(**(int **)(this + 8) + 0x48))();
  if ((undefined4 ******)local_28 != &local_28) {
    pppppuVar9 = local_28;
    while( true ) {
      pppppuVar7 = (undefined4 *****)*pppppuVar9;
      operator_delete(pppppuVar9);
      if ((undefined4 ******)pppppuVar7 == &local_28) break;
      pppppuVar9 = pppppuVar7;
    }
  }
  return;
}

 (GhidraScript)  