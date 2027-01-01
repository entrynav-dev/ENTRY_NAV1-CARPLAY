===== FUNCTION @ 0014ea98 ===== (GhidraScript)  

/* CDeviceManager::on_device_attached(_DBusGProxy*, _GValueArray*, void*) */

undefined4
CDeviceManager::on_device_attached(_DBusGProxy *param_1,_GValueArray *param_2,void *param_3)

{
  bool bVar1;
  bool bVar2;
  bool bVar3;
  char cVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 uVar7;
  undefined4 uVar8;
  string *psVar9;
  CMsdDevice *this;
  CMtpDevice *this_00;
  CAppleDevice *this_01;
  CAndroidA4ADevice *this_02;
  CNotSupportedDevice *this_03;
  uint uVar10;
  code *pcVar11;
  char *pcVar12;
  char *pcVar13;
  Partition aPStack_74 [16];
  string asStack_64 [4];
  allocator aaStack_60 [4];
  string asStack_5c [4];
  allocator aaStack_58 [4];
  string asStack_54 [4];
  allocator aaStack_50 [4];
  string asStack_4c [4];
  allocator aaStack_48 [4];
  vector<Partition,std::allocator<Partition>> avStack_44 [15];
  byte local_35;
  char *local_34;
  int local_30;
  char *local_2c;
  int local_28;
  undefined4 local_24;
  undefined4 local_20;
  char *local_1c;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"on_device_attached",0x412,&DAT_001776a0,
              "[EN-61877][11_16] Multimedia Delivery CW1627");
  }
  else {
    implFBLog(0,4,"static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
              ,0x412,&DAT_001776a0,"[EN-61877][11_16] Multimedia Delivery CW1627");
  }
  if (param_2 == (_GValueArray *)0x0) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,3,"on_device_attached",0x416,&DAT_001776a0,
                        "no data received over D-Bus! ignoring device.");
      return uVar5;
    }
    uVar5 = implFBLog(0,3,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x416,&DAT_001776a0,"no data received over D-Bus! ignoring device.");
    return uVar5;
  }
  uVar5 = g_value_array_get_nth(param_2,0);
  local_20 = g_value_get_uint(uVar5);
  uVar5 = g_value_array_get_nth(param_2,1);
  local_24 = g_value_get_boxed(uVar5);
  uVar5 = g_value_array_get_nth(local_24,0);
  local_28 = g_value_get_int(uVar5);
  uVar5 = g_value_array_get_nth(param_2,3);
  local_2c = (char *)g_value_get_string(uVar5);
  uVar5 = g_value_array_get_nth(param_2,4);
  local_30 = g_value_get_uint(uVar5);
  uVar5 = g_value_array_get_nth(param_2,0xd);
  local_1c = (char *)g_value_get_string(uVar5);
  uVar5 = g_value_array_get_nth(param_2,0xe);
  local_34 = (char *)g_value_get_string(uVar5);
  iVar6 = CSvcBase::getInstance(gFBlock);
  if (((iVar6 == 0xc) && (local_30 == 1)) ||
     ((iVar6 = CSvcBase::getInstance(gFBlock), iVar6 == 0xd && (local_30 == 2)))) {
    bVar1 = false;
  }
  else {
    bVar1 = true;
  }
  if (bVar1) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,4,"on_device_attached",0x426,&DAT_001776a0,
                        "device attached on bus %d will be handled by other instance...",local_30);
      return uVar5;
    }
    uVar5 = implFBLog(0,4,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x426,&DAT_001776a0,
                      "device attached on bus %d will be handled by other instance...",local_30);
    return uVar5;
  }
  if ((local_1c == (char *)0x0) || (*local_1c == '\0')) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,3,"on_device_attached",0x42e,&DAT_001776a0,
                "device model is empty. Using GenericDevice");
    }
    else {
      implFBLog(0,3,
                "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)",
                0x42e,&DAT_001776a0,"device model is empty. Using GenericDevice");
    }
    local_1c = "GenericDevice";
  }
  if (((((local_28 != 0xc) && (local_28 != 3)) && (local_28 != 2)) &&
      (((local_28 != 1 && (local_28 != 9)) &&
       ((local_28 != 7 && ((local_28 != 10 && (local_28 != 0xb)))))))) && (local_28 != 100)) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,4,"on_device_attached",0x43e,&DAT_001776a0,
                        "type: %d. ignoring device \'%s\'",local_28,local_1c);
      return uVar5;
    }
    uVar5 = implFBLog(0,4,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x43e,&DAT_001776a0,"type: %d. ignoring device \'%s\'",local_28,local_1c);
    return uVar5;
  }
  if ((local_28 != 9) && ((local_2c == (char *)0x0 || (*local_2c == '\0')))) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,3,"on_device_attached",0x446,&DAT_001776a0,
                        "mount path name is empty. ignoring device \'%s\'",local_1c);
      return uVar5;
    }
    uVar5 = implFBLog(0,3,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x446,&DAT_001776a0,"mount path name is empty. ignoring device \'%s\'",
                      local_1c);
    return uVar5;
  }
  if (((*(int *)(gDeviceManager + 0xc) == 0) ||
      (iVar6 = (**(code **)(**(int **)(gDeviceManager + 0xc) + 8))
                         (*(undefined4 *)(gDeviceManager + 0xc)), iVar6 != 100)) ||
     (((local_28 != 3 && (((local_28 != 2 && (local_28 != 0xc)) && (local_28 != 1)))) &&
      (local_28 != 9)))) {
    bVar1 = false;
  }
  else {
    bVar1 = true;
  }
  if (bVar1) {
    if (fbPrettyFunction == '\0') {
      CAbstractDevice::model(*(CAbstractDevice **)(gDeviceManager + 0xc));
      uVar5 = std::string::c_str();
      CAbstractDevice::id(*(CAbstractDevice **)(gDeviceManager + 0xc));
      uVar7 = std::string::c_str();
      uVar8 = CAbstractDevice::handle(*(CAbstractDevice **)(gDeviceManager + 0xc));
      implFBLog(0,4,"on_device_attached",0x457,&DAT_001776a0,
                "Removing existing Not Supported device instance: model=%s, id=%s, hdl=%d",uVar5,
                uVar7,uVar8);
    }
    else {
      CAbstractDevice::model(*(CAbstractDevice **)(gDeviceManager + 0xc));
      uVar5 = std::string::c_str();
      CAbstractDevice::id(*(CAbstractDevice **)(gDeviceManager + 0xc));
      uVar7 = std::string::c_str();
      uVar8 = CAbstractDevice::handle(*(CAbstractDevice **)(gDeviceManager + 0xc));
      implFBLog(0,4,
                "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)",
                0x457,&DAT_001776a0,
                "Removing existing Not Supported device instance: model=%s, id=%s, hdl=%d",uVar5,
                uVar7,uVar8);
    }
    (**(code **)(**(int **)(gDeviceManager + 0xc) + 0x2c))(*(undefined4 *)(gDeviceManager + 0xc));
    if (*(int *)(gDeviceManager + 0xc) != 0) {
      (**(code **)(**(int **)(gDeviceManager + 0xc) + 4))(*(undefined4 *)(gDeviceManager + 0xc));
    }
    *(undefined4 *)(gDeviceManager + 0xc) = 0;
  }
  if (((local_28 == 7) || (local_28 == 10)) || (local_28 == 0xb)) {
    if (*(int *)(gDeviceManager + 0xc) != 0) {
      if (fbPrettyFunction == '\0') {
        uVar5 = implFBLog(0,3,"on_device_attached",0x467,&DAT_001776a0,
                          " - only one device per instance is allowed");
        return uVar5;
      }
      uVar5 = implFBLog(0,3,
                        "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                        ,0x467,&DAT_001776a0," - only one device per instance is allowed");
      return uVar5;
    }
    goto LAB_0014f6cc;
  }
  if (local_28 == 100) goto LAB_0014f6cc;
  if ((local_34 == (char *)0x0) || (*local_34 == '\0')) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,3,"on_device_attached",0x473,&DAT_001776a0,
                        "device ID is empty. ignoring device \'%s\'",local_1c);
      return uVar5;
    }
    uVar5 = implFBLog(0,3,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x473,&DAT_001776a0,"device ID is empty. ignoring device \'%s\'",local_1c);
    return uVar5;
  }
  bVar2 = false;
  bVar1 = false;
  if (*(int *)(gDeviceManager + 0xc) == 0) {
LAB_0014f490:
    bVar3 = false;
  }
  else {
    psVar9 = (string *)CAbstractDevice::id(*(CAbstractDevice **)(gDeviceManager + 0xc));
    std::allocator<char>::allocator();
    bVar2 = true;
    std::string::string(asStack_64,local_34,aaStack_60);
    bVar1 = true;
    iVar6 = std::string::compare(psVar9);
    if (iVar6 == 0) goto LAB_0014f490;
    bVar3 = true;
  }
  if (bVar1) {
    std::string::~string(asStack_64);
  }
  if (bVar2) {
    std::allocator<char>::~allocator((allocator<char> *)aaStack_60);
  }
  if (bVar3) {
    if (fbPrettyFunction == '\0') {
      uVar5 = implFBLog(0,4,"on_device_attached",0x47b,&DAT_001776a0,
                        "  - only one device per instance is allowed");
      return uVar5;
    }
    uVar5 = implFBLog(0,4,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x47b,&DAT_001776a0,"  - only one device per instance is allowed");
    return uVar5;
  }
  DAT_00198790 = 0;
  DAT_0019878c = local_30;
  if (DAT_00197a34 != '\0') {
    DAT_00197a34 = '\0';
    loadModules();
    CSimAuxiliaryInput::connectToMCMSignals((CSimAuxiliaryInput *)gFBlock);
    notifyWatchdog();
    CSimAuxiliaryInput::loadLumDataFromPersistentStorage((CSimAuxiliaryInput *)gFBlock);
    (**(code **)(*gMediaPlayer + 0x84))(gMediaPlayer);
    CSimAuxiliaryInput::connectToMediaPlayerSignals((CSimAuxiliaryInput *)gFBlock);
  }
  if ((DAT_00197a35 != '\0') && (local_28 != 9)) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,4,"on_device_attached",0x498,&DAT_001776a0,"isFirstDevice");
    }
    else {
      implFBLog(0,4,
                "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)",
                0x498,&DAT_001776a0,"isFirstDevice");
    }
    DAT_00197a35 = '\0';
    (**(code **)(*gContentManager + 0x78))(gContentManager);
  }
