
/* X11WindowSystem::Redraw() */

void __thiscall X11WindowSystem::Redraw(X11WindowSystem *this)

{
  int iVar1;
  
  (**(code **)(**(int **)(this + 8) + 0x44))();
  iVar1 = (**(code **)(*(int *)this + 0x2c))(this,1,1);
  if (iVar1 != 0) {
    (**(code **)(*(int *)this + 0x20))(this);
  }
  (**(code **)(**(int **)(this + 8) + 0x48))();
  this[0x11] = (X11WindowSystem)0x0;
  return;
}

 (GhidraScript)  