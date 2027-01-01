===== FUNCTION @ 000d0f74 ===== (GhidraScript)  

bool FUN_000d0f74(CSimAuxiliaryInput *param_1,int param_2,bool param_3)

{
  char cVar1;
  CTrackInfo *pCVar2;
  CTrackInfo *pCVar3;
  CTrackInfo *pCVar4;
  int iVar5;
  int unaff_r11;
  
  cVar1 = CSimAuxiliaryInput::playTrack(param_1,param_2,param_3);
  if (cVar1 == '\x01') {
    pCVar2 = (CTrackInfo *)CPlaylist::getEntry(*(int *)(*(int *)(unaff_r11 + -0x20) + 0x1c30));
    iVar5 = *(int *)(*(int *)(unaff_r11 + -0x20) + 0x1c30);
    CPlaylist::getPrevEntry(*(int *)(*(int *)(unaff_r11 + -0x20) + 0x1c30));
    pCVar3 = (CTrackInfo *)CPlaylist::getEntry(iVar5);
    iVar5 = *(int *)(*(int *)(unaff_r11 + -0x20) + 0x1c30);
    CPlaylist::getNextEntry
              (*(int *)(*(int *)(unaff_r11 + -0x20) + 0x1c30),
               SUB41(*(undefined4 *)(unaff_r11 + -0x18),0));
    pCVar4 = (CTrackInfo *)CPlaylist::getEntry(iVar5);
    CSimAuxiliaryInput::reportNewTrackInfo
              (*(CSimAuxiliaryInput **)(unaff_r11 + -0x20),pCVar2,pCVar3,pCVar4);
  }
  else {
    CSimAuxiliaryInput::reportError
              (*(CSimAuxiliaryInput **)(unaff_r11 + -0x20),*(int *)(unaff_r11 + -0x20) + 0x6a0,0x20,
               4);
  }
  return cVar1 == '\x01';
}

 (GhidraScript)  