LAB_0014f6cc:
  initVmostDispatcher();
  local_35 = param_3 == (void *)0x1;
  if (fbPrettyFunction == '\0') {
    uVar7 = enumToString(local_28);
    uVar10 = (uint)local_35;
    pcVar12 = local_1c;
    pcVar13 = local_34;
    uVar5 = local_20;
    implFBLog(0,4,"on_device_attached",0x4a5,&DAT_001776a0,
              "deviceType = %s, deviceModel = %s, deviceId = %s, deviceHandle = %d, alreadyConnected = %d"
              ,uVar7,local_1c,local_34,local_20,uVar10);
  }
  else {
    uVar7 = enumToString(local_28);
    uVar10 = (uint)local_35;
    pcVar12 = local_1c;
    pcVar13 = local_34;
    uVar5 = local_20;
    implFBLog(0,4,"static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
              ,0x4a5,&DAT_001776a0,
              "deviceType = %s, deviceModel = %s, deviceId = %s, deviceHandle = %d, alreadyConnected = %d"
              ,uVar7,local_1c,local_34,local_20,uVar10);
  }
  if (fbPrettyFunction == '\0') {
    uVar5 = implFBLog(0,4,"on_device_attached",0x4a6,&DAT_001776a0,"mountPath = %s",local_2c,pcVar12
                      ,pcVar13,uVar5,uVar10);
  }
  else {
    uVar5 = implFBLog(0,4,
                      "static void CDeviceManager::on_device_attached(DBusGProxy*, GValueArray*, void*)"
                      ,0x4a6,&DAT_001776a0,"mountPath = %s",local_2c,pcVar12,pcVar13,uVar5,uVar10);
  }
  iVar6 = gDeviceManager;
  if (*(int *)(gDeviceManager + 0xc) == 0) {
    switch(local_28) {
    case 1:
      this_01 = operator_new(0x40);
      CAppleDevice::CAppleDevice(this_01);
      *(CAppleDevice **)(iVar6 + 0xc) = this_01;
      break;
    case 2:
    case 0xc:
      this_00 = operator_new(0x38);
      CMtpDevice::CMtpDevice(this_00);
      *(CMtpDevice **)(iVar6 + 0xc) = this_00;
      break;
    case 3:
      this = operator_new(0x40);
      CMsdDevice::CMsdDevice(this);
      *(CMsdDevice **)(iVar6 + 0xc) = this;
      break;
    default:
      this_03 = operator_new(0x38);
      CNotSupportedDevice::CNotSupportedDevice(this_03);
      *(CNotSupportedDevice **)(iVar6 + 0xc) = this_03;
      break;
    case 9:
      this_02 = operator_new(0x38);
      CAndroidA4ADevice::CAndroidA4ADevice(this_02);
      *(CAndroidA4ADevice **)(iVar6 + 0xc) = this_02;
    }
    pcVar11 = *(code **)(**(int **)(gDeviceManager + 0xc) + 0xc);
    uVar5 = *(undefined4 *)(gDeviceManager + 0xc);
    std::allocator<char>::allocator();
    std::string::string(asStack_5c,local_1c,aaStack_58);
    std::allocator<char>::allocator();
    std::string::string(asStack_54,local_34,aaStack_50);
    (*pcVar11)(uVar5,asStack_5c,asStack_54,local_20,local_35);
    std::string::~string(asStack_54);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_50);
    std::string::~string(asStack_5c);
    uVar5 = std::allocator<char>::~allocator((allocator<char> *)aaStack_58);
  }
  if (((local_28 != 10) && (local_28 != 0xb)) && (local_28 != 100)) {
    Partition::Partition(aPStack_74);
    pcVar11 = *(code **)(**(int **)(gDeviceManager + 0xc) + 0x10);
    uVar5 = *(undefined4 *)(gDeviceManager + 0xc);
    std::allocator<char>::allocator();
    std::string::string(asStack_4c,local_2c,aaStack_48);
    cVar4 = (*pcVar11)(uVar5,asStack_4c,aPStack_74);
    std::string::~string(asStack_4c);
    std::allocator<char>::~allocator((allocator<char> *)aaStack_48);
    if (cVar4 != '\x01') {
      CAbstractDevice::partitions();
      iVar6 = std::vector<Partition,std::allocator<Partition>>::empty(avStack_44);
      std::vector<Partition,std::allocator<Partition>>::~vector(avStack_44);
      if (iVar6 != 0) {
        if (*(int *)(gDeviceManager + 0xc) != 0) {
          (**(code **)(**(int **)(gDeviceManager + 0xc) + 4))(*(undefined4 *)(gDeviceManager + 0xc))
          ;
        }
        *(undefined4 *)(gDeviceManager + 0xc) = 0;
      }
    }
    uVar5 = Partition::~Partition(aPStack_74);
  }
  return uVar5;
}

 (GhidraScript)  
INFO  REPORT: Save succeeded for processed file: /vmostAuxInUSB (HeadlessAnalyzer)  
