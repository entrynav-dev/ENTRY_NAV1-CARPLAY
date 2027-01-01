===== FUNCTION @ 000c805c ===== (GhidraScript)  

/* CSimAuxiliaryInput::playTrack(int, bool) */

undefined4 __thiscall
CSimAuxiliaryInput::playTrack(CSimAuxiliaryInput *this,int param_1,bool param_2)

{
  bool bVar1;
  char cVar2;
  int iVar3;
  int *piVar4;
  uint uVar5;
  string *psVar6;
  int iVar7;
  CAbstractDevice *this_00;
  int *piVar8;
  undefined4 uVar9;
  undefined4 uVar10;
  CLastUserModeData *pCVar11;
  CSimAuxiliaryInput CVar12;
  undefined4 uVar13;
  code *pcVar14;
  string asStack_38 [4];
  string asStack_34 [4];
  string asStack_30 [4];
  string asStack_2c [4];
  int local_28;
  int local_24;
  uint local_20;
  int local_1c;
  
  iVar7 = param_1;
  if (fbPrettyFunction == '\0') {
    implFBLog(0,4,"playTrack",0x9c0,&DAT_00161158,"trackPosition = %d, fromEnd = %d",param_1,param_2
             );
  }
  else {
    implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9c0,&DAT_00161158,
              "trackPosition = %d, fromEnd = %d",param_1,param_2);
  }
  local_20 = CPlaylist::getEntry(*(int *)(this + 0x1c30));
  if (local_20 == 0) {
    reportError(this,this + 0x6a0,0x20,0x22);
    uVar13 = 0;
  }
  else {
    iVar3 = (**(code **)(*gMediaPlayer + 0x1c))(gMediaPlayer,local_20);
    if (iVar3 == 0) {
      local_24 = CTrackInfo::getHiddenAudioType();
      piVar4 = (int *)usbDevice();
      iVar3 = (**(code **)(*piVar4 + 8))(piVar4);
      if ((iVar3 == 1) || ((local_24 != 0x10 && (local_24 != 0x20)))) {
        CVar12 = (CSimAuxiliaryInput)0x0;
      }
      else {
        CVar12 = (CSimAuxiliaryInput)0x1;
      }
      this[0x1c28] = CVar12;
      local_1c = 0;
      if (param_2) {
        local_1c = -4000;
        CTrackInfo::setBookmark(local_20);
        if (fbPrettyFunction == '\0') {
          implFBLog(0,4,"playTrack",0x9da,&DAT_00161158,"Drop normal track bookmark");
        }
        else {
          implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9da,&DAT_00161158,
                    "Drop normal track bookmark");
        }
      }
      else {
        if ((this[0x1c28] == (CSimAuxiliaryInput)0x0) ||
           ((uVar5 = CTrackInfo::getBookmark(), uVar5 < 0x4e21 &&
            (iVar3 = CTrackInfo::getBookmark(), iVar3 != 0)))) {
          bVar1 = false;
        }
        else {
          bVar1 = true;
        }
        piVar4 = gContentManager;
        if (bVar1) {
          pcVar14 = *(code **)(*gContentManager + 0x40);
          psVar6 = (string *)CTrackInfo::getObjectID();
          std::string::string(asStack_38,psVar6);
          local_28 = (*pcVar14)(piVar4,asStack_38);
          std::string::~string(asStack_38);
          if (local_28 != 0) {
            CTrackInfo::setBookmark(local_20);
            iVar7 = local_28;
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"playTrack",0x9e6,&DAT_00161158,"Loaded audiobook/podcast bookmark %d",
                        local_28);
            }
            else {
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9e6,&DAT_00161158,
                        "Loaded audiobook/podcast bookmark %d",local_28);
            }
          }
        }
        iVar3 = CTrackInfo::getBookmark();
        if (iVar3 == 0) {
          if (this[0x1c28] != (CSimAuxiliaryInput)0x0) {
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"playTrack",0xa04,&DAT_00161158,"no bookmark",iVar7);
            }
            else {
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0xa04,&DAT_00161158,
                        "no bookmark",iVar7);
            }
            local_1c = 0;
            (**(code **)(*gMediaPlayer + 0x44))(gMediaPlayer,0);
          }
        }
        else {
          psVar6 = (string *)CTrackInfo::getObjectID();
          iVar3 = std::operator==((string *)(this + 0x1c24),psVar6);
          if ((iVar3 == 0) || (*(int *)(this + 0x1c34) != param_1)) {
            bVar1 = false;
          }
          else {
            bVar1 = true;
          }
          if (bVar1) {
            if (fbPrettyFunction == '\0') {
              CTrackInfo::getObjectID();
              iVar7 = std::string::c_str();
              implFBLog(0,4,"playTrack",0x9ed,&DAT_00161158,"Same track %s, ignoring bookmark...",
                        iVar7);
            }
            else {
              CTrackInfo::getObjectID();
              iVar7 = std::string::c_str();
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9ed,&DAT_00161158,
                        "Same track %s, ignoring bookmark...",iVar7);
            }
          }
          else {
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"playTrack",0x9ef,&DAT_00161158,"Seeking to bookmarked position...");
            }
            else {
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9ef,&DAT_00161158,
                        "Seeking to bookmarked position...");
            }
            local_1c = CTrackInfo::getBookmark();
          }
          if (this[0x1c28] == (CSimAuxiliaryInput)0x1) {
            if ((this[0x1c28] == (CSimAuxiliaryInput)0x0) ||
               (uVar5 = CTrackInfo::getBookmark(), 19999 < uVar5)) {
              bVar1 = false;
            }
            else {
              bVar1 = true;
            }
            if (bVar1) {
              if (fbPrettyFunction == '\0') {
                implFBLog(0,4,"playTrack",0x9fe,&DAT_00161158,
                          "Preserving saved bookmark for audiobook and podcasts",iVar7);
              }
              else {
                implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9fe,&DAT_00161158,
                          "Preserving saved bookmark for audiobook and podcasts",iVar7);
              }
              piVar4 = gContentManager;
              pcVar14 = *(code **)(*gContentManager + 0x40);
              psVar6 = (string *)CTrackInfo::getObjectID();
              std::string::string(asStack_34,psVar6);
              (*pcVar14)(piVar4,asStack_34);
              CTrackInfo::setBookmark(local_20);
              std::string::~string(asStack_34);
            }
          }
          else {
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"playTrack",0x9f5,&DAT_00161158,"Clearing out bookmark for normal track"
                        ,iVar7);
            }
            else {
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9f5,&DAT_00161158,
                        "Clearing out bookmark for normal track",iVar7);
            }
            CTrackInfo::setBookmark(local_20);
            if (fbPrettyFunction == '\0') {
              implFBLog(0,4,"playTrack",0x9f7,&DAT_00161158,"Bookmark was reset");
            }
            else {
              implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0x9f7,&DAT_00161158,
                        "Bookmark was reset");
            }
          }
        }
      }
      *(int *)(this + 0x1c34) = param_1;
      psVar6 = (string *)CTrackInfo::getObjectID();
      std::string::operator=((string *)(this + 0x1c24),psVar6);
      if (fbPrettyFunction == '\0') {
        uVar13 = std::string::c_str();
        implFBLog(0,4,"playTrack",0xa11,&DAT_00161158,"m_currentPlayingObjectID is %s",uVar13);
      }
      else {
        uVar13 = std::string::c_str();
        implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0xa11,&DAT_00161158,
                  "m_currentPlayingObjectID is %s",uVar13);
      }
      if (local_1c != 0) {
        if (fbPrettyFunction == '\0') {
          implFBLog(0,4,"playTrack",0xa14,&DAT_00161158,"seeking to %ld",local_1c);
        }
        else {
          implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0xa14,&DAT_00161158,
                    "seeking to %ld",local_1c);
        }
        (**(code **)(*gMediaPlayer + 0x44))(gMediaPlayer,local_1c);
      }
      piVar4 = (int *)usbDevice();
      iVar7 = (**(code **)(*piVar4 + 8))(piVar4);
      if (iVar7 == 1) {
        if ((*(int *)(this + 0x1c0c) == 2) && (cVar2 = std::string::empty(), cVar2 != '\x01')) {
          bVar1 = true;
        }
        else {
          bVar1 = false;
        }
        if (bVar1) {
          if (fbPrettyFunction == '\0') {
            uVar13 = std::string::c_str();
            implFBLog(0,4,"playTrack",0xa22,&DAT_00161158,
                      "Apple - Setting the current playing directory to %s",uVar13);
          }
          else {
            uVar13 = std::string::c_str();
            implFBLog(0,4,"bool CSimAuxiliaryInput::playTrack(Int32, bool)",0xa22,&DAT_00161158,
                      "Apple - Setting the current playing directory to %s",uVar13);
          }
          CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setArraySize
                    ((CAuxIn_CurrentPlayingDirectoryPath *)(this + 0x1600),1);
          std::string::string(asStack_30,(string *)(this + 0x1c38));
          std::string::string(asStack_2c,(string *)(this + 0x1c38));
          writeCurrentPlayingDirectoryPath(this,0,asStack_30,asStack_2c);
          std::string::~string(asStack_2c);
          std::string::~string(asStack_30);
        }
        else {
          CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::setArraySize
                    ((CAuxIn_CurrentPlayingDirectoryPath *)(this + 0x1600),0);
        }
        CStbAuxiliaryInput::CAuxIn_CurrentPlayingDirectoryPath::statusPosXY
                  ((CAuxIn_CurrentPlayingDirectoryPath *)(this + 0x1600),0,0,1,0xffff);
      }
      else {
        this_00 = (CAbstractDevice *)usbDevice();
        iVar7 = CAbstractDevice::getIndexingStatus(this_00);
        piVar4 = gContentManager;
        if (iVar7 != 3) {
          pcVar14 = *(code **)(*gContentManager + 0x94);
          piVar8 = (int *)usbDevice();
          uVar13 = (**(code **)(*piVar8 + 8))(piVar8);
          uVar9 = CTrackInfo::getURL();
          uVar10 = CTrackInfo::getObjectID();
          (*pcVar14)(piVar4,uVar13,uVar9,uVar10);
        }
        buildCurrentPlayingDirectoryPath((CTrackInfo *)this);
      }
      onCurrentTrackChanged(this,*(int *)(this + 0x1c34));
      if (*(int *)(this + 0x1bc0) == 2) {
        (**(code **)(*gMediaPlayer + 0x20))(gMediaPlayer);
      }
      else if (*(int *)(this + 0x1ba0) != -1) {
        pCVar11 = (CLastUserModeData *)
                  std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                            ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                             (this + 0x1ba4),*(uint *)(this + 0x1ba0));
        CLastUserModeData::setCurrentTrackTime(pCVar11,0);
        pCVar11 = (CLastUserModeData *)
                  std::vector<CLastUserModeData,std::allocator<CLastUserModeData>>::operator[]
                            ((vector<CLastUserModeData,std::allocator<CLastUserModeData>> *)
                             (this + 0x1ba4),*(uint *)(this + 0x1ba0));
        CLastUserModeData::setCurrentTrackTotalTime(pCVar11,0);
      }
      uVar13 = 1;
    }
    else {
      reportError(this,this + 0x6a0,0x20,0x19);
      uVar13 = 0;
    }
  }
  return uVar13;
}

 (GhidraScript)  
