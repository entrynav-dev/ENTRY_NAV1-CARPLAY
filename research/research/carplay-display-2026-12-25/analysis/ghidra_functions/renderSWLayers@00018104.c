
/* GLESGraphicsystem::renderSWLayers(std::list<Layer*, std::allocator<Layer*> >, bool) */

void __thiscall
GLESGraphicsystem::renderSWLayers(GLESGraphicsystem *this,undefined4 *param_2,int param_3)

{
  undefined4 *puVar1;
  
  if (param_3 != 0) {
    (**(code **)(*(int *)this + 0x30))();
  }
  for (puVar1 = (undefined4 *)*param_2; param_2 != puVar1; puVar1 = (undefined4 *)*puVar1) {
    (**(code **)(*(int *)this + 0x1c))(this,puVar1[2],0);
  }
  return;
}

 (GhidraScript)  