===== FUNCTION @ 001528a8 ===== (GhidraScript)  

/* CMsdDevice::onNewPartition(std::string const&, Partition&) */

undefined4 __thiscall
CMsdDevice::onNewPartition(CMsdDevice *this,string *param_1,Partition *param_2)

{
  char cVar1;
  undefined4 uVar2;
  int iVar3;
  string *psVar4;
  undefined4 uVar5;
  string asStack_44 [4];
  string asStack_40 [4];
  allocator aaStack_3c [4];
  function<void()> afStack_38 [16];
  undefined4 local_28;
  undefined4 uStack_24;
  undefined4 uStack_20;
  code *local_1c;
  undefined4 local_18;
  char *local_14;
  
  uVar2 = std::string::c_str();
  iVar3 = g_str_has_prefix(uVar2,"/media/");
  if (iVar3 == 0) {
    if (fbPrettyFunction == '\0') {
      implFBLog(0,3,"onNewPartition",0x178,&DAT_001776a0,"ignored, mount path is invalid");
    }
    else {
      implFBLog(0,3,"virtual bool CMsdDevice::onNewPartition(const std::string&, Partition&)",0x178,
                &DAT_001776a0,"ignored, mount path is invalid");
    }
    uVar2 = 0;
  }
  else {
    std::string::string(asStack_44,param_1);
    cVar1 = CAbstractDevice::onNewPartition((CAbstractDevice *)this,asStack_44,param_2);
    if (cVar1 == '\x01') {
      psVar4 = (string *)CAbstractDevice::id((CAbstractDevice *)this);
      std::string::operator=((string *)(param_2 + 4),psVar4);
      uVar2 = std::string::c_str();
      uVar5 = std::string::size();
      local_14 = (char *)g_compute_checksum_for_data(0,uVar2,uVar5);
      std::string::operator=((string *)(param_2 + 8),"dir:");
      std::string::operator+=((string *)(param_2 + 8),local_14);
      g_free(local_14);
      if (this[0x3c] != (CMsdDevice)0x1) {
        if (*(int *)(this + 0x38) != 0) {
          main_cancelScheduled(*(uint *)(this + 0x38),false);
        }
        std::allocator<char>::allocator();
        std::string::string(asStack_40,"onPartitionTimeout",aaStack_3c);
        local_1c = onPartitionTimeout;
        local_18 = 0;
        boost::bind<void,CMsdDevice,CMsdDevice*>
                  ((_func_void *)&local_28,(CMsdDevice *)onPartitionTimeout);
        boost::function<void()>::
        function<boost::_bi::bind_t<void,boost::_mfi::mf0<void,CMsdDevice>,boost::_bi::list1<boost::_bi::value<CMsdDevice*>>>>
                  (afStack_38,local_28,uStack_24,uStack_20,0);
        uVar2 = main_scheduleDelayed(3000,asStack_40,afStack_38);
        *(undefined4 *)(this + 0x38) = uVar2;
        boost::function<void()>::~function(afStack_38);
        std::string::~string(asStack_40);
        std::allocator<char>::~allocator((allocator<char> *)aaStack_3c);
      }
      std::vector<Partition,std::allocator<Partition>>::push_back
                ((vector<Partition,std::allocator<Partition>> *)(this + 0x14),param_2);
      iVar3 = std::vector<Partition,std::allocator<Partition>>::size
                        ((vector<Partition,std::allocator<Partition>> *)(this + 0x14));
      if (iVar3 == 1) {
        CDeviceManager::extractDeviceLabelAsync(gDeviceManager);
      }
      uVar2 = 1;
    }
    else {
      uVar2 = 0;
    }
    std::string::~string(asStack_44);
  }
  return uVar2;
}

 (GhidraScript)  
