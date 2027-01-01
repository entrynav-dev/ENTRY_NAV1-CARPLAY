===== FUNCTION @ 00150dd0 ===== (GhidraScript)  

/* CDeviceManager::cb_device_label(_DBusGProxy*, char*, int, _GError*, void*) */

void CDeviceManager::cb_device_label
               (_DBusGProxy *param_1,char *param_2,int param_3,_GError *param_4,void *param_5)

{
  bool bVar1;
  char cVar2;
  int *piVar3;
  CDeviceManager aCStack_20 [4];
  string asStack_1c [4];
  string asStack_18 [4];
  allocator aaStack_14 [4];
  string asStack_10 [4];
  int *local_c;
  
  if (param_4 == (_GError *)0x0) {
    CSimAuxiliaryInput::manageLabelError(gFBlock,param_3);
    local_c = param_5;
    cVar2 = hasDevice(gDeviceManager);
    if ((cVar2 == '\x01') && (piVar3 = (int *)device(gDeviceManager), piVar3 == local_c)) {
      bVar1 = false;
    }
    else {
      bVar1 = true;
    }
    if (bVar1) {
      if (fbPrettyFunction == '\0') {
        implFBLog(0,3,"cb_device_label",0x587,&DAT_001776a0,
                  "ignore late callback - device_name = %s",param_2);
      }
      else {
        implFBLog(0,3,
                  "static void CDeviceManager::cb_device_label(DBusGProxy*, char*, gint, GError*, void*)"
                  ,0x587,&DAT_001776a0,"ignore late callback - device_name = %s",param_2);
      }
    }
    else {
      std::allocator<char>::allocator();
      std::string::string(asStack_18,param_2,aaStack_14);
      unescapeUdev(asStack_1c);
      std::string::~string(asStack_18);
      std::allocator<char>::~allocator((allocator<char> *)aaStack_14);
      std::string::string(asStack_10,asStack_1c);
      decodeLabel(aCStack_20,asStack_10);
      std::string::~string(asStack_10);
      (**(code **)(*local_c + 0x14))(local_c,aCStack_20);
      std::string::~string((string *)aCStack_20);
      std::string::~string(asStack_1c);
    }
  }
  else if (fbPrettyFunction == '\0') {
    implFBLog(0,2,"cb_device_label",0x57e,&DAT_001776a0,"D-Bus Error! ( reported: %s)",
              *(undefined4 *)(param_4 + 8));
  }
  else {
    implFBLog(0,2,
              "static void CDeviceManager::cb_device_label(DBusGProxy*, char*, gint, GError*, void*)"
              ,0x57e,&DAT_001776a0,"D-Bus Error! ( reported: %s)",*(undefined4 *)(param_4 + 8));
  }
  return;
}

 (GhidraScript)  
