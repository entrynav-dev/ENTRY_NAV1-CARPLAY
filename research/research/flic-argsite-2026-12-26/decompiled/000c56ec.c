===== FUNCTION @ 000c56ec ===== (GhidraScript)  

/* CSimAuxiliaryInput::connectToMediaPlayerSignals() */

void __thiscall CSimAuxiliaryInput::connectToMediaPlayerSignals(CSimAuxiliaryInput *this)

{
  int *piVar1;
  undefined1 extraout_r2;
  undefined1 extraout_r2_00;
  undefined1 extraout_r2_01;
  code *pcVar2;
  slot<boost::function<void(long)>> asStack_ec [24];
  boost abStack_d4 [12];
  code *local_c8;
  undefined4 local_c4;
  slot<boost::function<void(MMStatus)>> asStack_c0 [24];
  boost abStack_a8 [12];
  code *local_9c;
  undefined4 local_98;
  slot<boost::function<void()>> asStack_94 [24];
  undefined1 auStack_7c [12];
  code *local_70;
  undefined4 local_6c;
  slot<boost::function<void()>> asStack_68 [24];
  undefined1 auStack_50 [12];
  code *local_44;
  undefined4 local_40;
  slot<boost::function<void(long)>> asStack_3c [24];
  boost abStack_24 [12];
  code *local_18;
  undefined4 local_14;
  
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"connectToMediaPlayerSignals",0x81d,&DAT_00161158);
  }
  else {
    implFBLog(0,4,"void CSimAuxiliaryInput::connectToMediaPlayerSignals()",0x81d,&DAT_00161158);
  }
  (**(code **)(*gMediaPlayer + 0x48))(gMediaPlayer,1000);
  piVar1 = gMediaPlayer;
  pcVar2 = *(code **)(*gMediaPlayer + 0x88);
  local_c8 = MMOnNewPosition;
  local_c4 = 0;
  boost::bind<void,CSimAuxiliaryInput,long,CSimAuxiliaryInput*,boost::arg<1>>
            (abStack_d4,MMOnNewPosition,0,this,extraout_r2);
  boost::slot<boost::function<void(long)>>::
  slot<boost::_bi::bind_t<void,boost::_mfi::mf1<void,CSimAuxiliaryInput,long>,boost::_bi::list2<boost::_bi::value<CSimAuxiliaryInput*>,boost::arg<1>>>>
            (asStack_ec,abStack_d4);
  (*pcVar2)(piVar1,asStack_ec);
  boost::slot<boost::function<void(long)>>::~slot(asStack_ec);
  piVar1 = gMediaPlayer;
  pcVar2 = *(code **)(*gMediaPlayer + 0x8c);
  local_9c = MMOnNewStatus;
  local_98 = 0;
  boost::bind<void,CSimAuxiliaryInput,MMStatus,CSimAuxiliaryInput*,boost::arg<1>>
            (abStack_a8,MMOnNewStatus,0,this,extraout_r2_00);
  boost::slot<boost::function<void(MMStatus)>>::
  slot<boost::_bi::bind_t<void,boost::_mfi::mf1<void,CSimAuxiliaryInput,MMStatus>,boost::_bi::list2<boost::_bi::value<CSimAuxiliaryInput*>,boost::arg<1>>>>
            (asStack_c0,abStack_a8);
  (*pcVar2)(piVar1,asStack_c0);
  boost::slot<boost::function<void(MMStatus)>>::~slot(asStack_c0);
  piVar1 = gMediaPlayer;
  pcVar2 = *(code **)(*gMediaPlayer + 0x90);
  local_70 = MMOnFinishedPlayingTrack;
  local_6c = 0;
  boost::bind<void,CSimAuxiliaryInput,CSimAuxiliaryInput*>
            ((_func_void *)auStack_7c,(CSimAuxiliaryInput *)MMOnFinishedPlayingTrack);
  boost::slot<boost::function<void()>>::
  slot<boost::_bi::bind_t<void,boost::_mfi::mf0<void,CSimAuxiliaryInput>,boost::_bi::list1<boost::_bi::value<CSimAuxiliaryInput*>>>>
            (asStack_94,auStack_7c);
  (*pcVar2)(piVar1,asStack_94);
  boost::slot<boost::function<void()>>::~slot(asStack_94);
  piVar1 = gMediaPlayer;
  pcVar2 = *(code **)(*gMediaPlayer + 0x94);
  local_44 = MMOnTrackRewinded;
  local_40 = 0;
  boost::bind<void,CSimAuxiliaryInput,CSimAuxiliaryInput*>
            ((_func_void *)auStack_50,(CSimAuxiliaryInput *)MMOnTrackRewinded);
  boost::slot<boost::function<void()>>::
  slot<boost::_bi::bind_t<void,boost::_mfi::mf0<void,CSimAuxiliaryInput>,boost::_bi::list1<boost::_bi::value<CSimAuxiliaryInput*>>>>
            (asStack_68,auStack_50);
  (*pcVar2)(piVar1,asStack_68);
  boost::slot<boost::function<void()>>::~slot(asStack_68);
  piVar1 = gMediaPlayer;
  pcVar2 = *(code **)(*gMediaPlayer + 0xa4);
  local_18 = MMOnTrackDurationChanged;
  local_14 = 0;
  boost::bind<void,CSimAuxiliaryInput,long,CSimAuxiliaryInput*,boost::arg<1>>
            (abStack_24,MMOnTrackDurationChanged,0,this,extraout_r2_01);
  boost::slot<boost::function<void(long)>>::
  slot<boost::_bi::bind_t<void,boost::_mfi::mf1<void,CSimAuxiliaryInput,long>,boost::_bi::list2<boost::_bi::value<CSimAuxiliaryInput*>,boost::arg<1>>>>
            (asStack_3c,abStack_24);
  (*pcVar2)(piVar1,asStack_3c);
  boost::slot<boost::function<void(long)>>::~slot(asStack_3c);
  return;
}

 (GhidraScript)  
